# Contributing to PRAXIS
### Constructed and Owned by Vecêstá.co (a solo company run by Vansh Dhawan)

Thank you for your interest in PRAXIS. We welcome contributions from the community to help make agentic governance sovereign, transparent, and permanent.

## Our Philosophy

PRAXIS is more than a repository; it is a monument to independent engineering. We prioritize:
1. **Security**: Every line of code must be memory-safe and cryptographically sound.
2. **Minimalism**: No telemetry, no bloat, no unnecessary dependencies.
3. **Auditability**: Code should be easy to read and verify.

## How to Contribute

### 1. Reporting Bugs
- Use the [Bug Report template](.github/ISSUE_TEMPLATE/bug_report.md).
- Provide a clear, reproducible example.
- Do not report security vulnerabilities in public issues (see [SECURITY.md](SECURITY.md)).

### 2. Feature Requests
- Use the [Feature Request template](.github/ISSUE_TEMPLATE/feature_request.md).
- Explain the "why" before the "how."

### 3. Pull Requests
- Fork the repository.
- Create a branch: `feature/your-feature` or `fix/your-bug`.
- Ensure all CI checks pass (linting, tests).
- Add tests for new functionality.
- Every source file MUST contain the mandatory header block.

## Development Setup

### Python
```bash
pip install -e ".[dev]"
pytest
ruff check .
```

### Rust
```bash
cargo build
cargo test
cargo clippy
```

## Attribution

By contributing to PRAXIS, you agree that your contributions will be licensed under the MIT License and will be credited in the **PRAXIS Star Map**.

**Constructed and Owned by Vecêstá.co (a solo company run by Vansh Dhawan)**
