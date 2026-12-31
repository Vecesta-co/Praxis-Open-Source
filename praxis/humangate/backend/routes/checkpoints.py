# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import hmac
import os
from datetime import datetime, timedelta, timezone
from typing import List, Optional

from fastapi import APIRouter, BackgroundTasks, Depends, Header, HTTPException, Query
from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from ..database import get_db
from ..models import Checkpoint, CheckpointStatus
from ..schemas import ApprovalRequest, CheckpointCreate, CheckpointRead

router = APIRouter()


def require_reviewer_auth(
    x_reviewer_token: Optional[str] = Header(default=None, alias="X-Reviewer-Token"),
) -> str:
    """
    Require a valid reviewer bearer token configured via PRAXIS_HUMANGATE_TOKEN.
    Fails closed (503) if the server token is unset in the environment.
    """
    expected = os.getenv("PRAXIS_HUMANGATE_TOKEN")
    if not expected:
        raise HTTPException(
            status_code=503,
            detail="HumanGate reviewer authentication is not configured (set PRAXIS_HUMANGATE_TOKEN).",
        )
    if not x_reviewer_token or not hmac.compare_digest(x_reviewer_token, expected):
        raise HTTPException(status_code=401, detail="Invalid or missing X-Reviewer-Token header.")
    return x_reviewer_token


def _is_expired(cp: Checkpoint) -> bool:
    if not cp.expires_at:
        return False
    exp = cp.expires_at
    if exp.tzinfo is None:
        exp = exp.replace(tzinfo=timezone.utc)
    return datetime.now(timezone.utc) >= exp


@router.get("/", response_model=List[CheckpointRead])
async def list_checkpoints(
    status: Optional[CheckpointStatus] = Query(default=None),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Checkpoint).order_by(Checkpoint.created_at.desc())
    if status is not None:
        stmt = stmt.filter(Checkpoint.status == status)
    result = await db.execute(stmt)
    checkpoints = result.scalars().all()
    for cp in checkpoints:
        if cp.status == CheckpointStatus.PENDING and _is_expired(cp):
            cp.status = CheckpointStatus.TIMEOUT
    await db.commit()
    return checkpoints


@router.post("/", response_model=CheckpointRead, status_code=201)
async def create_checkpoint(
    checkpoint: CheckpointCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    new_cp = Checkpoint(
        agent_id=checkpoint.agent_id,
        session_id=checkpoint.session_id,
        action_description=checkpoint.action_description,
        payload=checkpoint.payload,
        risk_level=checkpoint.risk_level,
        status=CheckpointStatus.PENDING,
        timeout_seconds=checkpoint.timeout_seconds,
        expires_at=now + timedelta(seconds=checkpoint.timeout_seconds),
        created_at=now,
        updated_at=now,
    )
    db.add(new_cp)
    await db.commit()
    await db.refresh(new_cp)

    background_tasks.add_task(dispatch_notifications, new_cp)
    return new_cp


@router.get("/{checkpoint_id}", response_model=CheckpointRead)
async def get_checkpoint(checkpoint_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Checkpoint).filter(Checkpoint.id == checkpoint_id))
    cp = result.scalars().first()
    if not cp:
        raise HTTPException(status_code=404, detail="Checkpoint not found")
    if cp.status == CheckpointStatus.PENDING and _is_expired(cp):
        cp.status = CheckpointStatus.TIMEOUT
        await db.commit()
        await db.refresh(cp)
    return cp


@router.post("/{checkpoint_id}/approve", response_model=CheckpointRead)
async def approve_checkpoint(
    checkpoint_id: int,
    request: ApprovalRequest,
    _token: str = Depends(require_reviewer_auth),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Checkpoint).filter(Checkpoint.id == checkpoint_id))
    cp = result.scalars().first()
    if not cp:
        raise HTTPException(status_code=404, detail="Checkpoint not found")
    if cp.status == CheckpointStatus.PENDING and _is_expired(cp):
        cp.status = CheckpointStatus.TIMEOUT
        await db.commit()
        raise HTTPException(status_code=409, detail="Checkpoint has expired (TIMEOUT)")

    # Atomic conditional update to prevent concurrent double-approval / approve+deny races
    stmt = (
        update(Checkpoint)
        .where(Checkpoint.id == checkpoint_id, Checkpoint.status == CheckpointStatus.PENDING)
        .values(
            status=CheckpointStatus.APPROVED,
            reviewed_by=request.reviewer_id,
            denial_reason=request.reason,
            updated_at=datetime.now(timezone.utc),
        )
    )
    upd = await db.execute(stmt)
    await db.commit()
    if upd.rowcount == 0:
        raise HTTPException(status_code=409, detail="Checkpoint already processed")

    refreshed = await db.execute(select(Checkpoint).filter(Checkpoint.id == checkpoint_id))
    return refreshed.scalars().first()


@router.post("/{checkpoint_id}/deny", response_model=CheckpointRead)
async def deny_checkpoint(
    checkpoint_id: int,
    request: ApprovalRequest,
    _token: str = Depends(require_reviewer_auth),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Checkpoint).filter(Checkpoint.id == checkpoint_id))
    cp = result.scalars().first()
    if not cp:
        raise HTTPException(status_code=404, detail="Checkpoint not found")
    if cp.status == CheckpointStatus.PENDING and _is_expired(cp):
        cp.status = CheckpointStatus.TIMEOUT
        await db.commit()
        raise HTTPException(status_code=409, detail="Checkpoint has expired (TIMEOUT)")

    stmt = (
        update(Checkpoint)
        .where(Checkpoint.id == checkpoint_id, Checkpoint.status == CheckpointStatus.PENDING)
        .values(
            status=CheckpointStatus.DENIED,
            reviewed_by=request.reviewer_id,
            denial_reason=request.reason,
            updated_at=datetime.now(timezone.utc),
        )
    )
    upd = await db.execute(stmt)
    await db.commit()
    if upd.rowcount == 0:
        raise HTTPException(status_code=409, detail="Checkpoint already processed")

    refreshed = await db.execute(select(Checkpoint).filter(Checkpoint.id == checkpoint_id))
    return refreshed.scalars().first()


async def dispatch_notifications(cp: Checkpoint):
    import logging
    from ..notify import email as email_mod, slack as slack_mod, webhook as webhook_mod

    logger = logging.getLogger(__name__)
    for notifier in (slack_mod, email_mod, webhook_mod):
        try:
            await notifier.notify_checkpoint(cp)
        except Exception as exc:
            # Notification delivery failure must not corrupt checkpoint state
            logger.warning("HumanGate notification failed (%s): %s", notifier.__name__, exc)
