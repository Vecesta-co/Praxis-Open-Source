#!/bin/bash
# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

set -e

echo "🚀 Installing PRAXIS — The Open Agentic Governance Operating System"

# 1. Check dependencies
command -v docker >/dev/null 2>&1 || { echo >&2 "Docker is required but not installed. Aborting."; exit 1; }
command -v docker-compose >/dev/null 2>&1 || { echo >&2 "Docker Compose is required but not installed. Aborting."; exit 1; }

# 2. Setup environment
if [ ! -f .env ]; then
    echo "Creating .env from example..."
    cp .env.example .env
fi

# 3. Pull and build
echo "Building PRAXIS stack..."
docker-compose build

# 4. Initialize
echo "Initializing services..."
docker-compose up -d praxis-postgres praxis-redis
sleep 5
docker-compose up -d

echo "✅ PRAXIS is now running."
echo "Gateway: http://localhost:8080"
echo "HumanGate: http://localhost:8081"
echo "Observatory: http://localhost:8082"
