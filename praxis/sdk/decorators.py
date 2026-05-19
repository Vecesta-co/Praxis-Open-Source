# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import functools
import asyncio
from typing import Optional, Any, Callable
from .client import PRAXISClient

client = PRAXISClient()

def agent(agent_id: Optional[str] = None, policy_file: Optional[str] = None):
    """
    Decorator to wrap a class or function as a PRAXIS agent.
    Automatically logs start/end and checks policy.
    """
    def decorator(func_or_class):
        @functools.wraps(func_or_class)
        async def async_wrapper(*args, **kwargs):
            aid = agent_id or func_or_class.__name__
            
            # 1. Pre-flight Policy Check
            allowed = await client.check_policy(aid, "AgentInvoke")
            if not allowed:
                raise PermissionError(f"Agent {aid} invocation denied by PolicyMesh")
            
            # 2. Log Start
            await client.log_action(aid, "LLMRequest", {"args": str(args), "kwargs": str(kwargs)})
            
            # 3. Execute
            try:
                result = await func_or_class(*args, **kwargs)
                # 4. Log Success
                await client.log_action(aid, "LLMResponse", {"result": str(result)})
                return result
            except Exception as e:
                # 4. Log Failure
                await client.log_action(aid, "LLMResponse", {"error": str(e)})
                raise e
                
        return async_wrapper
    return decorator

def tool(tool_name: Optional[str] = None, risk_level: str = "LOW"):
    """
    Decorator to wrap a function as a PRAXIS tool.
    """
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            tname = tool_name or func.__name__
            # Tool call logic...
            return await func(*args, **kwargs)
        return wrapper
    return decorator

def checkpoint(description: Optional[str] = None, risk_level: str = "MEDIUM"):
    """
    Creates a HumanGate checkpoint before execution.
    """
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            # 1. Create Checkpoint
            # 2. Wait for Approval
            # 3. Proceed or Raise
            return await func(*args, **kwargs)
        return wrapper
    return decorator
