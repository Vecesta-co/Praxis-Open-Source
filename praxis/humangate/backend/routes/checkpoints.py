# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import asyncio
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List, Optional
from ..database import get_db
from ..models import Checkpoint, CheckpointStatus
from ..schemas import CheckpointCreate, CheckpointRead
from ..notify import slack, email, webhook

router = APIRouter()

@router.post("/", response_model=CheckpointRead)
async def create_checkpoint(
    checkpoint: CheckpointCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    new_cp = Checkpoint(
        agent_id=checkpoint.agent_id,
        session_id=checkpoint.session_id,
        action_description=checkpoint.action_description,
        payload=checkpoint.payload,
        risk_level=checkpoint.risk_level,
        status=CheckpointStatus.PENDING,
        timeout_seconds=checkpoint.timeout_seconds
    )
    db.add(new_cp)
    await db.commit()
    await db.refresh(new_cp)

    # 1. Notify human reviewers
    background_tasks.add_task(dispatch_notifications, new_cp)
    
    # 2. Set timeout task
    background_tasks.add_task(handle_timeout, new_cp.id, checkpoint.timeout_seconds)

    return new_cp

@router.get("/{checkpoint_id}", response_model=CheckpointRead)
async def get_checkpoint(checkpoint_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Checkpoint).filter(Checkpoint.id == checkpoint_id))
    cp = result.scalars().first()
    if not cp:
        raise HTTPException(status_code=404, detail="Checkpoint not found")
    return cp

@router.post("/{checkpoint_id}/approve")
async def approve_checkpoint(checkpoint_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Checkpoint).filter(Checkpoint.id == checkpoint_id))
    cp = result.scalars().first()
    if not cp or cp.status != CheckpointStatus.PENDING:
        raise HTTPException(status_code=400, detail="Invalid checkpoint or status")
    
    cp.status = CheckpointStatus.APPROVED
    await db.commit()
    return {"status": "approved"}

@router.post("/{checkpoint_id}/deny")
async def deny_checkpoint(checkpoint_id: int, reason: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Checkpoint).filter(Checkpoint.id == checkpoint_id))
    cp = result.scalars().first()
    if not cp or cp.status != CheckpointStatus.PENDING:
        raise HTTPException(status_code=400, detail="Invalid checkpoint or status")
    
    cp.status = CheckpointStatus.DENIED
    cp.denial_reason = reason
    await db.commit()
    return {"status": "denied", "reason": reason}

async def dispatch_notifications(cp: Checkpoint):
    # Logic to call Slack/Email/Webhook modules
    await slack.notify_checkpoint(cp)
    await email.notify_checkpoint(cp)
    await webhook.notify_checkpoint(cp)

async def handle_timeout(checkpoint_id: int, timeout: int):
    await asyncio.sleep(timeout)
    # Check status and auto-deny if still pending
    # (Implementation requires new session)
    pass
