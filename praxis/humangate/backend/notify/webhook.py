# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import httpx
import os

async def notify_checkpoint(cp):
    webhook_url = os.getenv("PRAXIS_NOTIFY_WEBHOOK")
    if not webhook_url:
        return
        
    async with httpx.AsyncClient() as client:
        await client.post(webhook_url, json={"checkpoint_id": cp.id, "agent_id": cp.agent_id, "status": cp.status})
