# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

"""
PRAXIS SDK decorators wrapping agents, tools, and human checkpoints.

All decorators enforce governance at the execution boundary using the active
`GovernanceRuntime`. If no runtime is configured, decorators FAIL CLOSED
(raising RuntimeError) instead of silently bypassing policy checks.
"""

from __future__ import annotations

import functools
import uuid
from typing import Any, Callable, Optional

from ..core.runtime import GovernanceRuntime

_active_runtime: Optional[GovernanceRuntime] = None


def configure_runtime(runtime: GovernanceRuntime) -> None:
    """Register the process-wide GovernanceRuntime used by SDK decorators."""
    global _active_runtime
    _active_runtime = runtime


def get_runtime() -> GovernanceRuntime:
    if _active_runtime is None:
        raise RuntimeError(
            "PRAXIS GovernanceRuntime is not configured. Call configure_runtime(runtime) "
            "before executing governed agents or tools (fail-closed)."
        )
    return _active_runtime


def agent(
    agent_id: str,
    runtime: Optional[GovernanceRuntime] = None,
    session_id: Optional[str] = None,
):
    """Wrap an async agent entrypoint with pre-flight policy check and audit logging."""

    def decorator(func: Callable[..., Any]):
        @functools.wraps(func)
        async def async_wrapper(*args: Any, **kwargs: Any):
            rt = runtime or get_runtime()
            sid = session_id or kwargs.pop("_praxis_session_id", None) or str(uuid.uuid4())
            approval_token = kwargs.pop("_praxis_approval_token", None)
            return await rt.execute_action(
                agent_id=agent_id,
                session_id=sid,
                action_type="AgentInvoke",
                tool_name=func.__name__,
                payload={"args": [repr(a) for a in args], "kwargs": {k: repr(v) for k, v in kwargs.items()}},
                approval_token=approval_token,
                func=lambda: func(*args, **kwargs),
            )

        return async_wrapper

    return decorator


def tool(
    tool_name: Optional[str] = None,
    agent_id: Optional[str] = None,
    runtime: Optional[GovernanceRuntime] = None,
    timeout_seconds: Optional[float] = None,
):
    """
    Wrap a tool function with PolicyMesh enforcement, delegation checks,
    HumanGate approval gating, execution timeout, and AuditLedger recording.
    """

    def decorator(func: Callable[..., Any]):
        @functools.wraps(func)
        async def wrapper(*args: Any, **kwargs: Any):
            rt = runtime or get_runtime()
            aid = kwargs.pop("_praxis_agent_id", None) or agent_id
            if not aid:
                raise ValueError(
                    f"Tool '{tool_name or func.__name__}' requires an agent_id "
                    f"(pass via @tool(agent_id=...) or _praxis_agent_id=...)."
                )
            sid = kwargs.pop("_praxis_session_id", None) or str(uuid.uuid4())
            approval_token = kwargs.pop("_praxis_approval_token", None)
            tname = tool_name or func.__name__
            return await rt.execute_action(
                agent_id=aid,
                session_id=sid,
                action_type="ToolCall",
                tool_name=tname,
                payload={"args": [repr(a) for a in args], "kwargs": {k: v for k, v in kwargs.items()}},
                approval_token=approval_token,
                timeout_seconds=timeout_seconds,
                func=lambda: func(*args, **kwargs),
            )

        return wrapper

    return decorator


def checkpoint(
    description: Optional[str] = None,
    agent_id: Optional[str] = None,
    runtime: Optional[GovernanceRuntime] = None,
):
    """
    Gate an async callable behind a HumanGate approval check.
    Execution raises ApprovalRequiredError until a valid single-use
    `_praxis_approval_token` is supplied.
    """

    def decorator(func: Callable[..., Any]):
        @functools.wraps(func)
        async def wrapper(*args: Any, **kwargs: Any):
            rt = runtime or get_runtime()
            aid = kwargs.pop("_praxis_agent_id", None) or agent_id
            if not aid:
                raise ValueError(
                    f"Checkpoint '{func.__name__}' requires an agent_id."
                )
            sid = kwargs.pop("_praxis_session_id", None) or str(uuid.uuid4())
            approval_token = kwargs.pop("_praxis_approval_token", None)
            return await rt.execute_action(
                agent_id=aid,
                session_id=sid,
                action_type="HumanCheckpoint",
                tool_name=func.__name__,
                payload={"description": description or func.__name__},
                approval_token=approval_token,
                func=lambda: func(*args, **kwargs),
            )

        return wrapper

    return decorator
