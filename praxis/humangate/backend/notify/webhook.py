# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import os
import httpx


async def notify_checkpoint(cp):
    webhook_url = os.getenv("PRAXIS_NOTIFY_WEBHOOK")
    if not webhook_url or not webhook_url.startswith(("https://", "http://")):
        return

    status_val = cp.status.value if hasattr(cp.status, "value") else str(cp.status)
    risk_val = cp.risk_level.value if hasattr(cp.risk_level, "value") else str(cp.risk_level)

    async with httpx.AsyncClient(timeout=5.0) as client:
        await client.post(
            webhook_url,
            json={
                "checkpoint_id": cp.id,
                "agent_id": cp.agent_id,
                "risk_level": risk_val,
                "status": status_val,
            },
        )
