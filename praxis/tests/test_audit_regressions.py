import copy
import sqlite3
import pytest
from httpx import ASGITransport, AsyncClient

from praxis.core.ledger import AuditLedger, redact_sensitive
from praxis.humangate.backend.routes import approvals, checkpoints
from praxis.observatory.backend.main import app as obs_app


def test_redact_sensitive_comprehensive_cases():
    original = {
        "user": "alice",
        "Password": "pw1",
        "nested": {
            "API_KEY": "sk-test",
            "custom_field": "must-hide",
            "keep": "visible",
        },
        "items": [
            {"token": "tok-1", "label": "a"},
            {"MixedCustom": "secret-2", "ok": True},
        ],
        "pair": ({"private_key": "pk-1"}, {"other_secret": "os-1"}),
    }
    snapshot = copy.deepcopy(original)

    redacted = redact_sensitive(
        original,
        extra_fields=[" custom_field ", "mixedcustom", "other_secret", "custom_field", ""],
    )

    # Original input must not be mutated
    assert original == snapshot

    # Default & custom sensitive fields redacted recursively (including lists & tuples)
    assert redacted["user"] == "alice"
    assert redacted["Password"] == "[REDACTED]"
    assert redacted["nested"]["API_KEY"] == "[REDACTED]"
    assert redacted["nested"]["custom_field"] == "[REDACTED]"
    assert redacted["nested"]["keep"] == "visible"
    assert redacted["items"][0]["token"] == "[REDACTED]"
    assert redacted["items"][0]["label"] == "a"
    assert redacted["items"][1]["MixedCustom"] == "[REDACTED]"
    assert redacted["items"][1]["ok"] is True
    assert redacted["pair"][0]["private_key"] == "[REDACTED]"
    assert redacted["pair"][1]["other_secret"] == "[REDACTED]"

    # Empty input and empty extra_fields
    assert redact_sensitive(None) == {}
    assert redact_sensitive({}) == {}
    assert redact_sensitive({"safe": 1}, extra_fields=[]) == {"safe": 1}

    # Passing a bare string as extra_fields raises TypeError instead of iterating chars
    with pytest.raises(TypeError):
        redact_sensitive({"custom": "val"}, extra_fields="custom")


def test_ledger_verify_rejects_signature_without_public_key(tmp_path):
    db = tmp_path / "audit.db"
    ledger = AuditLedger(db_path=db)
    ledger.append(
        agent_id="org/prod/a1",
        session_id="s1",
        action_type="ToolCall",
        decision="allow",
        payload={"ok": True},
    )

    conn = sqlite3.connect(str(db))
    try:
        conn.execute("DROP TRIGGER prevent_audit_update")
        conn.execute("UPDATE audit_entries SET public_key = NULL WHERE seq = 1")
        conn.commit()
    finally:
        conn.close()

    res = ledger.verify()
    assert res.valid is False
    assert any("without public_key" in err for err in res.errors)


def test_humangate_approvals_router_reuses_authenticated_router():
    assert approvals.router is checkpoints.router


@pytest.mark.asyncio
async def test_observatory_rejects_invalid_trust_score():
    transport = ASGITransport(app=obs_app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        for bad in ("not-a-number", None, "nan", "inf"):
            resp = await client.post(
                "/api/v1/fleet/events",
                json={"agent_id": "org/prod/a1", "action_type": "ToolCall", "trust_score": bad},
            )
            assert resp.status_code == 400
