# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

from typing import Any, Dict, Optional
from ..client import PRAXISClient

class LangGraphAdapter:
    """
    Adapter for LangGraph to inject PRAXIS governance as a state modifier or node.
    """
    def __init__(self, client: Optional[PRAXISClient] = None):
        self.client = client or PRAXISClient()

    def get_governance_node(self):
        async def governance_node(state: Dict[str, Any]):
            agent_id = state.get("agent_id", "langgraph_agent")
            await self.client.log_action(agent_id, "GraphStep", {"state_keys": list(state.keys())})
            return state
        return governance_node
