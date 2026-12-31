<p align="center">
  <img src="assets/brand/banner.svg" alt="PRAXIS — The Open Agentic Governance Operating System" width="100%" />
</p>

# PRAXIS

**The Open Agentic Governance Operating System**  
*Every Agent. Every Action. Every Proof.*

Created by **Vansh Dhawan**, Founder, **Vecesta.co**  
Live Project Website: <https://vecesta-co.github.io/Praxis-Open-Source/>  
Repository: <https://github.com/Vecesta-co/Praxis-Open-Source> · [Issues](https://github.com/Vecesta-co/Praxis-Open-Source/issues) · [Releases](https://github.com/Vecesta-co/Praxis-Open-Source/releases)

![License: MIT](https://img.shields.io/badge/License-MIT-3B82F6.svg)
![Python 3.11+](https://img.shields.io/badge/Python-3.11+-06B6D4.svg)
![Rust 2021](https://img.shields.io/badge/Rust-2021-1E3A5F.svg)
![Status: Active Development](https://img.shields.io/badge/Status-Active_Development-10B981.svg)

---

## What is PRAXIS?

PRAXIS is an open-source, self-hostable governance layer that sits between AI agents and consequential operations such as database mutations, financial transfers, API calls, and delegated sub-agent tasks.

Instead of relying on prompt instructions alone, PRAXIS evaluates policies, checks human approvals, enforces delegation boundaries, isolates encrypted agent memory, and records tamper-evident audit trails at the **execution boundary**.

## Why PRAXIS Exists

Autonomous AI agents fail in production when they can call tools without enforceable limits, execute sensitive actions without authenticated human review, leak secrets into plain-text logs, or pass broad parent privileges to sub-agents. PRAXIS provides a practical, local-first engineering layer to make agent behavior accountable and verifiable without cloud lock-in.

## Core Capabilities (Verified Python Core)

- **GovernanceRuntime (`praxis/core/runtime.py`)**: Single fail-closed execution boundary combining policy evaluation, approval verification, delegation checks, timeouts, trust updates, and audit logging.
- **PolicyMesh (`praxis/policymesh/`)**: Declarative YAML rules with strict `deny > require_approval > allow > default-deny` precedence, namespaced agent ID enforcement, conflict detection, dry-run simulation, and explainable heuristic risk scoring.
- **AuditLedger (`praxis/core/ledger.py`)**: SQLite-backed, append-only (trigger-guarded), canonical JSON, SHA3-256 hash-chained, Ed25519-signed audit ledger with recursive secret redaction and tamper verification (`verify()`).
- **HumanGate (`praxis/humangate/`)**: FastAPI checkpoint service with `X-Reviewer-Token` authentication (fails closed with HTTP `503` if unset), reviewer identity tracking, TTL expiration, and atomic conditional SQL updates; paired with a wired React UI.
- **MeshMemory (`praxis/meshmemory/`)**: AES-256-GCM + HKDF per-agent encrypted memory with AAD binding (`agent_id:key`), cross-agent access control, and TTL expiration.
- **SDK, CLI, EvalForge, ComplianceAtlas, Observatory**: Fail-closed `@agent`/`@tool`/`@checkpoint` decorators, real CLI commands (`init`, `policy`, `verify`, `report`, `status`, `eval`), assertion-based scenario scoring, escaped HTML/JSON EU AI Act indicator reporting, and unified Prometheus metrics.

## Architecture

```mermaid
flowchart TD
    Agent["AI Agent (@agent / @tool / @checkpoint)"] --> Runtime["GovernanceRuntime (praxis/core/runtime.py)"]
    Runtime --> Policy["PolicyMesh (deny > approval > allow > default-deny)"]
    Runtime --> Approval["ApprovalStore (single-use scoped tokens)"]
    Runtime --> Ledger["AuditLedger (SQLite + SHA3-256 + Ed25519)"]
    Runtime --> Exec["Target Callable (timeout guarded)"]
    Agent --> Memory["MeshMemory (AES-256-GCM + HKDF + AAD)"]
```

See [praxis/docs/architecture.md](praxis/docs/architecture.md) for the complete set of Mermaid diagrams (decision flow, human approval lifecycle, audit verification, multi-agent delegation, and memory protection).

## Quickstart (Verified Local Setup)

```powershell
# From the repository root (Python 3.11+)
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install pytest pytest-asyncio pytest-cov pydantic pyyaml cryptography httpx fastapi uvicorn sqlalchemy aiosqlite typer rich prometheus-client jinja2 greenlet

# Run the live 10-step governance demonstration
$env:PYTHONPATH = "."
.\.venv\Scripts\python.exe -m praxis.demo.run_demo

# Run the automated test suite
.\.venv\Scripts\python.exe -m pytest praxis/tests -v

# Run local latency benchmarks
.\.venv\Scripts\python.exe -m praxis.demo.benchmark
```

## First Governed Agent

```python
import asyncio
from praxis.core.runtime import GovernanceRuntime
from praxis.sdk.decorators import configure_runtime, tool

runtime = GovernanceRuntime(
    policy_path="praxis/demo/demo_policy.yaml",
    audit_db_path="praxis_audit.db",
    trust_db_path="praxis_trust.db",
)
configure_runtime(runtime)

@tool(tool_name="read_market_brief", agent_id="vecesta/prod/researcher-01")
async def read_market_brief(topic: str) -> str:
    return f"Brief ready for: {topic}"

asyncio.run(read_market_brief("AI Governance"))
```

## Testing & Verified Performance

- **Python Test Suite:** `16 passed, 0 failed` in `7.95s` (`pytest praxis/tests`)
- **Live Demo:** `10/10` steps passed (`python -m praxis.demo.run_demo`)
- **Rust Workspace:** `cargo check --workspace` exits `0`; `cargo test -p cryptoledger` reports `2 passed, 0 failed`

Measured local latency (Windows, Python 3.11.9, SQLite default fsync):

| Operation | Measured Latency | Sample |
| :--- | :---: | :---: |
| `MeshMemory` AES-256-GCM enc+dec (with AAD) | `0.003 ms/op` | 500 ops |
| `PolicyEngine.evaluate` | `0.073 ms/call` | 500 calls |
| `AuditLedger.append` (SHA3-256 + Ed25519) | `14.66 ms/entry` | 100 entries |
| `AuditLedger.verify` (100 entries) | `27.43 ms` | 100 entries |

## Project Structure

```text
.
├── assets/brand/          # SVG logo, banner, and favicon
├── site/                  # Static documentation landing page
├── praxis/
│   ├── core/              # GovernanceRuntime and SQLite AuditLedger
│   ├── policymesh/        # Policy engine, parser, conflict detector, TrustScorer
│   ├── humangate/         # FastAPI approval service, Dockerfile, React UI
│   ├── meshmemory/        # AES-256-GCM encrypted memory + SQLite backend
│   ├── sdk/               # @agent, @tool, @checkpoint decorators & adapters
│   ├── cli/               # Typer CLI (init, policy, verify, report, status, eval)
│   ├── evalforge/         # YAML scenario runner & assertion scorer
│   ├── compliance_atlas/  # EU AI Act HTML/JSON indicator reporter
│   ├── observatory/       # Prometheus metrics API, Dockerfile, React UI
│   ├── cryptoledger/      # Rust post-quantum ledger crate
│   ├── gateway/           # Rust Axum intercept gateway crate & Dockerfile
│   ├── demo/              # Reproducible live demo & benchmark scripts
│   ├── tests/             # Automated pytest regression suite
│   └── docs/              # Architecture, audit reports, hackathon materials
├── .github/               # Issue/PR templates and CODEOWNERS
├── AUTHORS.md
├── CITATION.cff
├── CODE_OF_CONDUCT.md
└── SUPPORT.md
```

## Documentation

- [Documentation Index](praxis/docs/README.md)
- [Architecture & Diagrams](praxis/docs/architecture.md)
- [Hackathon Materials & PowerPoint](praxis/docs/hackathon/README.md)
- [Final Engineering Report](praxis/docs/audit/FINAL_ENGINEERING_REPORT.md)
- [Final Release Report](praxis/docs/audit/FINAL_RELEASE_REPORT.md)

## Current Limitations

- **Tamper-evident, not physically immutable:** `AuditLedger` detects modifications to entries, but an attacker with both the SQLite file and the Ed25519 signing private key could rewrite the chain from genesis unless head hashes are pinned externally.
- **Rust proxies & Postgres reads:** `gateway` upstream LLM proxy routes and `cryptoledger` Postgres read methods remain stubs.
- **Docker daemon:** Dockerfiles for `gateway`, `humangate/backend`, and `observatory/backend` are present, but container startup was not executed locally while Docker Desktop was stopped.
- **Cedar DSL:** `CedarBridge` is a fail-closed stub until a real Cedar evaluator is integrated.
- **Compliance scope:** Automated indicators cover EU AI Act Articles 9, 12, and 14 only and are **not** legal certification.

## Contributing, Security & License

- **Contributing:** See [praxis/CONTRIBUTING.md](praxis/CONTRIBUTING.md)
- **Security Reporting:** See [praxis/SECURITY.md](praxis/SECURITY.md)
- **Code of Conduct:** See [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- **Support:** See [SUPPORT.md](SUPPORT.md)
- **License:** MIT — see [praxis/LICENSE](praxis/LICENSE)

## Attribution

Created and maintained by **Vansh Dhawan**, Founder of **Vecesta.co**.
