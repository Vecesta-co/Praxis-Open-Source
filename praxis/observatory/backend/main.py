# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import math
from typing import Dict
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from prometheus_client import make_asgi_app
from .metrics import ACTIONS_TOTAL, TRUST_SCORE

app = FastAPI(title="PRAXIS Observatory API", version="0.2.0")

# Mount Prometheus metrics endpoint using unified metric definitions from metrics.py
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)

# In-memory live fleet state updated via events
_fleet_state: Dict[str, Dict] = {}


@app.get("/health")
async def health():
    return {"status": "healthy", "version": "0.2.0"}


@app.get("/api/v1/fleet/status")
async def get_fleet_status():
    return {"agents": list(_fleet_state.values())}


@app.post("/api/v1/fleet/events")
async def ingest_event(event: Dict):
    agent_id = str(event.get("agent_id", "unknown"))[:128]
    action_type = str(event.get("action_type", "unknown"))[:64]
    try:
        trust_score = float(event.get("trust_score", 0.5))
    except (TypeError, ValueError) as exc:
        raise HTTPException(status_code=400, detail="trust_score must be a finite number") from exc
    if not math.isfinite(trust_score):
        raise HTTPException(status_code=400, detail="trust_score must be a finite number")
    trust_score = max(0.0, min(1.0, trust_score))
    ACTIONS_TOTAL.labels(agent_id=agent_id, action_type=action_type).inc()
    TRUST_SCORE.labels(agent_id=agent_id).set(trust_score)
    _fleet_state[agent_id] = {
        "agent_id": agent_id,
        "last_action_type": action_type,
        "trust_score": trust_score,
    }
    return {"accepted": True, "agent_id": agent_id}


@app.websocket("/ws/live")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            if len(data) > 65536:
                await websocket.close(code=1009, reason="Message too large")
                return
            await websocket.send_json({"fleet": list(_fleet_state.values())})
    except WebSocketDisconnect:
        return
