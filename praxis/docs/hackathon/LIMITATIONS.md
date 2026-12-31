# Honest Limitations & Future Work

1. **Rust `cryptoledger` & `gateway` crates:** Do not currently build in this environment due to `sqlx-postgres v0.7.4` incompatibility with the installed Rust compiler (rust-lang/rust#148922) and unimplemented stub routes/reads.
2. **Docker stack:** `docker-compose.yml` references 3 Dockerfiles (`gateway`, `humangate/backend`, `observatory/backend`) that have not yet been authored.
3. **Frontend dashboards:** `humangate/frontend` and `observatory/frontend` currently display static mock cards (though the JSX syntax error in `observatory/frontend/src/App.tsx` was fixed).
4. **Cedar DSL:** `CedarBridge` is a fail-closed stub until a native Cedar evaluator is integrated.
5. **External anchoring:** `AuditLedger` is tamper-evident, not physically immutable against someone who controls both the SQLite file and the Ed25519 private key. Production deployments should anchor head hashes externally.
6. **Compliance scope:** Only EU AI Act Articles 9, 12, and 14 have automated indicator checks; HIPAA, ISO 42001, NIST RMF, and SOC 2 mappers remain static stubs. Indicator mappings are **not** legal certification.
