# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import asyncio
import os
import sys

# Add current directory to path
sys.path.append(os.getcwd())

from praxis.meshmemory.encryption import encrypt_value, decrypt_value, derive_agent_key

def test_memory_encryption():
    print("Testing MeshMemory Encryption...")
    
    master_key = "very_secret_master_key_1234567890"
    agent_id = "agent-alpha-001"
    
    # 1. Derive agent key
    agent_key = derive_agent_key(master_key, agent_id)
    print(f"Derived key for {agent_id}: {agent_key.hex()[:10]}...")
    
    # 2. Encrypt
    original_text = "Sensitive medical record: User has high blood pressure."
    encrypted = encrypt_value(agent_key, original_text)
    print(f"Encrypted text: {encrypted[:20]}...")
    
    # 3. Decrypt
    decrypted = decrypt_value(agent_key, encrypted)
    print(f"Decrypted text: {decrypted}")
    
    assert decrypted == original_text
    
    # 4. Try decrypting with wrong key
    wrong_agent_id = "agent-beta-999"
    wrong_key = derive_agent_key(master_key, wrong_agent_id)
    try:
        decrypt_value(wrong_key, encrypted)
        print("FAIL: Decrypted with wrong key!")
        assert False
    except Exception:
        print("Success: Decryption failed with wrong key as expected.")

    print("MeshMemory Encryption test passed!")

if __name__ == "__main__":
    test_memory_encryption()
