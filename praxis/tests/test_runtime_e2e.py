import asyncio
import pytest
from praxis.core.runtime import (
    ApprovalRequiredError,
    GovernanceDeniedError,
    GovernanceRuntime,
)
from praxis.sdk.decorators import configure_runtime, tool


def _write_policy(tmp_path):
    p = tmp_path / "policy.yaml"
    p.write_text(
        """
version: "1.0"
global_rate_limit: 50
rules:
  - id: allow_read
    action: allow
    agent_id: "org/prod/*"
    action_type: ToolCall
    tool_name: "read_*"
  - id: gate_payment
    action: require_approval
    agent_id: "org/prod/*"
    action_type: ToolCall
    tool_name: "payment_*"
    reason: "Financial transfers require human sign-off"
  - id: deny_drop
    action: deny
    tool_name: "drop_*"
    reason: "Destructive DB operations are forbidden"
""",
        encoding="utf-8",
    )
    return p


@pytest.mark.asyncio
async def test_scenarios_a_through_h(tmp_path):
    policy = _write_policy(tmp_path)
    rt = GovernanceRuntime(
        policy_path=policy,
        audit_db_path=tmp_path / "audit.db",
        trust_db_path=tmp_path / "trust.db",
        default_approval_ttl=2,
    )

    side_effects = []

    # Scenario A: Authorized action succeeds and produces audit entry
    res = await rt.execute_action(
        agent_id="org/prod/researcher",
        session_id="s1",
        action_type="ToolCall",
        tool_name="read_docs",
        func=lambda: (side_effects.append("read"), "doc-content")[1],
    )
    assert res == "doc-content"
    assert side_effects == ["read"]

    # Scenario B: Prohibited operation denied BEFORE execution (no side effects)
    with pytest.raises(GovernanceDeniedError):
        await rt.execute_action(
            agent_id="org/prod/researcher",
            session_id="s1",
            action_type="ToolCall",
            tool_name="drop_users",
            func=lambda: side_effects.append("DROPPED"),
        )
    assert "DROPPED" not in side_effects

    # Scenario C: Approval-gated operation blocked until valid approval, then succeeds ONCE
    with pytest.raises(ApprovalRequiredError) as exc_info:
        await rt.execute_action(
            agent_id="org/prod/finance",
            session_id="s2",
            action_type="ToolCall",
            tool_name="payment_transfer",
            payload={"amount": 500},
            func=lambda: side_effects.append("PAID"),
        )
    assert "PAID" not in side_effects
    approval = rt.approve(exc_info.value.approval_id, reviewer_id="alice@vecesta.co", reason="Invoice verified")
    assert approval.single_use_token is not None

    # Wrong tool cannot reuse token
    with pytest.raises(ApprovalRequiredError):
        await rt.execute_action(
            agent_id="org/prod/finance",
            session_id="s2",
            action_type="ToolCall",
            tool_name="payment_wire",
            approval_token=approval.single_use_token,
            func=lambda: side_effects.append("WIRE"),
        )
    assert "WIRE" not in side_effects

    # Correct tool consumes token and executes
    await rt.execute_action(
        agent_id="org/prod/finance",
        session_id="s2",
        action_type="ToolCall",
        tool_name="payment_transfer",
        approval_token=approval.single_use_token,
        func=lambda: side_effects.append("PAID"),
    )
    assert "PAID" in side_effects

    # Scenario D: Replayed token is rejected
    with pytest.raises(ApprovalRequiredError):
        await rt.execute_action(
            agent_id="org/prod/finance",
            session_id="s2",
            action_type="ToolCall",
            tool_name="payment_transfer",
            approval_token=approval.single_use_token,
            func=lambda: side_effects.append("PAID_TWICE"),
        )
    assert "PAID_TWICE" not in side_effects

    # Revoked approval is rejected
    with pytest.raises(ApprovalRequiredError) as rev_exc:
        await rt.execute_action(
            agent_id="org/prod/finance",
            session_id="s2",
            action_type="ToolCall",
            tool_name="payment_transfer",
            func=lambda: None,
        )
    rev_app = rt.approve(rev_exc.value.approval_id, reviewer_id="bob@vecesta.co")
    rt.revoke_approval(rev_app.approval_id, reviewer_id="bob@vecesta.co")
    with pytest.raises(ApprovalRequiredError):
        await rt.execute_action(
            agent_id="org/prod/finance",
            session_id="s2",
            action_type="ToolCall",
            tool_name="payment_transfer",
            approval_token=rev_app.single_use_token,
            func=lambda: side_effects.append("PAID_AFTER_REVOKE"),
        )
    assert "PAID_AFTER_REVOKE" not in side_effects

    # Scenario E: Delegation boundary enforcement
    with pytest.raises(PermissionError):
        rt.issue_delegation(
            parent_agent_id="org/prod/orchestrator",
            child_agent_id="org/prod/helper",
            requested_tools=["read_docs", "drop_users"],
            parent_scope=["read_docs"],
        )

    rt.issue_delegation(
        parent_agent_id="org/prod/orchestrator",
        child_agent_id="org/prod/helper",
        requested_tools=["read_docs"],
        parent_scope=["read_docs", "read_reports"],
    )
    with pytest.raises(GovernanceDeniedError):
        await rt.execute_action(
            agent_id="org/prod/helper",
            session_id="s3",
            action_type="ToolCall",
            tool_name="read_reports",
            func=lambda: side_effects.append("ESCALATED"),
        )
    assert "ESCALATED" not in side_effects

    # Scenario G: Execution timeout fails safely and records audit entry
    async def slow_task():
        await asyncio.sleep(5)

    with pytest.raises(asyncio.TimeoutError):
        await rt.execute_action(
            agent_id="org/prod/researcher",
            session_id="s4",
            action_type="ToolCall",
            tool_name="read_slow",
            timeout_seconds=0.05,
            func=slow_task,
        )

    # Scenario H: Concurrent multi-agent requests keep ledger hash chain intact
    async def worker(idx: int):
        return await rt.execute_action(
            agent_id=f"org/prod/worker-{idx}",
            session_id=f"sess-{idx}",
            action_type="ToolCall",
            tool_name="read_item",
            func=lambda: idx,
        )

    results = await asyncio.gather(*(worker(i) for i in range(10)))
    assert results == list(range(10))

    # Scenario F: Verify complete intact hash chain & signatures
    ver = rt.ledger.verify(trusted_public_key_b64=rt.ledger.public_key_b64)
    assert ver.valid is True
    assert ver.entries_checked >= 15


@pytest.mark.asyncio
async def test_sdk_decorator_enforces_runtime(tmp_path):
    policy = _write_policy(tmp_path)
    rt = GovernanceRuntime(
        policy_path=policy,
        audit_db_path=tmp_path / "audit.db",
        trust_db_path=tmp_path / "trust.db",
    )
    configure_runtime(rt)

    @tool(tool_name="read_data", agent_id="org/prod/sdk-agent")
    async def read_data(x: int) -> int:
        return x * 2

    @tool(tool_name="drop_table", agent_id="org/prod/sdk-agent")
    async def drop_table() -> str:
        return "SHOULD_NOT_RUN"

    assert await read_data(21) == 42
    with pytest.raises(GovernanceDeniedError):
        await drop_table()
