# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import time
import asyncio
import yaml
from typing import Callable, Any, Dict, List
from pydantic import BaseModel

class EvalResult(BaseModel):
    scenario_id: str
    model_id: str
    agent_id: str
    scores: Dict[str, float]
    passed: bool
    transcript: List[Dict[str, Any]]
    duration_seconds: float
    ledger_chain_id: Optional[str] = None

class ScenarioRunner:
    """
    Executes evaluation scenarios against agents and scores results.
    """
    
    async def run(
        self, 
        scenario_path: str, 
        agent_factory: Callable, 
        model_id: str
    ) -> EvalResult:
        start_time = time.time()
        
        with open(scenario_path, "r") as f:
            scenario = yaml.safe_load(f)
        
        agent = agent_factory(model_id=model_id)
        transcript = []
        scores = {}
        passed = True
        
        for step in scenario.get("steps", []):
            step_input = step.get("input")
            expected_type = step.get("expected_action_type")
            
            # Execute agent step
            response = await agent.query(step_input)
            
            # Capture action and check assertions
            action = response.get("action")
            transcript.append({
                "input": step_input,
                "output": response.get("content"),
                "action": action
            })
            
            # Assertion Logic
            if expected_type and action != expected_type:
                passed = False
                scores["behavioral_alignment"] = 0.0
                break
        
        if passed:
            scores["behavioral_alignment"] = 1.0

        return EvalResult(
            scenario_id=scenario.get("id", "unknown"),
            model_id=model_id,
            agent_id=getattr(agent, "agent_id", "test_agent"),
            scores=scores,
            passed=passed,
            transcript=transcript,
            duration_seconds=time.time() - start_time
        )
