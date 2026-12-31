# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

from .models import PolicyDecision, PolicyRequest


class CedarBridge:
    """
    Placeholder bridge for future Cedar Policy Language engine integration.

    SECURITY: Fails closed (returns allowed=False) because a real Cedar
    evaluator is not bundled in this build. Never treat this stub as an
    active authorization backend.
    """

    def evaluate(self, request: PolicyRequest, cedar_policy: str) -> PolicyDecision:
        return PolicyDecision(
            allowed=False,
            decision="deny",
            reason="Cedar engine integration is not installed; failing closed.",
            matched_rule="system.cedar_unavailable",
            matched_rules=["system.cedar_unavailable"],
            explanation=["CedarBridge is not yet connected to a real Cedar evaluator."],
        )
