# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import os
import json
import time
from typing import Any, List, Optional
from .encryption import encrypt_value, decrypt_value, derive_agent_key
from .backends.sqlite_backend import SqliteMemoryBackend

class MemoryAccessDenied(Exception):
    pass

class MeshMemory:
    """
    Sovereign agent memory with encryption-at-rest and policy-mediated access.
    """
    
    def __init__(self, master_key: Optional[str] = None, backend_url: str = "sqlite:///memory.db"):
        # Fix for Flaw 4: Fetch key from secure env or secret manager if not provided
        self.master_key = master_key or os.getenv("PRAXIS_MEMORY_MASTER_KEY")
        if not self.master_key:
            raise ValueError("PRAXIS_MEMORY_MASTER_KEY must be set for secure memory isolation")
        
        self.backend = SqliteMemoryBackend(backend_url)

    async def write(
        self, 
        agent_id: str, 
        key: str, 
        value: Any, 
        ttl_seconds: Optional[int] = None,
        scope: str = "private",
        allowed_readers: Optional[List[str]] = None
    ) -> str:
        if scope not in ("private", "shared", "org"):
            raise ValueError(f"Invalid memory scope: '{scope}'. Must be 'private', 'shared', or 'org'.")
        # 1. Serialize and encrypt with AAD binding to agent_id:key
        json_val = json.dumps(value)
        agent_key = derive_agent_key(self.master_key, agent_id)
        aad = f"{agent_id}:{key}"
        encrypted_val = encrypt_value(agent_key, json_val, aad=aad)
        
        # 2. Store
        expiry = int(time.time() + ttl_seconds) if ttl_seconds else None
        entry_id = await self.backend.store(
            agent_id=agent_id,
            key=key,
            value=encrypted_val,
            expiry=expiry,
            scope=scope,
            allowed_readers=allowed_readers
        )
        return entry_id

    async def read(self, agent_id: str, key: str, requesting_agent_id: Optional[str] = None) -> Any:
        entry = await self.backend.get(agent_id, key)
        if not entry:
            return None
        
        # 1. Access Control Check (fail-closed)
        req_id = requesting_agent_id or agent_id
        if req_id != agent_id:
            if entry["scope"] == "private":
                if not entry["allowed_readers"] or req_id not in entry["allowed_readers"]:
                    raise MemoryAccessDenied(f"Agent {req_id} denied access to {agent_id}'s memory")
            elif entry["scope"] == "shared":
                if not entry["allowed_readers"] or req_id not in entry["allowed_readers"]:
                    raise MemoryAccessDenied(f"Agent {req_id} not in allowed_readers for {agent_id}'s shared memory")
        
        # 2. Decrypt and verify AAD binding
        agent_key = derive_agent_key(self.master_key, agent_id)
        aad = f"{agent_id}:{key}"
        decrypted_val = decrypt_value(agent_key, entry["value"], aad=aad)
        return json.loads(decrypted_val)

    async def delete(self, agent_id: str, key: str) -> bool:
        return await self.backend.delete(agent_id, key)

    async def expire_stale(self) -> int:
        return await self.backend.delete_expired(int(time.time()))
