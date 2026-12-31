# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

from datetime import datetime
from typing import Any, Dict, Optional
from pydantic import BaseModel, ConfigDict, Field
from .models import CheckpointStatus, RiskLevel


class CheckpointBase(BaseModel):
    agent_id: str = Field(..., min_length=1)
    session_id: str = Field(..., min_length=1)
    action_description: str = Field(..., min_length=1)
    payload: Optional[Dict[str, Any]] = None
    risk_level: RiskLevel = RiskLevel.MEDIUM
    timeout_seconds: int = Field(default=3600, ge=1, le=86400 * 7)


class CheckpointCreate(CheckpointBase):
    pass


class CheckpointRead(CheckpointBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: CheckpointStatus
    denial_reason: Optional[str] = None
    reviewed_by: Optional[str] = None
    expires_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime


class ApprovalRequest(BaseModel):
    reviewer_id: str = Field(..., min_length=1)
    reason: Optional[str] = None
