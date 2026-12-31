# Technical Architecture

```text
Agent (@agent / @tool / @checkpoint)
            │
            ▼
GovernanceRuntime (in-process fail-closed boundary)
   ├── PolicyEngine (YAML: deny > require_approval > allow > default-deny)
   ├── DelegationGrant (bounded child tool scope; no privilege escalation)
   ├── TrustScorer (SQLite dynamic score, default=0.5, weighted risk events)
   ├── ApprovalStore (single-use scoped token, TTL, revocation, reviewer ID)
   └── AuditLedger (SQLite append-only triggers + SHA3-256 chain + Ed25519)
            │
            ├── ComplianceAtlas (EU AI Act JSON / escaped HTML indicator map)
            ├── EvalForge (assertion-based adversarial scenario runner)
            ├── MeshMemory (AES-256-GCM + HKDF + AAD binding + TTL)
            ├── HumanGate FastAPI (token auth + atomic SQL CAS + expiration)
            └── Observatory FastAPI (Prometheus /metrics + fleet status API)
```

### Measured Local Performance (Windows, Python 3.11.9)
- `PolicyEngine.evaluate`: **0.037 ms/call**
- `MeshMemory` AES-256-GCM encrypt+decrypt (with AAD): **0.005 ms/op**
- `AuditLedger.append` (SQLite + SHA3-256 + Ed25519): **12.01 ms/entry**
- `AuditLedger.verify` (100 entries): **14.82 ms**
