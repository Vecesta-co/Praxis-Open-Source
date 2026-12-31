import json
import sqlite3
import pytest
from praxis.core.ledger import AuditLedger


def test_ledger_chain_signing_and_redaction(tmp_path):
    db = tmp_path / "audit.db"
    ledger = AuditLedger(db_path=db)

    e1 = ledger.append(
        agent_id="org/env/a1",
        session_id="s1",
        action_type="ToolCall",
        tool_name="login",
        decision="allow",
        payload={"user": "alice", "password": "super-secret-password", "api_key": "sk-123"},
    )
    e2 = ledger.append(
        agent_id="org/env/a1",
        session_id="s1",
        action_type="ToolCall",
        tool_name="search",
        decision="allow",
        payload={"query": "praxis", "custom_secret": "abc"},
        redact_fields=["custom_secret"],
    )

    assert e1.previous_hash == "0" * 64
    assert e2.previous_hash == e1.entry_hash
    assert e1.payload["password"] == "[REDACTED]"
    assert e1.payload["api_key"] == "[REDACTED]"
    assert e2.payload["custom_secret"] == "[REDACTED]"

    res = ledger.verify(expected_head_hash=e2.entry_hash, trusted_public_key_b64=ledger.public_key_b64)
    assert res.valid is True
    assert res.entries_checked == 2
    assert res.head_hash == e2.entry_hash

    out = ledger.export_json(tmp_path / "export.json")
    exported = json.loads(out.read_text(encoding="utf-8"))
    assert exported["verification"]["valid"] is True
    assert len(exported["entries"]) == 2


def test_ledger_append_only_trigger_and_tamper_detection(tmp_path):
    db = tmp_path / "audit.db"
    ledger = AuditLedger(db_path=db)
    ledger.append(
        agent_id="org/env/a1",
        session_id="s1",
        action_type="ToolCall",
        decision="allow",
        payload={"amount": 10},
    )
    ledger.append(
        agent_id="org/env/a1",
        session_id="s1",
        action_type="ToolCall",
        decision="allow",
        payload={"amount": 20},
    )

    # DB-level trigger blocks direct UPDATE/DELETE
    with sqlite3.connect(str(db)) as conn:
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute("UPDATE audit_entries SET decision = 'deny' WHERE seq = 1")
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute("DELETE FROM audit_entries WHERE seq = 1")

        # Simulate privileged attacker bypassing trigger and modifying disk row
        conn.execute("DROP TRIGGER prevent_audit_update")
        conn.execute("UPDATE audit_entries SET payload_json = '{\"amount\":999999}' WHERE seq = 1")
        conn.commit()

    check = ledger.verify()
    assert check.valid is False
    assert any("entry_hash tampered" in e for e in check.errors)
