# Live Demo Script (3–4 Minutes)

**Command:**
```powershell
cd Praxis-Open-Source-main
$env:PYTHONPATH = "."
.\.venv\Scripts\python.exe -m praxis.demo.run_demo
```

**Narrative & Verified Output Sequence:**
1. **Authorized tool (`read_market_brief`):** Succeeds in ~27 ms while redacting `api_key` before writing to `AuditLedger`.
2. **Prohibited tool (`drop_customer_table`):** Blocked **before** execution (`side_effect=False`) by `deny_destructive_ops` rule.
3. **Approval-gated tool (`payment_transfer`):** Paused with `ApprovalRequiredError` and `HIGH` heuristic risk score.
4. **Human sign-off:** `vansh@vecesta.co` approves, minting a single-use scoped token.
5. **Single-use execution:** Transfer executes once with the valid token.
6. **Replay attack blocked:** Reusing the same approval token is immediately rejected.
7. **Delegated escalation blocked:** Child agent `intern-bot` (scoped to `read_public_docs`) is denied `read_market_brief`.
8. **Audit verification:** Full SHA3-256 hash chain + Ed25519 signatures verify (`valid=True`, 8 entries).
9. **Compliance evidence:** EU AI Act indicator mapping reports Articles 9, 12, and 14 status directly from verified ledger state.
10. **Tamper test:** Modifying row 1 directly on disk is immediately detected (`valid=False`, `entry_hash tampered`).
