# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from .database import engine, Base, get_db
from .routes import checkpoints, approvals

app = FastAPI(
    title="HumanGate API",
    description="PRAXIS Human-in-the-loop governance service",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup():
    # In production, use migrations (Alembic)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

app.include_router(checkpoints.router, prefix="/checkpoints", tags=["checkpoints"])
app.include_router(approvals.router, prefix="/approvals", tags=["approvals"])

@app.get("/health")
async def health():
    return {"status": "healthy"}
