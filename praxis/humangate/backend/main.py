# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import Base, engine
from .routes import checkpoints


@asynccontextmanager
async def lifespan(_app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(
    title="HumanGate API",
    description="PRAXIS Human-in-the-loop governance service",
    version="0.2.0",
    lifespan=lifespan,
)

# Restrict CORS to explicitly configured origins (never wildcard with credentials)
allowed_origins = [
    o.strip()
    for o in os.getenv("PRAXIS_CORS_ORIGINS", "http://localhost:3000,http://localhost:8082").split(",")
    if o.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "X-Reviewer-Token"],
)

app.include_router(checkpoints.router, prefix="/checkpoints", tags=["checkpoints"])
app.include_router(checkpoints.router, prefix="/approvals", tags=["approvals"])


@app.get("/health")
async def health():
    return {"status": "healthy", "version": "0.2.0"}
