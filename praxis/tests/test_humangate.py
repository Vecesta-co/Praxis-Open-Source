import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from praxis.humangate.backend.database import Base, get_db
from praxis.humangate.backend.main import app


@pytest_asyncio.fixture
async def humangate_client(tmp_path, monkeypatch):
    db_url = f"sqlite+aiosqlite:///{tmp_path / 'hg_test.db'}"
    engine = create_async_engine(db_url, echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async def override_get_db():
        async with async_session() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    monkeypatch.setenv("PRAXIS_HUMANGATE_TOKEN", "test-reviewer-secret")

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client

    app.dependency_overrides.clear()
    await engine.dispose()


@pytest.mark.asyncio
async def test_humangate_auth_and_lifecycle(humangate_client, monkeypatch):
    # Create checkpoint
    create_resp = await humangate_client.post(
        "/checkpoints/",
        json={
            "agent_id": "org/prod/a1",
            "session_id": "s1",
            "action_description": "Wire $10,000",
            "risk_level": "HIGH",
            "timeout_seconds": 60,
        },
    )
    assert create_resp.status_code == 201
    cp_id = create_resp.json()["id"]

    # List checkpoints works
    list_resp = await humangate_client.get("/checkpoints/")
    assert list_resp.status_code == 200
    assert len(list_resp.json()) == 1

    # Missing/wrong token denied (401)
    no_auth = await humangate_client.post(
        f"/checkpoints/{cp_id}/approve",
        json={"reviewer_id": "attacker"},
    )
    assert no_auth.status_code == 401

    bad_auth = await humangate_client.post(
        f"/checkpoints/{cp_id}/approve",
        headers={"X-Reviewer-Token": "wrong"},
        json={"reviewer_id": "attacker"},
    )
    assert bad_auth.status_code == 401

    # Valid approval succeeds once
    ok = await humangate_client.post(
        f"/checkpoints/{cp_id}/approve",
        headers={"X-Reviewer-Token": "test-reviewer-secret"},
        json={"reviewer_id": "alice@vecesta.co", "reason": "Verified"},
    )
    assert ok.status_code == 200
    assert ok.json()["status"] == "APPROVED"
    assert ok.json()["reviewed_by"] == "alice@vecesta.co"

    # Double approval rejected (409)
    dup = await humangate_client.post(
        f"/checkpoints/{cp_id}/approve",
        headers={"X-Reviewer-Token": "test-reviewer-secret"},
        json={"reviewer_id": "bob@vecesta.co"},
    )
    assert dup.status_code == 409

    # Fails closed (503) if server token unset
    monkeypatch.delenv("PRAXIS_HUMANGATE_TOKEN", raising=False)
    unconfigured = await humangate_client.post(
        f"/checkpoints/{cp_id}/deny",
        headers={"X-Reviewer-Token": "anything"},
        json={"reviewer_id": "alice@vecesta.co"},
    )
    assert unconfigured.status_code == 503
