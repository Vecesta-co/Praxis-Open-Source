# PRAXIS — Baseline Report

**Date:** 2026-12-31  
**Branch:** `main` (preserved baseline commit) → work continued on `feat/operation-praxis`  
**OS:** Windows (PowerShell 5.1)  
**Runtimes Installed:**
- Python `3.11.9` (`C:\Users\pc\AppData\Local\Programs\Python\Python311\python.exe`) + Python `3.15.2` (default `py` launcher)
- Rust (`cargo` / `rustc` via `~/.cargo/bin`)
- Node.js `v26.12.1` / `npm`
- Docker CLI
- Git `2.56.0.3`

---

## 1. Repository Preservation

- No `.git` directory existed in the workspace (`fatal: not a git repository`).
- Verified zero `.env`, `.key`, `.pem`, or credential files exist inside `Praxis-Open-Source-main/`.
- Initialized a local Git repository inside `Praxis-Open-Source-main/`, committed the untouched original state on `main`, and created branch `feat/operation-praxis` for all improvements.

---

## 2. Baseline Test Execution (Global Python 3.11)

**Command:**
```powershell
Set-Location "c:\Users\pc\OneDrive\Desktop\Praxis\Praxis-Open-Source-main"
python -m pytest -v
```

**Result:** Exit code `2` — **0 tests collected, 2 import errors**

| File | Error |
| :--- | :--- |
| `test_meshmemory.py` | `ModuleNotFoundError: No module named 'cryptography'` |
| `test_policymesh.py` | `ModuleNotFoundError: No module named 'yaml'` |

---

## 3. Isolated Virtual Environment Setup

Created `.venv` using Python 3.11 and installed core dependencies (excluding broken/unnecessary `asyncio>=3.4.3`, `weasyprint>=60.0`, `pyo3>=0.20.0` from `pyproject.toml` which are stdlib/system-lib/Rust-build-time deps):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install pytest pytest-asyncio pytest-cov pydantic pyyaml cryptography httpx fastapi uvicorn sqlalchemy aiosqlite typer rich prometheus-client ruff
```

**Result:** Exit code `0`.

---

## 4. Baseline Rust Workspace Check

**Command:**
```powershell
Set-Location "c:\Users\pc\OneDrive\Desktop\Praxis\Praxis-Open-Source-main\praxis"
cargo check --workspace
```

**Result:** Exit code `1` — Build failed before reaching workspace crates:
- Workspace manifest warnings: unused `pqcrypto`, unused `repository`, unused `description`.
- Dependency incompatibility: `sqlx-postgres v0.7.4` failed to compile with **15 errors (`E0277: the trait bound !: Decode<'_> is not satisfied`)** due to newer Rust compiler type-inference behavior (rust-lang/rust#148922).
- Static code inspection additionally identified compile errors inside `cryptoledger` (`serde_json::to_string_canonical`, missing `async-trait` and `reqwest` in `Cargo.toml`) and `gateway` (missing `src/error.rs`, missing `pub mod policy_cache`, invalid `ax_body`, `Optional<f32>`, missing `serde_json::json`, duplicate `count` variable in `rate_guard.rs`).

---

## 5. Baseline Startup Check

- `docker-compose up -d` cannot succeed because `gateway/Dockerfile`, `humangate/backend/Dockerfile`, and `observatory/backend/Dockerfile` referenced in `docker-compose.yml` do not exist.
- `observatory/frontend/src/App.tsx` contains a JSX syntax error on line 30 (missing `<` on `StatCard`).
- `praxis/evalforge/runner.py` fails to import due to missing `Optional` import.
- `praxis/meshmemory/store.py` fails to import due to missing `meshmemory/backends/sqlite_backend.py`.
- `praxis/cli/commands/*` (`init`, `verify`, `status`, `report`, `policy`, `eval`) print hardcoded mock success strings.

---

## 6. Summary Counts

| Metric | Baseline Value |
| :--- | :---: |
| Tests passing | 0 |
| Tests failing / collection errors | 2 |
| Rust workspace check | FAIL (sqlx-postgres 0.7.4 + crate errors) |
| Dockerfiles present / required | 0 / 3 |
| End-to-end governance flow working | No |
