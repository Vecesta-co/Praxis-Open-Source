# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import httpx
from typing import Optional, Dict, Any

class PRAXISClient:
    """
    Client for interacting with the PRAXIS Gateway and services.
    """
    
    def __init__(self, gateway_url: str = "http://localhost:8080"):
        self.gateway_url = gateway_url

    async def log_action(self, agent_id: str, action_type: str, payload: Dict[str, Any]):
        async with httpx.AsyncClient() as client:
            await client.post(
                f"{self.gateway_url}/ledger/append",
                json={
                    "agent_id": agent_id,
                    "action_type": action_type,
                    "payload": payload
                }
            )

    async def check_policy(self, agent_id: str, action_type: str) -> bool:
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"{self.gateway_url}/policy/check",
                json={
                    "agent_id": agent_id,
                    "action_type": action_type
                }
            )
            return resp.json().get("allowed", False)
