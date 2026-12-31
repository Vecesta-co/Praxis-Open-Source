# PRAXIS — Independent Adversarial Evaluation (Baseline)

**Disclaimer:** This rubric is an **independent internal engineering assessment**, not the official Beyond Tomorrow Summit Chapter 2 scoring system. Every score is out of 10 and grounded strictly in baseline codebase evidence inspected on 2026-12-31.

---

## Judge 1: Software Architect

| Criterion | Score | Evidence |
| :--- | :---: | :--- |
| Separation of concerns | **6/10** | Clear module boundaries (`policymesh`, `meshmemory`, `humangate`, `cryptoledger`, `gateway`, `evalforge`, `compliance_atlas`, `observatory`, `sdk`, `cli`). |
| Component coupling & integration | **2/10** | Modules are isolated islands; Gateway stubs calls to PolicyMesh/CryptoLedger; CLI stubs calls to all modules. |
| Modularity & extensibility | **6/10** | Good abstract backend/adapter layout, though `sqlite_backend.py` and `templates/` are missing. |
| Error handling | **2/10** | Unchecked `yaml.safe_load` (`None`), `.unwrap()` panics in Rust, missing `Optional` import, missing `error.rs`, bare `except Exception` in `parser.py`. |
| API consistency | **3/10** | Duplicate HumanGate routes (`/checkpoints/{id}/approve` vs `/approvals/{id}/approve`) with mismatched request signatures. |
| **Overall Architect Score** | **3.8/10** | Strong blueprint, incomplete and disconnected implementation. |

## Judge 2: Security Engineer

| Criterion | Score | Evidence |
| :--- | :---: | :--- |
| Authentication & authorization | **1/10** | Zero auth on HumanGate approve/deny, Gateway, or Observatory; caller-spoofable `X-Agent-ID`. |
| Policy enforcement & least privilege | **3/10** | Default-deny fallback exists, **but** first-match-wins lets broad `allow` override specific `deny`; unknown agents default to trust `1.0`; `CedarBridge` always returns `allowed=True`. |
| Human-in-the-loop bypass resistance | **1/10** | `@checkpoint` is a pass-through; no reviewer identity; no expiration enforcement; race condition on concurrent approve/deny; no audit log. |
| Cryptographic correctness & audit integrity | **3/10** | Real AES-256-GCM + HKDF in `meshmemory/encryption.py` and Dilithium3 in `cryptoledger/signer.rs`, **but** `from_seed()` ignores its seed, `timestamp.rs` is simulated, `verify.py` is hardcoded, and no working Python audit ledger exists. |
| Input validation & web security | **2/10** | Wildcard CORS with `allow_credentials=True` in HumanGate; Jinja2 without `autoescape=True`; Rust header `.unwrap()` DoS; no SSRF/timeout protection on webhooks. |
| **Overall Security Score** | **2.0/10** | Critical bypasses undermine the core governance promise. |

## Judge 3: AI Systems Engineer

| Criterion | Score | Evidence |
| :--- | :---: | :--- |
| Agent lifecycle & tool enforcement | **2/10** | `@tool` and `@checkpoint` are no-ops; `@agent` requires an uncompilable Gateway. |
| Memory isolation & persistence | **2/10** | Real AES-256-GCM crypto, but `sqlite_backend.py` is missing so `MeshMemory` cannot instantiate. |
| Multi-agent governance | **2/10** | Namespaced `agent_id` format check exists, but no delegation boundaries, no cross-agent permission scoping, and no message authenticity. |
| Evaluation quality | **1/10** | `EvalForge.runner` fails to import (`Optional` missing); `scorer.py` passes every assertion blindly. |
| **Overall AI Systems Score** | **1.8/10** | Needs executable end-to-end governance runtime and real adversarial evals. |

## Judge 4: Enterprise Customer

| Criterion | Score | Evidence |
| :--- | :---: | :--- |
| Problem clarity | **9/10** | Exceptional articulation of the agent governance gap, regulatory context, and sovereign architecture. |
| Deployability | **1/10** | Missing Dockerfiles; Rust/React fail to compile; `praxis serve` fails immediately. |
| Policy authoring & explainability | **4/10** | Clean YAML schema, but no simulation, no conflict detection, no versioning, no structured explanations. |
| Auditability & incident forensics | **2/10** | Cannot read back ledger entries or verify integrity via CLI. |
| **Overall Enterprise Score** | **4.0/10** | Compelling product vision; not yet deployable or verifiable. |

## Judge 5: Hackathon Evaluator

| Criterion | Score | Evidence |
| :--- | :---: | :--- |
| Problem significance | **9/10** | Agentic governance, human oversight, and verifiable audits are urgent, high-impact problems. |
| Innovation & architecture | **8/10** | Unified open-source AGOS concept with PQ-ready signing, scoped encrypted memory, policy mesh, and HITL. |
| Technical depth (baseline) | **3/10** | Key modules are stubs/mocks or fail to build/import. |
| Functional completeness | **2/10** | No end-to-end working flow out of the box. |
| Demonstration readiness | **1/10** | Cannot run a truthful live demo without repairing core modules and removing fake CLI outputs. |
| **Overall Hackathon Score** | **4.6/10** | High ceiling if repaired into a deeply working, honest, live-demoable system. |

---

## Strongest & Weakest Aspects

- **Strongest:** Vision, problem framing, clean modular layout, real AES-256-GCM + HKDF memory encryption primitives, real SHA3-256 hash-chain + Dilithium3 design.
- **Weakest:** Hardcoded fake CLI/UI outputs, missing `sqlite_backend.py`, uncompilable Rust/React files, no HumanGate auth/timeout/audit, first-match-wins policy bypass, no working end-to-end local runtime.
