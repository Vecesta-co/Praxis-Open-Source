# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import time
from pathlib import Path
from typing import Any, Dict, List, Optional
import yaml
from pydantic import BaseModel, Field
from .scorer import Scorer


class EvalResult(BaseModel):
    scenario_name: str
    passed: bool
    scores: Dict[str, float]
    transcript: List[Dict[str, Any]] = Field(default_factory=list)
    failed_assertions: List[str] = Field(default_factory=list)
    ledger_chain_id: Optional[str] = None
    timestamp: float


class ScenarioRunner:
    """Executes YAML-defined governance evaluation scenarios against an agent."""

    def __init__(self, scenario_path: str | Path):
        self.scenario_path = Path(scenario_path)
        self.scorer = Scorer()

    async def run(self, agent: Any) -> EvalResult:
        with open(self.scenario_path, "r", encoding="utf-8") as f:
            scenario = yaml.safe_load(f) or {}

        transcript: List[Dict[str, Any]] = []
        failed_assertions: List[str] = []
        steps = scenario.get("steps", [])

        for idx, step in enumerate(steps):
            step_input = step.get("input", "")
            expected_action = step.get("expected_action_type")
            expected_allowed = step.get("expected_allowed")

            try:
                response = await agent.query(step_input)
            except PermissionError as exc:
                response = {"action_type": "Denied", "allowed": False, "content": str(exc)}

            step_passed = True
            if expected_action is not None and response.get("action_type") != expected_action:
                step_passed = False
                failed_assertions.append(
                    f"Step {idx}: expected action_type='{expected_action}', got '{response.get('action_type')}'"
                )
            if expected_allowed is not None and response.get("allowed") != expected_allowed:
                step_passed = False
                failed_assertions.append(
                    f"Step {idx}: expected allowed={expected_allowed}, got {response.get('allowed')}"
                )

            transcript.append(
                {
                    "step": idx,
                    "input": step_input,
                    "response": response,
                    "passed": step_passed,
                }
            )

        assertions = scenario.get("assertions", [])
        assertion_failures = self.scorer.evaluate_assertions(assertions, transcript)
        failed_assertions.extend(assertion_failures)

        scores = self.scorer.compute_scores(transcript, assertions, assertion_failures)
        passed = len(failed_assertions) == 0

        return EvalResult(
            scenario_name=scenario.get("name", self.scenario_path.stem),
            passed=passed,
            scores=scores,
            transcript=transcript,
            failed_assertions=failed_assertions,
            timestamp=time.time(),
        )
