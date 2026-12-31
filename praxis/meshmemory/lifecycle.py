# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import asyncio
import time
from .store import MeshMemory

class MemoryLifecycleManager:
    """
    Background worker that handles memory TTL and cleanup.
    """
    def __init__(self, store: MeshMemory, interval_seconds: int = 3600):
        self.store = store
        self.interval = interval_seconds
        self._running = False

    async def start(self):
        self._running = True
        while self._running:
            deleted_count = await self.store.expire_stale()
            if deleted_count > 0:
                print(f"Lifecycle: Cleaned up {deleted_count} expired memory entries.")
            await asyncio.sleep(self.interval)

    def stop(self):
        self._running = False
