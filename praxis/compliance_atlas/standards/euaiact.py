# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

from typing import Any, Dict, List, Optional
from pydantic import BaseModel


class ArticleStatus(BaseModel):
    article: str
    title: str
    status: str  # COMPLIANT | PARTIAL | NON_COMPLIANT
    evidence: List[str]
    notes: Optional[str] = None


class EUAIActMapper:
    """Maps PRAXIS AuditLedger entries and PolicyMesh config to EU AI Act indicators."""

    def generate_report(
        self,
        entries: List[Dict[str, Any]],
        policy_config: Dict[str, Any],
        ledger_valid: Optional[bool] = None,
    ) -> List[ArticleStatus]:
        report: List[ArticleStatus] = []

        # Article 9: Risk Management System
        has_policies = bool(policy_config.get("rules"))
        has_approval_rules = any(
            r.get("action") == "require_approval" for r in policy_config.get("rules", [])
        )
        report.append(
            ArticleStatus(
                article="Article 9",
                title="Risk Management System",
                status="COMPLIANT" if (has_policies and has_approval_rules) else ("PARTIAL" if has_policies else "NON_COMPLIANT"),
                evidence=[f"Policy rules defined: {len(policy_config.get('rules', []))}"],
                notes=(
                    "Active policy and escalation rules configured."
                    if has_approval_rules
                    else ("Rules exist; add require_approval rules for high-risk actions." if has_policies else "No active PolicyMesh rules found.")
                ),
            )
        )

        # Article 12: Record-Keeping
        has_logs = len(entries) > 0
        if not has_logs:
            art12_status = "NON_COMPLIANT"
            art12_note = "No audit entries recorded."
        elif ledger_valid is False:
            art12_status = "NON_COMPLIANT"
            art12_note = "Audit ledger integrity verification FAILED (possible tampering)."
        else:
            art12_status = "COMPLIANT"
            art12_note = f"{len(entries)} audit entries present" + (" and hash-chain verified." if ledger_valid else ".")
        report.append(
            ArticleStatus(
                article="Article 12",
                title="Record-Keeping",
                status=art12_status,
                evidence=[str(e.get("id", f"idx-{i}")) for i, e in enumerate(entries[:5])],
                notes=art12_note,
            )
        )

        # Article 14: Human Oversight
        human_events = [e for e in entries if e.get("action_type") == "HumanGateEvent"]
        report.append(
            ArticleStatus(
                article="Article 14",
                title="Human Oversight",
                status="COMPLIANT" if human_events else "PARTIAL",
                evidence=[str(e.get("id", "")) for e in human_events[:5]],
                notes=(
                    f"{len(human_events)} human approval/denial checkpoints logged."
                    if human_events
                    else "No HumanGateEvent entries found in current ledger window."
                ),
            )
        )

        return report
