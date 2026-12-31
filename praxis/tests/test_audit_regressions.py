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


def test_ledger_external_anchor_detects_full_db_rewrite(tmp_path):
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    key = Ed25519PrivateKey.generate()
    db = tmp_path / "audit.db"
    anchor = tmp_path / "anchors.jsonl"

    ledger = AuditLedger(db_path=db, signing_key=key)
    ledger.append(agent_id="org/prod/a1", session_id="s1", action_type="ToolCall", decision="allow")
    ledger.append(agent_id="org/prod/a1", session_id="s1", action_type="ToolCall", decision="deny")
    receipt = ledger.anchor_head(anchor)
    assert receipt["entries_checked"] == 2

    ok = ledger.verify_against_anchor(anchor, trusted_public_key_b64=ledger.public_key_b64)
    assert ok.valid is True

    # Simulate attacker who owns BOTH SQLite DB and Ed25519 private key rewriting DB from genesis
    db.unlink()
    rewritten = AuditLedger(db_path=db, signing_key=key)
    rewritten.append(agent_id="org/prod/a1", session_id="s1", action_type="ToolCall", decision="allow")
    rewritten.append(agent_id="org/prod/a1", session_id="s1", action_type="ToolCall", decision="allow")

    assert rewritten.verify().valid is True  # Internally consistent rewrite!
    pinned = rewritten.verify_against_anchor(anchor, trusted_public_key_b64=ledger.public_key_b64)
    assert pinned.valid is False  # External anchor catches the rewrite!
    assert any("mismatch" in e for e in pinned.errors)


def test_cedar_bridge_real_forbid_overrides():
    from praxis.policymesh.cedar_bridge import CedarBridge
    from praxis.policymesh.models import PolicyRequest

    bridge = CedarBridge()
    policy = """
        permit(principal == Agent::"org/prod/*", action == Action::"ToolCall");
        forbid(principal == Agent::"org/prod/*", action == Action::"ToolCall", resource == Tool::"drop_*");
    """
    r_ok = bridge.evaluate(
        PolicyRequest(agent_id="org/prod/bot", action_type="ToolCall", tool_name="read_doc", session_id="s1"),
        policy,
    )
    assert r_ok.allowed is True

    r_deny = bridge.evaluate(
        PolicyRequest(agent_id="org/prod/bot", action_type="ToolCall", tool_name="drop_table", session_id="s1"),
        policy,
    )
    assert r_deny.allowed is False
    assert r_deny.decision == "deny"

    r_default = bridge.evaluate(
        PolicyRequest(agent_id="org/other/bot", action_type="ToolCall", tool_name="read_doc", session_id="s1"),
        policy,
    )
    assert r_default.allowed is False

    r_bad = bridge.evaluate(
        PolicyRequest(agent_id="org/prod/bot", action_type="ToolCall", session_id="s1"),
        "not valid cedar",
    )
    assert r_bad.allowed is False


@pytest.mark.asyncio
async def test_email_notifier_unconfigured_and_smtp(monkeypatch):
    from types import SimpleNamespace
    from unittest.mock import MagicMock
    from praxis.humangate.backend.notify import email as email_mod

    cp = SimpleNamespace(
        id=7,
        agent_id="org/prod/a1",
        session_id="s1",
        risk_level="HIGH",
        status="PENDING",
        action_description="Transfer $100",
    )

    monkeypatch.delenv("PRAXIS_SMTP_HOST", raising=False)
    monkeypatch.delenv("PRAXIS_ALERT_EMAIL", raising=False)
    assert await email_mod.notify_checkpoint(cp) is False

    mock_smtp = MagicMock()
    mock_smtp.__enter__.return_value = mock_smtp
    monkeypatch.setenv("PRAXIS_SMTP_HOST", "smtp.example.local")
    monkeypatch.setenv("PRAXIS_ALERT_EMAIL", "sec@example.local")
    monkeypatch.setenv("PRAXIS_SMTP_USE_TLS", "false")
    monkeypatch.setattr(email_mod.smtplib, "SMTP", lambda *a, **kw: mock_smtp)
    assert await email_mod.notify_checkpoint(cp) is True
    assert mock_smtp.send_message.called


@pytest.mark.asyncio
async def test_ipfs_publisher_real_http(monkeypatch):
    import httpx
    from praxis.evalforge.ipfs_publisher import IPFSPublisher

    class FakeResponse:
        def __init__(self, status_code, payload):
            self.status_code = status_code
            self._payload = payload
            self.text = str(payload)

        def json(self):
            return self._payload

    class FakeClient:
        def __init__(self, *a, **kw):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *a):
            return False

        async def post(self, url, files):
            assert url.endswith("/api/v0/add")
            return FakeResponse(200, {"Hash": "QmRealTestCID12345"})

    monkeypatch.setattr(httpx, "AsyncClient", FakeClient)
    pub = IPFSPublisher("http://127.0.0.1:5001")
    cid = await pub.publish({"scenario": "test", "passed": True})
    assert cid == "QmRealTestCID12345"
