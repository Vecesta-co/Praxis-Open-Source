import asyncio
import tempfile
import time
from pathlib import Path

from praxis.core.ledger import AuditLedger
from praxis.meshmemory.encryption import decrypt_value, derive_agent_key, encrypt_value
from praxis.policymesh.engine import PolicyEngine
from praxis.policymesh.models import PolicyRequest


async def bench() -> None:
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        p = Path(tmp) / "p.yaml"
        p.write_text(
            'version: "1.0"\n'
            "global_rate_limit: 10000\n"
            "rules:\n"
            "  - id: a\n"
            "    action: allow\n"
            '    agent_id: "org/*"\n'
            '    tool_name: "read_*"\n'
            "  - id: d\n"
            "    action: deny\n"
            '    tool_name: "drop_*"\n',
            encoding="utf-8",
        )
        engine = PolicyEngine(p)
        req = PolicyRequest(
            agent_id="org/prod/a1",
            action_type="ToolCall",
            tool_name="read_doc",
            session_id="s",
        )
        t0 = time.perf_counter()
        for _ in range(500):
            await engine.evaluate(req)
        dt = (time.perf_counter() - t0) * 1000
        print(f"PolicyEngine.evaluate: 500 calls in {dt:.2f} ms ({dt / 500:.3f} ms/call)")

        ledger = AuditLedger(Path(tmp) / "a.db")
        t0 = time.perf_counter()
        for i in range(100):
            ledger.append(
                agent_id="org/prod/a1",
                session_id="s",
                action_type="ToolCall",
                decision="allow",
                payload={"i": i},
            )
        dt = (time.perf_counter() - t0) * 1000
        print(
            f"AuditLedger.append (SQLite+SHA3-256+Ed25519): 100 entries in {dt:.2f} ms ({dt / 100:.2f} ms/entry)"
        )

        t0 = time.perf_counter()
        ver = ledger.verify()
        dt = (time.perf_counter() - t0) * 1000
        print(f"AuditLedger.verify (100 entries): {dt:.2f} ms (valid={ver.valid})")

        key = derive_agent_key("bench-master-key", "org/prod/a1")
        t0 = time.perf_counter()
        for _ in range(500):
            ct = encrypt_value(key, "sensitive payload data", aad="org/prod/a1:k")
            decrypt_value(key, ct, aad="org/prod/a1:k")
        dt = (time.perf_counter() - t0) * 1000
        print(f"MeshMemory AES-256-GCM enc+dec: 500 ops in {dt:.2f} ms ({dt / 500:.3f} ms/op)")


if __name__ == "__main__":
    asyncio.run(bench())
