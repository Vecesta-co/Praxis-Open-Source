# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

from typing import Any, Dict, Optional
from ..client import PRAXISClient

class HaystackAdapter:
    """
    Adapter for Haystack 2.0 pipelines to inject PRAXIS governance.
    """
    def __init__(self, client: Optional[PRAXISClient] = None):
        self.client = client or PRAXISClient()

    def wrap_component(self, component: Any, agent_id: str):
        original_run = component.run
        
        def tracked_run(*args, **kwargs):
            # Sync wrapper for Haystack components
            import asyncio
            loop = asyncio.get_event_loop()
            loop.run_until_complete(self.client.log_action(agent_id, "ComponentRun", {"name": component.__class__.__name__}))
            return original_run(*args, **kwargs)
            
        component.run = tracked_run
        return component
