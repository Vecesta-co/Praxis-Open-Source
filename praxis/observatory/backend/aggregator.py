# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

from typing import List, Dict, Any
from .metrics import ACTIONS_TOTAL, TRUST_SCORE

class MetricsAggregator:
    """
    Aggregates real-time events into Prometheus metrics.
    """
    def process_event(self, event: Dict[str, Any]):
        agent_id = event.get("agent_id", "unknown")
        action_type = event.get("action_type", "unknown")
        
        # Update Counter
        ACTIONS_TOTAL.labels(agent_id=agent_id, action_type=action_type).inc()
        
        # Update Trust Score if present
        if "trust_score" in event:
            TRUST_SCORE.labels(agent_id=agent_id).set(event["trust_score"])
