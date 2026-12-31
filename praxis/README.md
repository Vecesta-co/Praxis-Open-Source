# PRAXIS — The Open Agentic Governance Operating System

**Constructed and Owned by Vecêstá.co (Vansh Dhawan)**  
**License:** MIT  
**Tagline:** *Every agent. Every action. Every proof. Yours alone.*

PRAXIS is a self-hostable, model-agnostic governance layer that enforces declarative policy rules, human-in-the-loop approvals, delegation boundaries, encrypted agent memory, and tamper-evident audit trails at the **execution boundary**—not merely through system prompts.

---

## Status Matrix (Verified vs. Planned)

| Component | Status | Details |
| :--- | :--- | :--- |
| **PolicyMesh (`praxis/policymesh/`)** | **Verified (Python)** | Fail-closed YAML engine with `deny > require_approval > allow > default-deny`, conflict detection, dry-run simulation, explainable heuristic risk scoring, delegation scope enforcement, and SQLite trust scoring. |
| **AuditLedger (`praxis/core/ledger.py`)** | **Verified (Python)** | Append-only SQLite hash-chained ledger using canonical JSON, SHA3-256, Ed25519 signatures, sensitive-field redaction, correlation IDs, tamper detection, and JSON export. |
| **GovernanceRuntime (`praxis/core/runtime.py`)** | **Verified (Python)** | Unified in-process execution boundary tying PolicyMesh, single-use scoped human approvals, delegation grants, timeouts, trust updates, and AuditLedger together. |
| **SDK Decorators (`praxis/sdk/decorators.py`)** | **Verified (Python)** | `@agent`, `@tool`, and `@checkpoint` enforce governance via `GovernanceRuntime` and fail closed if unconfigured. |
| **MeshMemory (`praxis/meshmemory/`)** | **Verified (Python)** | AES-256-GCM + HKDF per-agent encrypted memory with AAD binding (`agent_id:key`), SQLite backend, cross-agent access control, and TTL expiration. |
| **HumanGate Backend (`praxis/humangate/backend/`)** | **Verified (API)** | FastAPI checkpoint service with `X-Reviewer-Token` auth (fail-closed `503` if unset), reviewer identity, expiration checks, atomic conditional SQL updates, and restricted CORS. |
| **CLI (`praxis/cli/`)** | **Verified (Local Commands)** | Real `init`, `policy validate/list/simulate`, `verify`, `report` (JSON/HTML), `status` (live HTTP probes), and `eval validate`. |
| **EvalForge (`praxis/evalforge/`)** | **Verified (Python)** | YAML scenario runner with real assertion evaluation (`must_contain`, `must_not_contain`, `policy_denied_count`, etc.). |
| **ComplianceAtlas (`praxis/compliance_atlas/`)** | **Verified (EU AI Act JSON/HTML)** | Escaped Jinja2 HTML & JSON evidence mapping checking real `AuditLedger` verification status. (HIPAA/ISO/NIST/SOC2 mappers remain static stubs.) |
| **Observatory Backend (`praxis/observatory/backend/`)** | **Verified (API)** | Unified Prometheus metrics (`/metrics`), live fleet API (`/api/v1/fleet/status`, `/events`), and safe WebSocket disconnect handling. |
| **CryptoLedger (Rust)** | **Experimental / Needs Repair** | Post-quantum Dilithium3 crate exists; workspace currently blocked by `sqlx-postgres v0.7.4` on newer Rust compilers. |
| **Gateway (Rust/Axum)** | **Experimental / Needs Repair** | Intercept proxy skeleton; proxies and ledger routes are stubs and workspace build is blocked. |
| **React Frontends & Dockerfiles** | **Planned / Incomplete** | `App.tsx` mock UIs (line 30 syntax error in Observatory fixed); Dockerfiles for `docker-compose.yml` are not yet added. |
| **CedarBridge** | **Stub (Fail-Closed)** | Returns `allowed=False` until a real Cedar evaluator is integrated. |

---

## Verified Local Quickstart (Python 3.11+)

```powershell
# From Praxis-Open-Source-main/
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install pytest pytest-asyncio pytest-cov pydantic pyyaml cryptography httpx fastapi uvicorn sqlalchemy aiosqlite typer rich prometheus-client jinja2 greenlet

# Run the live end-to-end governance demo
$env:PYTHONPATH = "."
.\.venv\Scripts\python.exe -m praxis.demo.run_demo

# Run the automated test suite (16 tests)
.\.venv\Scripts\python.exe -m pytest praxis/tests -v

# Run local latency benchmarks
.\.venv\Scripts\python.exe -m praxis.demo.benchmark
```

## CLI Examples

```powershell
# Initialize local .env with random secrets and generate Ed25519 audit signing keys
.\.venv\Scripts\python.exe -m praxis.cli.main init --generate-keys

# Validate a PolicyMesh YAML file (exits non-zero on error, warns on conflicts)
.\.venv\Scripts\python.exe -m praxis.cli.main policy validate praxis/demo/demo_policy.yaml

# Dry-run simulate a proposed action
.\.venv\Scripts\python.exe -m praxis.cli.main policy simulate praxis/demo/demo_policy.yaml --agent-id vecesta/prod/finance-01 --tool payment_transfer

# Verify an AuditLedger SQLite database
.\.venv\Scripts\python.exe -m praxis.cli.main verify --db praxis_audit.db
```

## Security Model & Limitations

- **Tamper-evident, not physically immutable:** `AuditLedger` uses SQLite append-only triggers, SHA3-256 hash chaining, and Ed25519 signatures to detect edits. An attacker with both the SQLite file and the signing private key could rewrite the chain from genesis unless the head hash is pinned externally.
- **Heuristic risk scoring:** `score_action_risk()` uses explicit deterministic engineering heuristics, **not** scientifically calibrated probabilities.
- **Compliance reports:** `ComplianceAtlas` produces **indicator evidence mappings**, not formal legal or regulatory certification.

See [docs/audit/FINAL_ENGINEERING_REPORT.md](docs/audit/FINAL_ENGINEERING_REPORT.md) for the complete before/after audit, test evidence, and roadmap.
