# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

from typing import List, Dict, Any
from pydantic import BaseModel

class ArticleFinding(BaseModel):
    article: str
    status: str # COMPLIANT, PARTIAL, NON_COMPLIANT
    evidence_entries: List[str]
    gaps: List[str]

class EUAIActReport(BaseModel):
    compliance_percentage: float
    article_findings: List[ArticleFinding]

class EUAIActMapper:
    """
    Maps CryptoLedger entries and PolicyMesh configs to EU AI Act articles.
    """
    
    def generate_report(self, entries: List[Dict[str, Any]], policy_config: Dict[str, Any]) -> EUAIActReport:
        findings = []
        
        # Article 9: Risk Management System
        has_policy = len(policy_config.get("rules", [])) > 0
        findings.append(ArticleFinding(
            article="Article 9 (Risk Management)",
            status="COMPLIANT" if has_policy else "NON_COMPLIANT",
            evidence_entries=["policymesh.yaml"] if has_policy else [],
            gaps=[] if has_policy else ["No active PolicyMesh configuration found"]
        ))
        
        # Article 12: Record-keeping
        has_ledger = len(entries) > 0
        findings.append(ArticleFinding(
            article="Article 12 (Record-keeping)",
            status="COMPLIANT" if has_ledger else "NON_COMPLIANT",
            evidence_entries=[e["id"] for e in entries[:5]],
            gaps=[] if has_ledger else ["No CryptoLedger entries found for the period"]
        ))
        
        # Article 14: Human Oversight
        human_events = [e for e in entries if e.get("action_type") == "HumanGateEvent"]
        findings.append(ArticleFinding(
            article="Article 14 (Human Oversight)",
            status="COMPLIANT" if human_events else "PARTIAL",
            evidence_entries=[e["id"] for e in human_events[:5]],
            gaps=[] if human_events else ["No HumanGate checkpoints recorded"]
        ))

        score = sum(100 for f in findings if f.status == "COMPLIANT") / len(findings)
        
        return EUAIActReport(
            compliance_percentage=score,
            article_findings=findings
        )
