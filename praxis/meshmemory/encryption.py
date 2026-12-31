# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes

def derive_agent_key(master_key: str, agent_id: str) -> bytes:
    """Derive a per-agent key from the master key using HKDF."""
    hkdf = HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=None,
        info=agent_id.encode(),
    )
    return hkdf.derive(master_key.encode())

def encrypt_value(key: bytes, plaintext: str, aad: str | None = None) -> str:
    """Encrypt using AES-256-GCM with optional associated authenticated data (AAD)."""
    aesgcm = AESGCM(key)
    nonce = os.urandom(12)
    aad_bytes = aad.encode("utf-8") if aad is not None else None
    ciphertext = aesgcm.encrypt(nonce, plaintext.encode("utf-8"), aad_bytes)
    return (nonce + ciphertext).hex()

def decrypt_value(key: bytes, hex_ciphertext: str, aad: str | None = None) -> str:
    """Decrypt using AES-256-GCM with optional associated authenticated data (AAD)."""
    aesgcm = AESGCM(key)
    data = bytes.fromhex(hex_ciphertext)
    if len(data) < 28:
        raise ValueError("Invalid ciphertext length")
    nonce = data[:12]
    ciphertext = data[12:]
    aad_bytes = aad.encode("utf-8") if aad is not None else None
    plaintext = aesgcm.decrypt(nonce, ciphertext, aad_bytes)
    return plaintext.decode("utf-8")
