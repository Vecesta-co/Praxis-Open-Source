# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

from fastapi import FastAPI, WebSocket
from prometheus_client import make_asgi_app, Counter, Gauge

app = FastAPI(title="PRAXIS Observatory")

# Metrics
ACTION_COUNTER = Counter("praxis_actions_total", "Total agent actions", ["agent_id", "action_type"])
TRUST_GAUGE = Gauge("praxis_agent_trust_score", "Current agent trust score", ["agent_id"])

# Add Prometheus metrics endpoint
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)

@app.get("/api/v1/fleet/status")
async def get_fleet_status():
    return {"agents": []}

@app.websocket("/ws/live")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    while True:
        data = await websocket.receive_text()
        await websocket.send_text(f"Echo: {data}")
