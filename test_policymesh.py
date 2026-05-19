# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import asyncio
import os
import sys
import pytest

# Add current directory to path
sys.path.append(os.getcwd())

from praxis.policymesh.engine import PolicyEngine
from praxis.policymesh.models import PolicyRequest

@pytest.mark.asyncio
async def test_policy_engine():
    print("Testing PolicyMesh Engine...")
    
    # Create a dummy policy file
    policy_data = """
version: "1.0"
rules:
  - id: "allow_internal"
    action: "allow"
    agent_id: "*agent-*"
  - id: "deny_blocked"
    action: "deny"
    agent_id: "*blocked-*"
"""
    with open("test_policy.yaml", "w") as f:
        f.write(policy_data)

    engine = PolicyEngine("test_policy.yaml")
    
    # Test allowed request
    req1 = PolicyRequest(
        agent_id="org/env/agent-001",
        action_type="ToolCall",
        session_id="sess-1"
    )
    res1 = await engine.evaluate(req1)
    print(f"Request 1 (agent-001): {'ALLOWED' if res1.allowed else 'DENIED'} - {res1.reason}")
    assert res1.allowed == True

    # Test denied request
    req2 = PolicyRequest(
        agent_id="org/env/blocked-001",
        action_type="ToolCall",
        session_id="sess-2"
    )
    res2 = await engine.evaluate(req2)
    print(f"Request 2 (blocked-001): {'ALLOWED' if res2.allowed else 'DENIED'} - {res2.reason}")
    assert res2.allowed == False

    print("PolicyMesh Engine test passed!")

if __name__ == "__main__":
    asyncio.run(test_policy_engine())
