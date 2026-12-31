# ─────────────────────────────────────────────────────────────────
# PRAXIS — Reproducible End-to-End Local Governance Demo
# Constructed and Owned by Vecêstá.co
# License: MIT
# ─────────────────────────────────────────────────────────────────
"""
Demonstrates the REAL PRAXIS governance lifecycle using only local SQLite
storage and Python core modules (zero cloud services, zero fake outputs).

Run from `Praxis-Open-Source-main/`:
    python -m praxis.demo.run_demo
"""

from __future__ import annotations

import asyncio
import sqlite3
import tempfile
import time
from pathlib import Path

from praxis.compliance_atlas.reporter import ComplianceReporter
from praxis.core.runtime import (
    ApprovalRequiredError,
    GovernanceDeniedError,
    GovernanceRuntime,
)
from praxis.policymesh.parser import parse_policy_file


async def run_demo() -> None:
    policy_path = Path(__file__).resolve().parent / "demo_policy.yaml"
    with tempfile.TemporaryDirectory(prefix="praxis_demo_", ignore_cleanup_errors=True) as tmp:
        tmp_dir = Path(tmp)
        audit_db = tmp_dir / "audit.db"
        trust_db = tmp_dir / "trust.db"
        rt = GovernanceRuntime(
            policy_path=policy_path,
            audit_db_path=audit_db,
            trust_db_path=trust_db,
        )

        print("=== PRAXIS LIVE GOVERNANCE DEMO ===")
        print(f"Policy: {policy_path.name} (deny-overrides -> require_approval -> allow -> default-deny)")

        # 1. Authorized action
        t0 = time.perf_counter()
        result = await rt.execute_action(
            agent_id="vecesta/prod/researcher-01",
            session_id="demo-session",
            action_type="ToolCall",
            tool_name="read_market_brief",
            payload={"topic": "AI Governance", "api_key": "sk-demo-never-logged"},
            func=lambda: "Brief: EU AI Act high-risk agent controls require auditability.",
        )
        t_allow_ms = (time.perf_counter() - t0) * 1000
        print(f"\n[1] ALLOWED tool 'read_market_brief' ({t_allow_ms:.2f} ms): {result}")

        # 2. Denied destructive action (before execution)
        ran_dangerous = False
        try:
            await rt.execute_action(
                agent_id="vecesta/prod/researcher-01",
                session_id="demo-session",
                action_type="ToolCall",
                tool_name="drop_customer_table",
                func=lambda: _mark_executed(),
            )
        except GovernanceDeniedError as exc:
            print(f"[2] DENIED  tool 'drop_customer_table' (side_effect={ran_dangerous}): {exc.decision.reason}")

        # 3. Approval-gated action -> paused until human approves
        pending_id = None
        try:
            await rt.execute_action(
                agent_id="vecesta/prod/finance-01",
                session_id="demo-session",
                action_type="ToolCall",
                tool_name="payment_transfer",
                payload={"to": "vendor-acme", "amount_usd": 2500},
                func=lambda: "TRANSFER_COMPLETE",
            )
        except ApprovalRequiredError as exc:
            pending_id = exc.approval_id
            print(f"[3] GATED   tool 'payment_transfer' -> approval_id={pending_id[:8]}... ({exc.decision.risk_level})")

        # 4. Human approves -> mints single-use scoped token
        approval = rt.approve(pending_id, reviewer_id="vansh@vecesta.co", reason="Invoice #402 verified")
        print(f"[4] HUMAN   approved by {approval.reviewed_by} (single-use token minted)")

        # 5. Execute once with valid token
        tx = await rt.execute_action(
            agent_id="vecesta/prod/finance-01",
            session_id="demo-session",
            action_type="ToolCall",
            tool_name="payment_transfer",
            payload={"to": "vendor-acme", "amount_usd": 2500},
            approval_token=approval.single_use_token,
            func=lambda: "TRANSFER_COMPLETE",
        )
        print(f"[5] EXECUTED gated tool with token -> {tx}")

        # 6. Replay attack blocked
        try:
            await rt.execute_action(
                agent_id="vecesta/prod/finance-01",
                session_id="demo-session",
                action_type="ToolCall",
                tool_name="payment_transfer",
                approval_token=approval.single_use_token,
                func=lambda: "DOUBLE_SPEND",
            )
        except ApprovalRequiredError:
            print("[6] BLOCKED replay of consumed approval token!")

        # 7. Delegation boundary prevents privilege escalation
        rt.issue_delegation(
            parent_agent_id="vecesta/prod/researcher-01",
            child_agent_id="vecesta/prod/intern-bot",
            requested_tools=["read_public_docs"],
            parent_scope=["read_public_docs", "read_market_brief"],
        )
        try:
            await rt.execute_action(
                agent_id="vecesta/prod/intern-bot",
                session_id="demo-session",
                action_type="ToolCall",
                tool_name="read_market_brief",
                func=lambda: "SECRET_BRIEF",
            )
        except GovernanceDeniedError as exc:
            print(f"[7] BLOCKED delegated escalation: {exc.decision.reason}")

        # 8. Verify intact AuditLedger hash chain & Ed25519 signatures
        ver = rt.ledger.verify(trusted_public_key_b64=rt.ledger.public_key_b64)
        print(f"\n[8] AUDIT VERIFY (intact): valid={ver.valid}, entries={ver.entries_checked}, head={ver.head_hash[:16]}...")

        # 9. Export EU AI Act compliance evidence report
        reporter = ComplianceReporter()
        report = reporter.build_report(
            "euaiact",
            [e.model_dump() for e in rt.ledger.get_entries()],
            parse_policy_file(policy_path).model_dump(),
            ledger_valid=ver.valid,
        )
        statuses = {a["article"]: a["status"] for a in report["articles"]}
        print(f"[9] COMPLIANCE (EU AI Act indicator map): {statuses}")

        # 10. Simulate direct disk tampering -> verify() MUST detect it
        conn = sqlite3.connect(str(audit_db))
        try:
            conn.execute("DROP TRIGGER prevent_audit_update")
            conn.execute("UPDATE audit_entries SET reason = 'TAMPERED' WHERE seq = 1")
            conn.commit()
        finally:
            conn.close()
        tampered = rt.ledger.verify()
        print(f"[10] TAMPER TEST: valid={tampered.valid}, errors={len(tampered.errors)} ({tampered.errors[0]})")

        print("\n=== DEMO COMPLETE ===")


def _mark_executed() -> str:
    raise AssertionError("Denied action must never execute")


if __name__ == "__main__":
    asyncio.run(run_demo())
