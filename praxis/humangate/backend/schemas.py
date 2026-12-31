# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

from pydantic import BaseModel
from typing import Optional, Any, Dict
from datetime import datetime
from .models import CheckpointStatus, RiskLevel

class CheckpointBase(BaseModel):
    agent_id: str
    session_id: str
    action_description: str
    payload: Optional[Dict[str, Any]] = None
    risk_level: RiskLevel = RiskLevel.MEDIUM
    timeout_seconds: int = 3600

class CheckpointCreate(CheckpointBase):
    pass

class CheckpointRead(CheckpointBase):
    id: int
    status: CheckpointStatus
    denial_reason: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class ApprovalRequest(BaseModel):
    reason: Optional[str] = None
