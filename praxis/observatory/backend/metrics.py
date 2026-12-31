# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

from prometheus_client import Counter, Gauge, Histogram

# Fleet-wide counters
ACTIONS_TOTAL = Counter(
    "praxis_agent_actions_total",
    "Total number of actions taken by agents",
    ["agent_id", "action_type"]
)

POLICY_DENIALS = Counter(
    "praxis_policy_denials_total",
    "Total number of policy denials",
    ["agent_id", "matched_rule"]
)

# Agent-specific gauges
TRUST_SCORE = Gauge(
    "praxis_agent_trust_score",
    "Current trust score of the agent",
    ["agent_id"]
)

# Latency histograms
GATEWAY_LATENCY = Histogram(
    "praxis_gateway_latency_seconds",
    "Latency of the PRAXIS gateway proxying",
    ["provider"]
)
