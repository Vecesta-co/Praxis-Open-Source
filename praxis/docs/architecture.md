# PRAXIS Architecture

All diagrams below reflect the verified implementation in `praxis/`. Components that are experimental or incomplete (`cryptoledger` Postgres reads, `gateway` upstream proxies, `CedarBridge`) are explicitly noted.

## 1. System Architecture

```mermaid
flowchart TD
    Agent["AI Agent (@agent / @tool / @checkpoint)"] --> Runtime["GovernanceRuntime (praxis/core/runtime.py)"]
    Runtime --> Policy["PolicyMesh (engine.py / parser.py / trust.py)"]
    Runtime --> Approval["ApprovalStore (single-use scoped tokens)"]
    Runtime --> Ledger["AuditLedger (SQLite + SHA3-256 + Ed25519)"]
    Runtime --> Exec["Target Callable (timeout guarded)"]
    Agent --> Memory["MeshMemory (AES-256-GCM + HKDF + AAD)"]
    Ledger --> Compliance["ComplianceAtlas (EU AI Act HTML/JSON)"]
    Policy --> Eval["EvalForge (YAML scenario assertions)"]
    Human["Human Reviewer"] --> HG["HumanGate FastAPI (token auth + CAS)"]
    Obs["Observatory FastAPI (/metrics + /fleet/status)"]
```

## 2. Governance Decision Flow

```mermaid
flowchart LR
    Req["Action Request"] --> ID{"Namespaced ID\n& valid policy?"}
    ID -- No --> Deny["DENY (fail-closed)"]
    ID -- Yes --> Del{"Within delegation\nscope & rate limit?"}
    Del -- No --> Deny
    Del -- Yes --> Eval{"PolicyMesh Precedence:\nDENY > APPROVAL > ALLOW"}
    Eval -- Deny --> Deny
    Eval -- Require Approval --> Gate["Hold & Raise ApprovalRequiredError"]
    Eval -- Allow --> Run["Execute with Timeout"]
    Deny --> Log["Append to AuditLedger"]
    Gate --> Log
    Run --> Log
```

## 3. Human Approval Lifecycle

```mermaid
stateDiagram-v2
    [*] --> PENDING: require_approval matched
    PENDING --> APPROVED: Reviewer token + reviewer_id
    PENDING --> DENIED: Reviewer denies
    PENDING --> EXPIRED: TTL elapsed (TIMEOUT)
    APPROVED --> CONSUMED: First matching tool call (single-use)
    APPROVED --> REVOKED: Reviewer revokes
    APPROVED --> EXPIRED: TTL elapsed before use
    CONSUMED --> [*]
    DENIED --> [*]
    REVOKED --> [*]
    EXPIRED --> [*]
```

## 4. Audit Verification Flow

```mermaid
flowchart LR
    Event["Governance Event"] --> Redact["Recursive Secret Redaction"]
    Redact --> Canon["Canonical JSON (sorted keys)"]
    Canon --> Hash["SHA3-256(record + previous_hash)"]
    Hash --> Sign["Ed25519 Signature"]
    Sign --> DB["SQLite (append-only triggers)"]
    DB --> Verify["praxis verify: recompute chain & verify sigs"]
```

## 5. Multi-Agent Delegation

```mermaid
flowchart TD
    Parent["Parent Agent\nscope: [read_public_docs, read_market_brief]"] --> Grant["DelegationGrant (TTL bounded)\nallowed_tools: [read_public_docs]"]
    Grant --> Child["Child Agent"]
    Child --> OK["read_public_docs -> ALLOWED"]
    Child --> Block["read_market_brief -> DENIED (exceeds grant)"]
```

## 6. Memory Protection (MeshMemory)

```mermaid
flowchart LR
    Master["Master Key (env)"] --> HKDF["HKDF-SHA256(agent_id)"]
    HKDF --> Key["Per-Agent 256-bit Key"]
    Key --> AES["AES-256-GCM + AAD(agent_id:key)"]
    AES --> SQLite["SqliteMemoryBackend (scope + TTL)"]
```

## Security Boundary Notes

- **AuditLedger** provides tamper-evident logging, not physical immutability against an attacker who holds both the SQLite file and the Ed25519 private signing key.
- **CedarBridge** is currently a fail-closed stub.
- **TrustScorer** defaults unknown agents to `0.5` (configurable).
