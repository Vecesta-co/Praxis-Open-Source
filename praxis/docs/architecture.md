# PRAXIS Architecture Deep Dive
### Constructed and Owned by Vecêstá.co

PRAXIS is designed as a modular governance layer that sits between your agentic workloads and the external world (LLMs, APIs, Databases).

## High-Level Flow

1. **Interception**: Every agent action (LLM query, tool call) passes through the **PRAXIS Gateway**.
2. **Evaluation**: The Gateway consults **PolicyMesh** to determine if the action is allowed based on:
   - Agent Identity
   - Action Type
   - Resource Scoping
   - Real-time Trust Score
3. **Verification**: If allowed, the Gateway forwards the request and logs the attempt to the **CryptoLedger**.
4. **Oversight**: If an action is flagged as high-risk, **HumanGate** triggers a checkpoint, pausing execution until a human review is complete.
5. **Persistence**: All metadata and decision traces are stored in a cryptographically verifiable hash-chain.

## Key Components

- **CryptoLedger (Rust)**: High-throughput, post-quantum secure logging.
- **PolicyMesh (Python/Cedar)**: Declarative, human-readable governance rules.
- **HumanGate (React/FastAPI)**: Asynchronous human-in-the-loop interface.
- **MeshMemory (SQLCipher)**: Encrypted, scoped agent memory.
- **Observatory (Prometheus/React)**: Real-time fleet observability.
