# PRAXIS — The Open Agentic Governance Operating System
Constructed and Owned by Vecêstá.co (a solo company run by Vansh Dhawan)
https://github.com/vecesta-co/praxis
License: MIT

```text
 ██████╗ ██████╗  █████╗ ██╗  ██╗██╗███████╗
 ██╔══██╗██╔══██╗██╔══██╗╚██╗██╔╝██║██╔════╝
 ██████╔╝██████╔╝███████║ ╚███╔╝ ██║███████╗
 ██╔═══╝ ██╔══██╗██╔══██║ ██╔██╗ ██║╚════██║
 ██║     ██║  ██║██║  ██║██╔╝ ██╗██║███████║
 ╚═╝     ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝╚══════╝
```

**Every agent. Every action. Every proof. Yours alone.**

[![CI Status](https://github.com/vecesta-co/praxis/actions/workflows/ci.yml/badge.svg)](https://github.com/vecesta-co/praxis/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/release/python-3110/)
[![Rust 2021](https://img.shields.io/badge/rust-2021-orange.svg)](https://www.rust-lang.org/)

**Constructed and Owned by Vecêstá.co (a solo company run by Vansh Dhawan)**

## Manifesto

The giants — Google, Microsoft, OpenAI, and Anthropic — are building walls. They offer governance as a service, a separately billed runtime, or a cloud-locked feature. They charge rent on the trust that should be your birthright as a builder. They want to be your infrastructure landlord.

PRAXIS is the community's answer. It is a sovereign, auditable, and free Agentic Governance Operating System. It is designed to ensure that as agents move from simple chatbots to persistent, autonomous workloads, they remain under human control, follow explicit policy, and leave an immutable trail of proof.

We believe that governance cannot be bolted on; it must be the architecture. PRAXIS is that architecture.

## Feature Matrix

| Feature | OpenAI Symphony | Microsoft AGT | Anthropic Managed | Asqav | **PRAXIS** |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Self-hostable | ❌ | Partial | ❌ | ✅ | **✅** |
| Post-quantum Signatures | ❌ | ❌ | ❌ | ✅ | **✅** |
| Multi-agent Ledger | ❌ | ❌ | ❌ | 🔜 | **✅** |
| Human-in-the-loop UI | ❌ | ❌ | ❌ | ❌ | **✅** |
| Encrypted Memory | ❌ | ❌ | ❌ | ❌ | **✅** |
| Community Eval | ❌ | ❌ | ❌ | ❌ | **✅** |
| Model Agnostic | ❌ | Partial | ❌ | ✅ | **✅** |

## Quickstart

Get PRAXIS running in 5 commands:

```bash
# 1. Clone and enter
git clone https://github.com/vecesta-co/praxis.git && cd praxis

# 2. Initialize environment
cp .env.example .env

# 3. Generate ML-DSA-65 keys
praxis init --generate-keys

# 4. Start the stack
docker-compose up -d

# 5. Verify health
praxis status
```

## Architecture

```text
┌────────────────────────────────────────────────────────────────┐
│                        PRAXIS PLATFORM                         │
│                  Constructed and Owned by Vecêstá.co (a solo company run by Vansh Dhawan)           │
├──────────────┬──────────────┬──────────────┬───────────────────┤
│  CryptoLedger│  PolicyMesh  │  HumanGate   │   MeshMemory      │
│  (Rust core) │  (Python)    │  (FastAPI)   │   (Encrypted)     │
├──────────────┴──────────────┴──────────────┴───────────────────┤
│                    PRAXIS Gateway (Rust / Axum)                │
├────────────────────────────────────────────────────────────────┤
│              Framework Adapters (Plugin Layer)                 │
│   LangChain │ CrewAI │ OpenAI Agents │ LangGraph │ Haystack    │
├────────────────────────────────────────────────────────────────┤
│      EvalForge │ ComplianceAtlas │ Observatory Dashboard       │
└────────────────────────────────────────────────────────────────┘
```

## Module Overview

- **CryptoLedger**: A Rust-based, post-quantum secure hash-chain ledger that records every agent action with ML-DSA-65 signatures.
- **PolicyMesh**: A declarative policy engine that enforces least-privilege tool access and trust-based execution limits.
- **HumanGate**: An asynchronous human-in-the-loop checkpoint system for high-risk agent decisions.
- **MeshMemory**: Encrypted, scoped agent memory that prevents cross-agent data leakage.
- **EvalForge**: A community-driven evaluation harness for testing agent reliability and safety.
- **ComplianceAtlas**: Automatic mapping of agent logs to regulatory standards like the EU AI Act and NIST RMF.
- **Observatory**: A real-time dashboard for monitoring fleet health, trust scores, and budget burn.

## Community

- **Contributing**: See [CONTRIBUTING.md](CONTRIBUTING.md)
- **Discord**: [Join our community](https://discord.gg/vecesta-praxis) (Placeholder)
- **RFCs**: Browse our [RFC process](https://github.com/vecesta-co/praxis/tree/main/rfcs)

## License

Constructed and Owned by Vecêstá.co (a solo company run by Vansh Dhawan).
This software is free. It will always be free at its core. No corporation owns its soul.
Licensed under the [MIT License](LICENSE).
