# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import fnmatch
import threading
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .models import PolicyConfig, PolicyDecision, PolicyRequest, Rule
from .parser import parse_policy_file

_RISK_ORDER = {"LOW": 0, "MEDIUM": 1, "HIGH": 2, "CRITICAL": 3}

# Heuristic keyword weights for explainable risk estimation.
# NOTE: These are deterministic engineering heuristics, NOT calibrated probabilities.
_HIGH_RISK_TOOL_PATTERNS: List[Tuple[str, float, str]] = [
    ("*delete*", 0.35, "Tool name suggests destructive deletion"),
    ("*drop*", 0.45, "Tool name suggests database/resource drop"),
    ("*exec*", 0.40, "Tool name suggests arbitrary execution"),
    ("*shell*", 0.45, "Tool name suggests shell command execution"),
    ("*payment*", 0.40, "Tool name involves financial transactions"),
    ("*transfer*", 0.40, "Tool name involves value/fund transfer"),
    ("*secret*", 0.35, "Tool name touches secrets or credentials"),
    ("*email*", 0.20, "Tool name performs external communication"),
    ("*deploy*", 0.30, "Tool name modifies deployment state"),
    ("*write*", 0.15, "Tool name performs state mutation"),
]


def score_action_risk(request: PolicyRequest) -> Tuple[float, str, List[str]]:
    """
    Compute an explainable heuristic risk score in [0.0, 1.0].

    This is NOT a scientifically validated probability model; it combines
    explicit factors (tool sensitivity, trust deficit, delegation depth)
    for deterministic governance routing and explanation.
    """
    score = 0.05
    reasons: List[str] = ["Base action risk: 0.05"]

    tool_lower = (request.tool_name or "").lower()
    for pattern, weight, note in _HIGH_RISK_TOOL_PATTERNS:
        if tool_lower and fnmatch.fnmatch(tool_lower, pattern):
            score += weight
            reasons.append(f"+{weight:.2f}: {note} ('{request.tool_name}')")
            break

    trust_deficit = max(0.0, 1.0 - request.trust_score)
    if trust_deficit > 0:
        trust_contrib = round(trust_deficit * 0.35, 3)
        score += trust_contrib
        reasons.append(f"+{trust_contrib:.2f}: Trust deficit (trust_score={request.trust_score:.2f})")

    if request.delegated_by:
        score += 0.10
        reasons.append(f"+0.10: Delegated execution (delegated_by='{request.delegated_by}')")

    score = round(max(0.0, min(1.0, score)), 3)
    if score >= 0.75:
        level = "CRITICAL"
    elif score >= 0.50:
        level = "HIGH"
    elif score >= 0.25:
        level = "MEDIUM"
    else:
        level = "LOW"
    return score, level, reasons


class PolicyEngine:
    """
    Declarative PolicyMesh engine with strict fail-closed precedence:
        1. Identity format check (namespaced agent_id: domain/env/id)
        2. Rate limiting (thread-safe sliding window)
        3. Delegation scope attenuation check (child cannot exceed parent scope)
        4. Rule matching with DENY-OVERRIDES -> REQUIRE_APPROVAL -> ALLOW -> DEFAULT DENY
    """

    def __init__(self, policy_path: Optional[str | Path] = None, config: Optional[PolicyConfig] = None):
        self.policy_path: Optional[Path] = Path(policy_path) if policy_path else None
        self._lock = threading.Lock()
        self._rate_limits: Dict[str, List[float]] = {}
        self.load_error: Optional[str] = None
        if config is not None:
            self.config = config
        else:
            self.config = self._load_policy()

    def _load_policy(self) -> PolicyConfig:
        if not self.policy_path or not self.policy_path.exists():
            self.load_error = f"Policy file not found: {self.policy_path}"
            return PolicyConfig(rules=[])
        try:
            cfg = parse_policy_file(self.policy_path)
            self.load_error = None
            return cfg
        except ValueError as exc:
            # Fail closed: retain empty rules and record the error
            self.load_error = str(exc)
            return PolicyConfig(rules=[])

    def reload(self) -> bool:
        """Reload policy from disk safely (keeps previous config on error? No — fails closed on invalid)."""
        new_cfg = self._load_policy()
        with self._lock:
            self.config = new_cfg
        return self.load_error is None

    async def evaluate(self, request: PolicyRequest, count_rate_limit: bool = True) -> PolicyDecision:
        explanation: List[str] = []
        risk_score, risk_level, risk_reasons = score_action_risk(request)
        explanation.extend(risk_reasons)

        # 0. Policy load error -> fail closed
        if self.load_error:
            return PolicyDecision(
                allowed=False,
                decision="deny",
                reason=f"Policy engine fail-closed: {self.load_error}",
                matched_rule="system.policy_load_error",
                matched_rules=["system.policy_load_error"],
                risk_score=risk_score,
                risk_level=risk_level,
                explanation=explanation + ["Policy configuration failed to load; denying by default."],
            )

        # 1. Enforce namespaced agent IDs (e.g. org/env/agent)
        if not request.agent_id or "/" not in request.agent_id:
            return PolicyDecision(
                allowed=False,
                decision="deny",
                reason=f"Invalid Agent ID format: '{request.agent_id}'. Must be namespaced (e.g. org/env/agent).",
                matched_rule="system.identity_enforcement",
                matched_rules=["system.identity_enforcement"],
                risk_score=risk_score,
                risk_level=risk_level,
                explanation=explanation + ["Rejected unnamespaced agent identity."],
            )

        # 2. Enforce delegation tool scope if present
        if request.allowed_tools_scope is not None and request.tool_name:
            permitted = any(
                fnmatch.fnmatch(request.tool_name, pat) for pat in request.allowed_tools_scope
            )
            if not permitted:
                return PolicyDecision(
                    allowed=False,
                    decision="deny",
                    reason=(
                        f"Delegation boundary violation: tool '{request.tool_name}' is outside "
                        f"delegated scope {request.allowed_tools_scope}."
                    ),
                    matched_rule="system.delegation_boundary",
                    matched_rules=["system.delegation_boundary"],
                    risk_score=risk_score,
                    risk_level=risk_level,
                    explanation=explanation + ["Blocked tool exceeding delegated scope."],
                )

        # 3. Rate limit check
        if count_rate_limit and not self._check_rate_limit(request.agent_id):
            return PolicyDecision(
                allowed=False,
                decision="deny",
                reason=f"Rate limit exceeded for agent {request.agent_id}",
                matched_rule="system.rate_limit",
                matched_rules=["system.rate_limit"],
                risk_score=risk_score,
                risk_level=risk_level,
                explanation=explanation + [f"Exceeded {self.config.global_rate_limit} requests/60s."],
            )

        # 4. Evaluate ALL matching rules with strict precedence:
        #    DENY > REQUIRE_APPROVAL > ALLOW > DEFAULT DENY
        deny_matches: List[Rule] = []
        approval_matches: List[Rule] = []
        allow_matches: List[Rule] = []

        for rule in self.config.rules:
            if self._rule_matches(rule, request, risk_level):
                if rule.action == "deny":
                    deny_matches.append(rule)
                elif rule.action == "require_approval":
                    approval_matches.append(rule)
                else:
                    allow_matches.append(rule)

        all_matched_ids = [r.id for r in (*deny_matches, *approval_matches, *allow_matches)]

        if deny_matches:
            top = sorted(deny_matches, key=lambda r: r.priority, reverse=True)[0]
            explanation.append(f"Matched deny rule '{top.id}' (deny-overrides precedence).")
            return PolicyDecision(
                allowed=False,
                decision="deny",
                reason=top.reason or f"Action denied by policy rule '{top.id}'",
                matched_rule=top.id,
                matched_rules=all_matched_ids,
                risk_score=risk_score,
                risk_level=risk_level,
                explanation=explanation,
            )

        if approval_matches:
            top = sorted(approval_matches, key=lambda r: r.priority, reverse=True)[0]
            redacted = sorted({f for r in (*approval_matches, *allow_matches) for f in r.redact_fields})
            explanation.append(f"Matched require_approval rule '{top.id}'; pausing for HumanGate review.")
            return PolicyDecision(
                allowed=False,
                decision="require_approval",
                requires_approval=True,
                reason=top.reason or f"Action requires human approval per rule '{top.id}'",
                matched_rule=top.id,
                matched_rules=all_matched_ids,
                redacted_fields=redacted,
                risk_score=risk_score,
                risk_level=risk_level,
                explanation=explanation,
            )

        if allow_matches:
            top = sorted(allow_matches, key=lambda r: r.priority, reverse=True)[0]
            redacted = sorted({f for r in allow_matches for f in r.redact_fields})
            explanation.append(f"Matched allow rule '{top.id}' with no conflicting deny or approval rules.")
            return PolicyDecision(
                allowed=True,
                decision="allow",
                reason=top.reason or f"Action allowed by policy rule '{top.id}'",
                matched_rule=top.id,
                matched_rules=all_matched_ids,
                redacted_fields=redacted,
                risk_score=risk_score,
                risk_level=risk_level,
                explanation=explanation,
            )

        explanation.append("No policy rule matched; applying fail-closed default deny.")
        return PolicyDecision(
            allowed=False,
            decision="deny",
            reason="No matching policy rule found (Default Deny)",
            matched_rule="system.default_deny",
            matched_rules=[],
            risk_score=risk_score,
            risk_level=risk_level,
            explanation=explanation,
        )

    async def simulate(self, requests: List[PolicyRequest]) -> List[Dict[str, Any]]:
        """Dry-run policy evaluation without consuming rate-limit budget."""
        results = []
        for req in requests:
            decision = await self.evaluate(req, count_rate_limit=False)
            results.append({"request": req.model_dump(), "decision": decision.model_dump()})
        return results

    def _rule_matches(self, rule: Rule, request: PolicyRequest, risk_level: str) -> bool:
        if rule.agent_id and not fnmatch.fnmatch(request.agent_id, rule.agent_id):
            return False
        if rule.action_type and not fnmatch.fnmatch(request.action_type, rule.action_type):
            return False
        if rule.tool_name and (not request.tool_name or not fnmatch.fnmatch(request.tool_name, rule.tool_name)):
            return False
        if rule.min_trust is not None and request.trust_score < rule.min_trust:
            return False
        if rule.max_risk is not None and _RISK_ORDER[risk_level] > _RISK_ORDER[rule.max_risk]:
            return False
        if rule.require_fields:
            payload = request.payload or {}
            for field in rule.require_fields:
                if field not in payload:
                    return False
        return True

    def _check_rate_limit(self, agent_id: str) -> bool:
        now = time.monotonic()
        window = 60.0
        limit = self.config.global_rate_limit
        with self._lock:
            timestamps = [t for t in self._rate_limits.get(agent_id, []) if now - t < window]
            if len(timestamps) >= limit:
                self._rate_limits[agent_id] = timestamps
                return False
            timestamps.append(now)
            self._rate_limits[agent_id] = timestamps
            return True
