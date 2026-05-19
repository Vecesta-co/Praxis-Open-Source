# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from ..database import get_db
from ..models import Checkpoint, CheckpointStatus
from ..schemas import ApprovalRequest

router = APIRouter()

@router.post("/{checkpoint_id}/approve")
async def approve(checkpoint_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Checkpoint).filter(Checkpoint.id == checkpoint_id))
    cp = result.scalars().first()
    if not cp:
        raise HTTPException(status_code=404, detail="Checkpoint not found")
    
    if cp.status != CheckpointStatus.PENDING:
        raise HTTPException(status_code=400, detail="Checkpoint already processed")
    
    cp.status = CheckpointStatus.APPROVED
    await db.commit()
    return {"status": "approved"}

@router.post("/{checkpoint_id}/deny")
async def deny(checkpoint_id: int, request: ApprovalRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Checkpoint).filter(Checkpoint.id == checkpoint_id))
    cp = result.scalars().first()
    if not cp:
        raise HTTPException(status_code=404, detail="Checkpoint not found")
    
    if cp.status != CheckpointStatus.PENDING:
        raise HTTPException(status_code=400, detail="Checkpoint already processed")
    
    cp.status = CheckpointStatus.DENIED
    cp.denial_reason = request.reason
    await db.commit()
    return {"status": "denied", "reason": request.reason}
