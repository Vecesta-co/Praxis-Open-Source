# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

.PHONY: help init start stop test lint clean build

help:
	@echo "PRAXIS Development Commands"
	@echo "  init      Initialize project (env, keys, deps)"
	@echo "  start     Start the full stack with docker-compose"
	@echo "  stop      Stop the full stack"
	@echo "  test      Run all tests (Python + Rust)"
	@echo "  lint      Run all lints (Python + Rust)"
	@echo "  build     Build all services"
	@echo "  clean     Clean build artifacts and logs"

init:
	cp .env.example .env || true
	pip install -e ".[dev,adapters]"
	cargo fetch
	python -m cli.main init --generate-keys

start:
	docker-compose up -d

stop:
	docker-compose down

test:
	pytest
	cargo test

lint:
	ruff check .
	cargo clippy -- -D warnings
	cargo fmt --check

build:
	docker-compose build

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name "target" -exec rm -rf {} +
	rm -rf .pytest_cache .mypy_cache
