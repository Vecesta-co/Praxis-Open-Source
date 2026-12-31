# PRAXIS — Final Deep Security & Engineering Audit

**Date:** 2027-01-01  
**Baseline Commit:** `ce75c0c` (`origin/main`)  
**Audit Branch:** `audit/final-security-hardening`  
**Repository:** `https://github.com/Vecesta-co/Praxis-Open-Source`

---

## 1. Investigation of Reported `redact_sensitive()` Issue

- **Reported concern:** `extra_fields` may not be incorporated into `redact_sensitive()` in `praxis/core/ledger.py`.
- **Actual finding:** **False positive on the primary claim** — `extra_fields` was already added to `blocklist` (`blocklist.update(f.lower() for f in extra_fields)`) and enforced recursively across nested dicts and lists without mutating input objects.
- **Real edge-case defects discovered during inspection (FIXED):**
  1. Passing a bare `str`/`bytes` as `extra_fields` silently iterated individual characters into `blocklist` instead of raising `TypeError`.
  2. `_walk()` recursed into `list` only, missing dicts inside `tuple` values.
  3. Leading/trailing whitespace or empty strings in `extra_fields` were not normalized.

---

## 2. Confirmed Findings & Remediation Register

| ID | Severity | File | Evidence & Root Cause | Remediation | Verification |
| :--- | :---: | :--- | :--- | :--- | :--- |
| **AUDIT-001** | **P1** | `praxis/core/ledger.py` | Bare-string `extra_fields` corrupted blocklist; `tuple` values bypassed `_walk()`; `verify()` silently skipped signature verification when `signature` existed without `public_key`. | Reject `str`/`bytes` with `TypeError`; strip/skip empty field names; recurse into `(list, tuple)`; fail verification if `signature` lacks `public_key`. | `test_redact_sensitive_comprehensive_cases`, `test_ledger_verify_rejects_signature_without_public_key` |
| **AUDIT-002** | **P1** | `praxis/core/runtime.py` | Denied action audit entries did not forward `redact_fields=decision.redacted_fields` to `AuditLedger.append()`. | Pass `redact_fields=decision.redacted_fields` on deny-path audit logging. | `test_scenarios_a_through_h` |
| **AUDIT-003** | **P1** | `praxis/humangate/backend/routes/approvals.py` | Orphaned duplicate module contained unauthenticated approve/deny routes without expiration checks or atomic SQL CAS (risk if ever imported directly). | Replaced with unified re-export of `checkpoints.router` enforcing `X-Reviewer-Token` auth, expiration, and atomic updates. | `test_humangate_approvals_router_reuses_authenticated_router` |
| **AUDIT-004** | **P1** | `praxis/observatory/backend/main.py` | `POST /api/v1/fleet/events` called `float(event.get("trust_score", 0.5))` without handling invalid types or `NaN`/`Inf` (HTTP 500 or corrupted metrics). | Validate with `try/except (TypeError, ValueError)` + `math.isfinite()`, returning HTTP `400`. | `test_observatory_rejects_invalid_trust_score` |
| **AUDIT-005** | **P2** | `praxis/humangate/backend/routes/checkpoints.py` | `dispatch_notifications()` silently swallowed notification failures (`except Exception: pass`). | Log failures via `logging.getLogger(__name__).warning(...)` without breaking checkpoint state. | Code review + `test_humangate_auth_and_lifecycle` |

---

## 3. Tools & Verification Results

- **Pytest (`pytest praxis/tests -v`):** **`20 passed, 0 failed`** in `3.93s` (up from 16 tests before audit).
- **Live Demo (`python -m praxis.demo.run_demo`):** **`10/10` steps passed**.
- **Rust (`cargo check --workspace`):** Exit `0` (2 non-blocking unused-dependency warnings in `gateway/Cargo.toml`).
- **Rust Tests (`cargo test -p cryptoledger`):** **`2 passed, 0 failed`**.
- **Ruff (`ruff check praxis --select E,F,B,S`):** Identified 25 lint/hygiene items; security-relevant findings (`approvals.py`, silent `except/pass`) were fixed.

---

## 4. Remaining Limitations (Honest Disclosure)

- `AuditLedger` is **tamper-evident**, not physically immutable against an attacker with both the SQLite file and Ed25519 private signing key unless head hashes are pinned externally.
- `gateway` upstream LLM proxy routes and `cryptoledger` Postgres read queries remain stubs.
- `CedarBridge`, `evalforge/ipfs_publisher.py`, `humangate/backend/notify/email.py`, and `cryptoledger/src/timestamp.rs` remain documented stubs/placeholders.
- This audit does not prove the absence of all possible vulnerabilities and makes no formal certification claims.
