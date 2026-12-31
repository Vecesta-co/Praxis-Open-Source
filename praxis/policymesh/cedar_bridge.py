# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import fnmatch
import re
from typing import List, Tuple

from .models import PolicyDecision, PolicyRequest

# Matches basic Cedar policy statements:
#   permit(principal, action, resource);
#   forbid(principal == Agent::"org/env/bot", action == Action::"ToolCall", resource == Tool::"drop_*");
_STMT_RE = re.compile(
    r"\b(?P<effect>permit|forbid)\s*\((?P<body>[^)]*)\)\s*;",
    re.DOTALL,
)
_CLAUSE_RE = re.compile(
    r"(?P<field>principal|action|resource)\s*==\s*(?:[A-Za-z0-9_]+::)?\"(?P<value>[^\"]+)\""
)


def _parse_statements(cedar_policy: str) -> List[Tuple[str, dict]]:
    statements: List[Tuple[str, dict]] = []
    for match in _STMT_RE.finditer(cedar_policy):
        effect = match.group("effect")
        body = match.group("body").strip()
        constraints = {m.group("field"): m.group("value") for m in _CLAUSE_RE.finditer(body)}
        statements.append((effect, constraints))
    return statements


class CedarBridge:
    """
    Deterministic, fail-closed evaluator for a safe core subset of Cedar policies.

    Supports `permit(...)` and `forbid(...)` statements with optional exact/glob
    constraints on `principal`, `action`, and `resource`.
    Enforces Cedar semantics: FORBID overrides PERMIT; default is DENY.
    """

    def evaluate(self, request: PolicyRequest, cedar_policy: str) -> PolicyDecision:
        if not cedar_policy or not cedar_policy.strip():
            return PolicyDecision(
                allowed=False,
                decision="deny",
                reason="Empty Cedar policy; failing closed.",
                matched_rule="system.cedar_empty",
                matched_rules=["system.cedar_empty"],
                explanation=["No Cedar statements supplied."],
            )

        statements = _parse_statements(cedar_policy)
        if not statements:
            return PolicyDecision(
                allowed=False,
                decision="deny",
                reason="No valid Cedar permit/forbid statements found; failing closed.",
                matched_rule="system.cedar_parse_error",
                matched_rules=["system.cedar_parse_error"],
                explanation=["Policy could not be parsed into supported Cedar statements."],
            )

        forbid_hits: List[str] = []
        permit_hits: List[str] = []
        resource_val = request.tool_name or ""

        for idx, (effect, constraints) in enumerate(statements):
            if "principal" in constraints and not fnmatch.fnmatch(request.agent_id, constraints["principal"]):
                continue
            if "action" in constraints and not fnmatch.fnmatch(request.action_type, constraints["action"]):
                continue
            if "resource" in constraints and not fnmatch.fnmatch(resource_val, constraints["resource"]):
                continue
            rule_id = f"cedar.{effect}_{idx}"
            if effect == "forbid":
                forbid_hits.append(rule_id)
            else:
                permit_hits.append(rule_id)

        if forbid_hits:
            return PolicyDecision(
                allowed=False,
                decision="deny",
                reason=f"Denied by Cedar forbid rule ({forbid_hits[0]}).",
                matched_rule=forbid_hits[0],
                matched_rules=forbid_hits + permit_hits,
                explanation=["Cedar forbid-overrides precedence applied."],
            )
        if permit_hits:
            return PolicyDecision(
                allowed=True,
                decision="allow",
                reason=f"Permitted by Cedar rule ({permit_hits[0]}).",
                matched_rule=permit_hits[0],
                matched_rules=permit_hits,
                explanation=["Matched Cedar permit statement with no conflicting forbid."],
            )
        return PolicyDecision(
            allowed=False,
            decision="deny",
            reason="No matching Cedar permit statement (Default Deny).",
            matched_rule="system.cedar_default_deny",
            matched_rules=[],
            explanation=["Default deny applied under Cedar semantics."],
        )
