# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import json
import os
from typing import Any, Dict

import httpx


class IPFSPublisher:
    """
    Publishes evaluation results to an IPFS Kubo HTTP RPC node (`/api/v0/add`).
    Raises RuntimeError if no node URL is reachable or the response lacks a CID.
    """

    def __init__(self, gateway_url: str | None = None, timeout: float = 15.0):
        self.gateway_url = (gateway_url or os.getenv("PRAXIS_IPFS_API_URL", "http://127.0.0.1:5001")).rstrip("/")
        self.timeout = timeout

    async def publish(self, result: Dict[str, Any]) -> str:
        payload = json.dumps(result, sort_keys=True, separators=(",", ":")).encode("utf-8")
        url = f"{self.gateway_url}/api/v0/add"
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            resp = await client.post(
                url,
                files={"file": ("eval_result.json", payload, "application/json")},
            )
        if resp.status_code >= 400:
            raise RuntimeError(f"IPFS publish failed (HTTP {resp.status_code}): {resp.text}")
        data = resp.json()
        cid = data.get("Hash")
        if not cid:
            raise RuntimeError("IPFS node response missing 'Hash' CID field")
        return str(cid)
