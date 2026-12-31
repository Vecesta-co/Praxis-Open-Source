# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import enum
from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Enum, Integer, JSON, String
from .database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class CheckpointStatus(str, enum.Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    DENIED = "DENIED"
    TIMEOUT = "TIMEOUT"


class RiskLevel(str, enum.Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class Checkpoint(Base):
    __tablename__ = "checkpoints"

    id = Column(Integer, primary_key=True, index=True)
    agent_id = Column(String, index=True, nullable=False)
    session_id = Column(String, index=True, nullable=False)
    action_description = Column(String, nullable=False)
    payload = Column(JSON)
    risk_level = Column(Enum(RiskLevel), default=RiskLevel.MEDIUM, nullable=False)
    status = Column(Enum(CheckpointStatus), default=CheckpointStatus.PENDING, nullable=False)
    denial_reason = Column(String, nullable=True)
    reviewed_by = Column(String, nullable=True)
    timeout_seconds = Column(Integer, default=3600, nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)
