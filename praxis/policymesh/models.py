# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

from typing import Optional, List, Any, Dict, Literal
from pydantic import BaseModel, Field

class PolicyRequest(BaseModel):
    agent_id: str
    action_type: str
    tool_name: Optional[str] = None
    payload: Optional[Dict[str, Any]] = None
    session_id: str
    trust_score: float = 1.0

class PolicyDecision(BaseModel):
    allowed: bool
    reason: str
    matched_rule: Optional[str] = None
    redacted_fields: List[str] = Field(default_factory=list)

class Rule(BaseModel):
    id: str
    action: Literal["allow", "deny"]
    agent_id: Optional[str] = None  # Glob pattern
    action_type: Optional[str] = None
    tool_name: Optional[str] = None # Glob pattern
    min_trust: Optional[float] = None
    require_fields: List[str] = Field(default_factory=list)
    redact_fields: List[str] = Field(default_factory=list)
    reason: Optional[str] = None

class PolicyConfig(BaseModel):
    version: str = "1.0"
    global_rate_limit: Optional[int] = 100
    rules: List[Rule]
