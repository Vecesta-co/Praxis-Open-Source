import pytest
from praxis.policymesh.cedar_bridge import CedarBridge
from praxis.policymesh.engine import PolicyEngine, score_action_risk
from praxis.policymesh.models import PolicyRequest
from praxis.policymesh.parser import detect_conflicts, parse_policy_file
from praxis.policymesh.trust import TrustScorer


@pytest.mark.asyncio
async def test_deny_overrides_allow(tmp_path):
    policy = tmp_path / "policy.yaml"
    policy.write_text(
        """
version: "1.0"
rules:
  - id: allow_all_agents
    action: allow
    agent_id: "org/prod/*"
  - id: deny_blocked
    action: deny
    agent_id: "*blocked*"
    reason: "Blocked agent identity"
""",
        encoding="utf-8",
    )
    engine = PolicyEngine(policy)
    req = PolicyRequest(agent_id="org/prod/agent-blocked-1", action_type="ToolCall", session_id="s1")
    decision = await engine.evaluate(req)
    assert decision.allowed is False
    assert decision.decision == "deny"
    assert decision.matched_rule == "deny_blocked"
    assert "allow_all_agents" in decision.matched_rules


@pytest.mark.asyncio
async def test_require_approval_precedence(tmp_path):
    policy = tmp_path / "policy.yaml"
    policy.write_text(
        """
version: "1.0"
rules:
  - id: allow_tools
    action: allow
    action_type: ToolCall
  - id: gate_payments
    action: require_approval
    tool_name: "payment_*"
    reason: "Payment requires human approval"
  - id: deny_drop_db
    action: deny
    tool_name: "drop_database"
""",
        encoding="utf-8",
    )
    engine = PolicyEngine(policy)

    allowed = await engine.evaluate(
        PolicyRequest(agent_id="org/env/a1", action_type="ToolCall", tool_name="search_docs", session_id="s1")
    )
    assert allowed.allowed is True
    assert allowed.decision == "allow"

    gated = await engine.evaluate(
        PolicyRequest(agent_id="org/env/a1", action_type="ToolCall", tool_name="payment_send", session_id="s1")
    )
    assert gated.allowed is False
    assert gated.requires_approval is True
    assert gated.decision == "require_approval"

    denied = await engine.evaluate(
        PolicyRequest(agent_id="org/env/a1", action_type="ToolCall", tool_name="drop_database", session_id="s1")
    )
    assert denied.allowed is False
    assert denied.decision == "deny"


@pytest.mark.asyncio
async def test_unnamespaced_and_missing_policy_fail_closed(tmp_path):
    missing_engine = PolicyEngine(tmp_path / "does_not_exist.yaml")
    res = await missing_engine.evaluate(
        PolicyRequest(agent_id="org/env/a1", action_type="ToolCall", session_id="s1")
    )
    assert res.allowed is False
    assert res.matched_rule == "system.policy_load_error"

    empty_policy = tmp_path / "empty.yaml"
    empty_policy.write_text("", encoding="utf-8")
    empty_engine = PolicyEngine(empty_policy)
    res2 = await empty_engine.evaluate(
        PolicyRequest(agent_id="org/env/a1", action_type="ToolCall", session_id="s1")
    )
    assert res2.allowed is False

    bad_yaml = tmp_path / "bad.yaml"
    bad_yaml.write_text("rules: [unclosed", encoding="utf-8")
    bad_engine = PolicyEngine(bad_yaml)
    res3 = await bad_engine.evaluate(
        PolicyRequest(agent_id="org/env/a1", action_type="ToolCall", session_id="s1")
    )
    assert res3.allowed is False

    valid = tmp_path / "valid.yaml"
    valid.write_text('version: "1.0"\nrules:\n  - id: a\n    action: allow\n', encoding="utf-8")
    valid_engine = PolicyEngine(valid)
    res4 = await valid_engine.evaluate(
        PolicyRequest(agent_id="bare-agent-id", action_type="ToolCall", session_id="s1")
    )
    assert res4.allowed is False
    assert res4.matched_rule == "system.identity_enforcement"


@pytest.mark.asyncio
async def test_conflict_detection_and_simulation(tmp_path):
    policy = tmp_path / "policy.yaml"
    policy.write_text(
        """
version: "1.0"
global_rate_limit: 1
rules:
  - id: r1
    action: allow
    agent_id: "org/env/*"
  - id: r2
    action: deny
    agent_id: "org/env/*"
""",
        encoding="utf-8",
    )
    cfg = parse_policy_file(policy)
    conflicts = detect_conflicts(cfg)
    assert any(c["type"] == "contradictory_actions" for c in conflicts)

    engine = PolicyEngine(policy)
    reqs = [
        PolicyRequest(agent_id="org/env/a1", action_type="ToolCall", session_id="s1"),
        PolicyRequest(agent_id="org/env/a1", action_type="ToolCall", session_id="s1"),
    ]
    # Simulation must NOT consume rate-limit quota
    sim = await engine.simulate(reqs)
    assert len(sim) == 2
    assert sim[1]["decision"]["matched_rule"] != "system.rate_limit"


def test_risk_scoring_cedar_and_trust_default(tmp_path):
    score, level, reasons = score_action_risk(
        PolicyRequest(
            agent_id="org/env/a1",
            action_type="ToolCall",
            tool_name="shell_exec",
            session_id="s1",
            trust_score=0.2,
            delegated_by="org/env/parent",
        )
    )
    assert score >= 0.75
    assert level == "CRITICAL"
    assert len(reasons) >= 3

    cedar = CedarBridge()
    decision = cedar.evaluate(
        PolicyRequest(agent_id="org/env/a1", action_type="ToolCall", session_id="s1"),
        "permit(principal, action, resource);",
    )
    assert decision.allowed is True
    empty_decision = cedar.evaluate(
        PolicyRequest(agent_id="org/env/a1", action_type="ToolCall", session_id="s1"),
        "",
    )
    assert empty_decision.allowed is False

    scorer = TrustScorer(db_path=tmp_path / "trust.db")
    assert scorer.get_score("org/env/brand-new") == 0.5
    scorer.record_event("org/env/brand-new", "policy_violation", "HIGH")
    assert scorer.get_score("org/env/brand-new") < 0.2
