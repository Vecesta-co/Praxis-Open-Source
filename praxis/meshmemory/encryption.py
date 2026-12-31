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

def encrypt_value(key: bytes, plaintext: str) -> str:
    """Encrypt using AES-256-GCM."""
    aesgcm = AESGCM(key)
    nonce = os.urandom(12)
    ciphertext = aesgcm.encrypt(nonce, plaintext.encode(), None)
    return (nonce + ciphertext).hex()

def decrypt_value(key: bytes, hex_ciphertext: str) -> str:
    """Decrypt using AES-256-GCM."""
    aesgcm = AESGCM(key)
    data = bytes.fromhex(hex_ciphertext)
    nonce = data[:12]
    ciphertext = data[12:]
    plaintext = aesgcm.decrypt(nonce, ciphertext, None)
    return plaintext.decode()
