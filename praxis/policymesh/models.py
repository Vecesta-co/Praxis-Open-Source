# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field


class PolicyRequest(BaseModel):
    agent_id: str
    action_type: str
    tool_name: Optional[str] = None
    payload: Optional[Dict[str, Any]] = None
    session_id: str
    trust_score: float = Field(default=0.5, ge=0.0, le=1.0)
    delegated_by: Optional[str] = None
    allowed_tools_scope: Optional[List[str]] = None


class PolicyDecision(BaseModel):
    allowed: bool
    reason: str
    decision: Literal["allow", "deny", "require_approval"] = "deny"
    requires_approval: bool = False
    matched_rule: Optional[str] = None
    matched_rules: List[str] = Field(default_factory=list)
    redacted_fields: List[str] = Field(default_factory=list)
    risk_score: float = Field(default=0.0, ge=0.0, le=1.0)
    risk_level: Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"] = "LOW"
    explanation: List[str] = Field(default_factory=list)


class Rule(BaseModel):
    id: str
    action: Literal["allow", "deny", "require_approval"]
    agent_id: Optional[str] = None  # Glob pattern
    action_type: Optional[str] = None  # Exact or glob pattern
    tool_name: Optional[str] = None  # Glob pattern
    min_trust: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    max_risk: Optional[Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"]] = None
    require_fields: List[str] = Field(default_factory=list)
    redact_fields: List[str] = Field(default_factory=list)
    reason: Optional[str] = None
    priority: int = 0


class PolicyConfig(BaseModel):
    version: str = "1.0"
    global_rate_limit: int = Field(default=100, ge=1)
    default_action: Literal["deny"] = "deny"
    rules: List[Rule] = Field(default_factory=list)
