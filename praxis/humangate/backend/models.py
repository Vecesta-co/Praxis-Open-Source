# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

from sqlalchemy import Column, Integer, String, JSON, DateTime, Enum
import enum
from datetime import datetime
from .database import Base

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
    agent_id = Column(String, index=True)
    session_id = Column(String, index=True)
    action_description = Column(String)
    payload = Column(JSON)
    risk_level = Column(Enum(RiskLevel), default=RiskLevel.MEDIUM)
    status = Column(Enum(CheckpointStatus), default=CheckpointStatus.PENDING)
    denial_reason = Column(String, nullable=True)
    timeout_seconds = Column(Integer, default=3600)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
