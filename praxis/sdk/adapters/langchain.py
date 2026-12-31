# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

from typing import Any, Dict, List, Optional
from langchain.callbacks.base import BaseCallbackHandler
from ..client import PRAXISClient

class PRAXISCallbackHandler(BaseCallbackHandler):
    """
    LangChain callback handler that logs all events to CryptoLedger.
    """
    
    def __init__(self, agent_id: str, client: Optional[PRAXISClient] = None):
        self.agent_id = agent_id
        self.client = client or PRAXISClient()

    async def on_llm_start(self, serialized: Dict[str, Any], prompts: List[str], **kwargs: Any):
        await self.client.log_action(self.agent_id, "LLMRequest", {"prompts": prompts})

    async def on_llm_end(self, response: Any, **kwargs: Any):
        await self.client.log_action(self.agent_id, "LLMResponse", {"response": str(response)})

    async def on_tool_start(self, serialized: Dict[str, Any], input_str: str, **kwargs: Any):
        # Pre-flight check could be here
        await self.client.log_action(self.agent_id, "ToolCall", {"tool": serialized.get("name"), "input": input_str})
