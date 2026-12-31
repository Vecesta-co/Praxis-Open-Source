# Innovation and Impact

- **Governance as architecture, not prompts:** Controls sit at the Python execution boundary (`GovernanceRuntime`, `@tool`, `@checkpoint`, `HumanGate`), making bypass impossible through prompt injection alone.
- **Sovereign & offline-first:** Runs completely locally on SQLite with zero cloud accounts, zero per-session governance fees, and zero telemetry.
- **Cryptographically verifiable accountability:** Combines canonical JSON, SHA3-256 hash chaining, Ed25519 signing, DB append-only triggers, and automatic secret redaction.
- **Truthful developer tooling:** Dry-run policy simulation, conflict detection, real CLI verification exit codes, and real adversarial evaluation assertions replace opaque "trust me" dashboards.
