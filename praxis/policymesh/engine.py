# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import fnmatch
from pathlib import Path
from typing import Optional, List, Any, Dict
import yaml
from .models import PolicyRequest, PolicyDecision, PolicyConfig, Rule

class PolicyEngine:
    def __init__(self, policy_path: str | Path):
        self.policy_path = Path(policy_path)
        self.config: PolicyConfig = self._load_policy()
        self._rate_limits: Dict[str, List[float]] = {}

    def _load_policy(self) -> PolicyConfig:
        if not self.policy_path.exists():
            return PolicyConfig(rules=[])
        with open(self.policy_path, "r") as f:
            data = yaml.safe_load(f)
            return PolicyConfig(**data)

    async def evaluate(self, request: PolicyRequest) -> PolicyDecision:
        # Fix for Flaw 8: Enforce namespaced agent IDs (e.g. domain/namespace/id)
        if "/" not in request.agent_id:
            return PolicyDecision(
                allowed=False,
                reason=f"Invalid Agent ID format: '{request.agent_id}'. Must be namespaced (e.g. org/env/agent).",
                matched_rule="system.identity_enforcement"
            )

        if not self._check_rate_limit(request.agent_id):
            return PolicyDecision(
                allowed=False,
                reason=f"Rate limit exceeded for agent {request.agent_id}",
                matched_rule="system.rate_limit"
            )

        for rule in self.config.rules:
            if self._rule_matches(rule, request):
                if rule.action == "deny":
                    return PolicyDecision(
                        allowed=False,
                        reason=rule.reason or "Action denied by policy",
                        matched_rule=rule.id
                    )
                
                redacted = rule.redact_fields or []
                return PolicyDecision(
                    allowed=True,
                    reason="Action allowed by policy",
                    matched_rule=rule.id,
                    redacted_fields=redacted
                )

        return PolicyDecision(
            allowed=False,
            reason="No matching policy rule found (Default Deny)",
            matched_rule="system.default_deny"
        )

    def _rule_matches(self, rule: Rule, request: PolicyRequest) -> bool:
        if rule.agent_id and not fnmatch.fnmatch(request.agent_id, rule.agent_id):
            return False
        if rule.action_type and request.action_type != rule.action_type:
            return False
        if rule.tool_name and (not request.tool_name or not fnmatch.fnmatch(request.tool_name, rule.tool_name)):
            return False
        if rule.min_trust is not None and request.trust_score < rule.min_trust:
            return False
        if rule.require_fields:
            payload = request.payload or {}
            for field in rule.require_fields:
                if field not in payload:
                    return False
        return True

    def _check_rate_limit(self, agent_id: str) -> bool:
        import time
        now = time.time()
        window = 60
        limit = self.config.global_rate_limit or 100
        if agent_id not in self._rate_limits:
            self._rate_limits[agent_id] = []
        self._rate_limits[agent_id] = [t for t in self._rate_limits[agent_id] if now - t < window]
        if len(self._rate_limits[agent_id]) >= limit:
            return False
        self._rate_limits[agent_id].append(now)
        return True
