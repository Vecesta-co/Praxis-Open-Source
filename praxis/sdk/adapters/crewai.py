# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

from typing import Any, Optional
from ..client import PRAXISClient

class CrewAIAdapter:
    """
    Adapter for CrewAI agents to inject PRAXIS governance.
    """
    def __init__(self, client: Optional[PRAXISClient] = None):
        self.client = client or PRAXISClient()

    def wrap_agent(self, agent: Any):
        original_execute = agent.execute_task
        
        async def tracked_execute(task, context=None, tools=None):
            agent_id = getattr(agent, 'role', 'crewai_agent')
            await self.client.log_action(agent_id, "LLMRequest", {"task": str(task)})
            try:
                result = original_execute(task, context, tools)
                await self.client.log_action(agent_id, "LLMResponse", {"result": str(result)})
                return result
            except Exception as e:
                await self.client.log_action(agent_id, "LLMResponse", {"error": str(e)})
                raise e
        
        agent.execute_task = tracked_execute
        return agent
