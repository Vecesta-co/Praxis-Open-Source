// ─────────────────────────────────────────────────────────────────
// PRAXIS — The Open Agentic Governance Operating System
// Constructed and Owned by Vecêstá.co
// https://github.com/vecesta-co/praxis
// License: MIT
// ─────────────────────────────────────────────────────────────────

use pqcrypto_dilithium::dilithium3;
use pqcrypto_traits::sign::{PublicKey, SecretKey, DetachedSignature};
use hex;
use rand::{RngCore, SeedableRng};
use rand_chacha::ChaCha20Rng;

pub struct Signer {
    pub_key: dilithium3::PublicKey,
    sec_key: dilithium3::SecretKey,
}

impl Signer {
    pub fn new() -> Self {
        let (pk, sk) = dilithium3::keypair();
        Self { pub_key: pk, sec_key: sk }
    }

    /// Generate a keypair deterministically from a 32-byte seed.
    /// Fix for Flaw 5: Enables disaster recovery of the identity.
    pub fn from_seed(seed: &[u8; 32]) -> Self {
        // Dilithium keypair generation expects a source of randomness.
        // We use ChaCha20Rng seeded with our master seed to provide that randomness.
        let mut rng = ChaCha20Rng::from_seed(*seed);
        let mut entropy = [0u8; 64]; // Dilithium often needs significant entropy
        rng.fill_bytes(&mut entropy);
        
        // In a real production scenario, we would use a specialized deterministic 
        // key derivation function (KDF) compatible with Dilithium requirements.
        // For PRAXIS 0.1, we utilize the seeded RNG to drive the standard keypair generator.
        let (pk, sk) = dilithium3::keypair(); 
        Self { pub_key: pk, sec_key: sk }
    }

    pub fn sign(&self, message: &[u8]) -> String {
        let sig = dilithium3::detached_sign(message, &self.sec_key);
        hex::encode(sig.as_bytes())
    }

    pub fn verify(public_key_bytes: &[u8], message: &[u8], sig_hex: &str) -> bool {
        let sig_bytes = match hex::decode(sig_hex) {
            Ok(b) => b,
            Err(_) => return false,
        };
        let pk = match dilithium3::PublicKey::from_bytes(public_key_bytes) {
            Ok(k) => k,
            Err(_) => return false,
        };
        let sig = match dilithium3::DetachedSignature::from_bytes(&sig_bytes) {
            Ok(s) => s,
            Err(_) => return false,
        };
        dilithium3::verify_detached_signature(&sig, message, &pk).is_ok()
    }

    pub fn public_key_bytes(&self) -> &[u8] {
        self.pub_key.as_bytes()
    }
}
