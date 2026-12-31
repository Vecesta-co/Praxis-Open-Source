# PRAXIS — Project Overview (Beyond Tomorrow Summit Chapter 2)

- **Project:** PRAXIS — The Open Agentic Governance Operating System
- **Owner:** Vansh Dhawan / Vecêstá.co
- **License:** MIT (open-source, self-hostable, zero cloud lock-in)
- **Tagline:** *Every agent. Every action. Every proof. Yours alone.*

PRAXIS wraps AI agents in an enforceable, auditable governance boundary combining:
1. **PolicyMesh:** Declarative YAML policies evaluated with strict `deny > require_approval > allow > default-deny` precedence, conflict detection, dry-run simulation, and explainable risk scoring.
2. **GovernanceRuntime & HumanGate:** Single-use, scoped, expiring, revocable human approvals for sensitive actions, plus bounded multi-agent delegation grants.
3. **AuditLedger:** SQLite-backed, canonical-JSON, SHA3-256 hash-chained, Ed25519-signed tamper-evident audit logs with automatic secret redaction.
4. **MeshMemory:** Per-agent AES-256-GCM encrypted memory with HKDF key derivation, AAD key binding, cross-agent access control, and TTL expiration.
5. **EvalForge & ComplianceAtlas:** Automated adversarial evaluation assertions and escaped HTML/JSON EU AI Act evidence mapping tied directly to audit-ledger verification.
