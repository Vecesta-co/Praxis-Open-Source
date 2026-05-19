#!/bin/bash
# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

echo "🔍 Checking PRAXIS health..."

# Gateway check
if curl -s http://localhost:8080/health | grep -q "OK"; then
    echo "Gateway: HEALTHY"
else
    echo "Gateway: UNHEALTHY"
fi

# HumanGate check
if curl -s http://localhost:8081/health | grep -q "healthy"; then
    echo "HumanGate: HEALTHY"
else
    echo "HumanGate: UNHEALTHY"
fi

# Observatory check
if curl -s http://localhost:8082/metrics | grep -q "praxis"; then
    echo "Observatory: HEALTHY"
else
    echo "Observatory: UNHEALTHY"
fi
