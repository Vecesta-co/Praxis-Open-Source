import asyncio
import pytest
from cryptography.exceptions import InvalidTag
from praxis.meshmemory.encryption import decrypt_value, derive_agent_key, encrypt_value
from praxis.meshmemory.store import MemoryAccessDenied, MeshMemory


def test_encryption_aad_prevents_ciphertext_swap():
    key = derive_agent_key("master-secret-key-for-testing", "org/env/a1")
    ct = encrypt_value(key, "sensitive-data", aad="org/env/a1:k1")
    assert decrypt_value(key, ct, aad="org/env/a1:k1") == "sensitive-data"
    with pytest.raises(InvalidTag):
        decrypt_value(key, ct, aad="org/env/a1:k2")


@pytest.mark.asyncio
async def test_meshmemory_isolation_and_ttl(tmp_path):
    mem = MeshMemory(
        master_key="master-secret-key-for-testing",
        backend_url=f"sqlite:///{tmp_path / 'mem.db'}",
    )
    await mem.write("org/env/alpha", "secret", {"token": "abc"}, scope="private")
    assert await mem.read("org/env/alpha", "secret") == {"token": "abc"}

    with pytest.raises(MemoryAccessDenied):
        await mem.read("org/env/alpha", "secret", requesting_agent_id="org/env/beta")

    await mem.write(
        "org/env/alpha",
        "shared_doc",
        {"note": "ok"},
        scope="shared",
        allowed_readers=["org/env/beta"],
    )
    assert await mem.read("org/env/alpha", "shared_doc", requesting_agent_id="org/env/beta") == {"note": "ok"}
    with pytest.raises(MemoryAccessDenied):
        await mem.read("org/env/alpha", "shared_doc", requesting_agent_id="org/env/gamma")

    await mem.write("org/env/alpha", "temp", "gone", ttl_seconds=1)
    await asyncio.sleep(1.1)
    assert await mem.read("org/env/alpha", "temp") is None
    deleted = await mem.expire_stale()
    assert deleted >= 1

    with pytest.raises(ValueError):
        await mem.write("org/env/alpha", "bad", "x", scope="world")
