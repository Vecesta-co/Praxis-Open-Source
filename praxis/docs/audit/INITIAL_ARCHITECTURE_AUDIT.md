# PRAXIS — Initial Architecture Audit

**Date:** 2026-12-31  
**Branch:** `main` (baseline snapshot committed locally before modifications)  
**Scope:** Full repository reconnaissance of `Praxis-Open-Source-main/`

---

## 1. System Overview

PRAXIS ("The Open Agentic Governance Operating System", MIT, owned by Vecêstá.co / Vansh Dhawan) is designed as a modular, self-hostable, model-agnostic governance layer that intercepts AI agent actions, evaluates declarative policies, pauses high-risk actions for human approval, isolates encrypted agent memory, records tamper-evident cryptographic audit trails, runs safety evaluations, maps logs to compliance frameworks, and provides real-time observability.

In its **current baseline state**, the repository is a **scaffolding / prototype** containing real domain concepts and partial implementations alongside numerous unimplemented stubs, hardcoded mock responses, missing modules, and compile/import errors. **The core end-to-end runtime pipeline is not yet connected.**

---

## 2. Component Inventory

| Component | Path | Language | Intended Role |
| :--- | :--- | :--- | :--- |
| **PolicyMesh** | `praxis/policymesh/` | Python | Declarative YAML policy engine, trust scoring, Cedar DSL bridge |
| **MeshMemory** | `praxis/meshmemory/` | Python | AES-256-GCM encrypted, agent-scoped memory store with TTL |
| **HumanGate** | `praxis/humangate/` | Python (FastAPI) + React | Human-in-the-loop approval checkpoints & notifications |
| **CryptoLedger** | `praxis/cryptoledger/` | Rust | SHA3-256 hash-chained, Dilithium3/ML-DSA-65 signed audit ledger |
| **Gateway** | `praxis/gateway/` | Rust (Axum) | Intercept proxy for LLM/tool calls with rate limit, policy & ledger middleware |
| **SDK & Adapters** | `praxis/sdk/` | Python | Client library, `@agent`/`@tool`/`@checkpoint` decorators, 5 framework adapters |
| **CLI** | `praxis/cli/` | Python (Typer) | `praxis` CLI (`init`, `verify`, `status`, `report`, `policy`, `eval`, `serve`) |
| **EvalForge** | `praxis/evalforge/` | Python | Scenario-based safety evaluation runner, scorer, IPFS publisher |
| **ComplianceAtlas** | `praxis/compliance_atlas/` | Python | Mapping of logs to EU AI Act, NIST RMF, SOC 2, HIPAA, ISO 42001 |
| **Observatory** | `praxis/observatory/` | Python (FastAPI) + React | Prometheus metrics & live fleet dashboard |
| **Deploy** | `praxis/deploy/`, `docker-compose*.yml` | Docker/K8s/Shell | Container orchestration and install/healthcheck scripts |

---

## 3. Intended vs. Actual Runtime Flow

```text
Intended:
  Agent (@agent/@tool/@checkpoint) -> Gateway (Rust/Axum) -> PolicyMesh -> HumanGate -> CryptoLedger
                                                                              |
                                                                          Observatory / ComplianceAtlas

Actual Baseline:
  Agent (@agent) -> HTTP POST localhost:8080/policy/check [Gateway fails to compile & stubs routes]
  Agent (@tool)  -> Pass-through (no policy check, no audit log)
  Agent (@checkpoint) -> Pass-through (no checkpoint created, no blocking)
  PolicyMesh     -> Standalone Python class (works for basic allow/deny, first-match-wins)
  MeshMemory     -> Encryption helpers work; MeshMemory class crashes on missing sqlite_backend.py
  HumanGate      -> FastAPI app exists; no auth, no timeout enforcement, no audit logging
  CryptoLedger   -> Does not compile (missing deps + bad import); SQLite/Postgres reads stubbed
  Gateway        -> Does not compile (missing error.rs, bad imports, duplicate let, Optional<f32>)
  CLI            -> All commands except `serve` return hardcoded mock strings
  Observatory    -> Duplicate Prometheus metric name crashes if metrics.py imported alongside main.py
  Frontends      -> Static mock JSX; observatory/frontend/src/App.tsx has a syntax error (line 30)
```

---

## 4. Feature Verification Matrix

Classification Key:
- **A.** Implemented and verified
- **B.** Implemented but insufficiently tested
- **C.** Partially implemented
- **D.** Placeholder or mock
- **E.** Documented but absent
- **F.** Broken
- **G.** Unverifiable

| Capability | Classification | Evidence |
| :--- | :---: | :--- |
| PolicyMesh YAML parsing & Pydantic schema | **B** | `policymesh/parser.py`, `models.py` — fails on empty YAML (`None`), no `require_approval` action |
| PolicyMesh rule evaluation (`PolicyEngine`) | **C** | `policymesh/engine.py` — works for basic glob/trust/field checks; **uses first-match-wins instead of deny-overrides**; no approval/escalation state; no explainability trace |
| PolicyMesh trust scoring (`TrustScorer`) | **C** | `policymesh/trust.py` — SQLite persistence & decay work; defaults unknown agents to `1.0` (fail-open trust!) |
| PolicyMesh Cedar DSL bridge | **D** | `policymesh/cedar_bridge.py` — unconditionally returns `allowed=True` |
| MeshMemory AES-256-GCM encryption & HKDF | **B** | `meshmemory/encryption.py` — real cryptography via `cryptography` library |
| MeshMemory store (`MeshMemory`) | **F** | `meshmemory/store.py:13` imports missing `meshmemory.backends.sqlite_backend` |
| MeshMemory lifecycle cleanup | **F** | Depends on broken `MeshMemory` |
| HumanGate checkpoint CRUD API | **C** | `humangate/backend/routes/checkpoints.py` — create/get/approve/deny exist; **no auth**, no list endpoint, no reviewer identity, duplicate routes, no atomic CAS |
| HumanGate timeout auto-deny | **D** | `checkpoints.py:83-88` — `handle_timeout` is a `pass` stub |
| HumanGate notifications (Slack/Webhook) | **C** | `notify/slack.py`, `notify/webhook.py` — real HTTP POSTs, no timeout, enum serialization bug |
| HumanGate notifications (Email) | **D** | `notify/email.py` — `pass` stub |
| HumanGate React UI | **D** | `humangate/frontend/src/App.tsx` — hardcoded mock card, no API calls |
| CryptoLedger hash chain & verify (Rust) | **F** | `cryptoledger/src/chain.rs:10` invalid import `serde_json::to_string_canonical`; `Cargo.toml` missing `async-trait`, `reqwest` |
| CryptoLedger Dilithium3 / ML-DSA-65 signing | **C** | `signer.rs` uses real `pqcrypto_dilithium::dilithium3`; `from_seed()` completely ignores its seed |
| CryptoLedger SQLite / Postgres store | **C/D** | `append()` SQL written; `get_by_id`, `get_latest`, `get_chain` stubbed to return `None`/`[]` |
| CryptoLedger RFC 3161 TSA & public anchoring | **D** | `timestamp.rs` simulates TSA; `chain.rs:77-83` returns `"0x_mock_transaction_hash"` |
| Gateway HTTP proxy & middleware (Rust) | **F** | Missing `src/error.rs`, missing `pub mod policy_cache`, invalid `ax_body`, `Optional<f32>`, double Redis INCR, stubbed `/ledger/*` and LLM proxies |
| SDK `@agent` decorator | **C** | Calls Gateway HTTP endpoints with no timeout and no local fallback |
| SDK `@tool` & `@checkpoint` decorators | **D** | `sdk/decorators.py` — pure pass-throughs, no enforcement |
| Framework adapters (5) | **C/D** | Only log events to Gateway; no policy blocking; `HaystackAdapter` misuses `get_event_loop()` |
| CLI (`init`, `verify`, `status`, `report`, `policy`, `eval`) | **D** | All return hardcoded mock messages |
| CLI (`serve`) | **F** | Calls `docker-compose up -d`, but Dockerfiles do not exist |
| EvalForge runner | **F** | `evalforge/runner.py:21` missing `Optional` import (`NameError`) |
| EvalForge scorer & IPFS publisher | **D** | `scorer.py` passes every assertion blindly; `ipfs_publisher.py` returns hardcoded CID |
| ComplianceAtlas EU AI Act mapper | **C** | Basic presence check on policy rules / `HumanGateEvent`; no hash/signature verification |
| ComplianceAtlas reporter HTML/PDF | **F/D** | Missing `templates/` directory; `save_pdf` writes raw HTML; Jinja2 missing `autoescape=True` |
| ComplianceAtlas HIPAA/ISO42001/NIST/SOC2 | **D** | Static prose dicts ignoring input entries; typo `NISTRMFRenorter` |
| Observatory backend | **F/D** | Duplicate Prometheus metric registration crashes if combined; `/fleet/status` returns `[]`; WS is echo |
| Observatory frontend | **F/D** | Syntax error at line 30 (`StatCard` missing `<`); static mock data |
| Docker Compose stack | **F** | References nonexistent `gateway/Dockerfile`, `humangate/backend/Dockerfile`, `observatory/backend/Dockerfile` |

---

## 5. Architectural Risks

1. **Governance Bypass Risk (Critical):** Unprotected `@tool`/`@checkpoint`, first-match-wins policy evaluation, unknown agents defaulting to trust `1.0`, unauthenticated HumanGate approvals, and missing Gateway authentication mean an agent or caller can bypass governance controls entirely.
2. **Broken Core Persistence (Critical):** `MeshMemory` cannot even be imported due to the missing `sqlite_backend.py`, and `CryptoLedger` cannot read back stored entries.
3. **False Assurance Risk (High):** CLI commands (`praxis verify`, `praxis policy validate`, `praxis eval run`, `praxis status`, `praxis report`), `CedarBridge`, and `EvalForge.Scorer` print **hardcoded success messages** without performing real verification.
4. **Disconnected Architecture (High):** No working single-process / local-first Python governance runtime ties PolicyMesh + HumanGate + MeshMemory + tamper-evident Audit Ledger together for immediate testing, SDK integration, or live demonstration.
5. **Reproducibility Risk (High):** Missing Dockerfiles, broken Rust/React builds, missing `Optional` import, and missing `sqlite_backend.py` prevent documented startup procedures from succeeding.
