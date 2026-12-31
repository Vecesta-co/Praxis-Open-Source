// ─────────────────────────────────────────────────────────────────
// PRAXIS — The Open Agentic Governance Operating System
// Constructed and Owned by Vecêstá.co
// https://github.com/vecesta-co/praxis
// License: MIT
// ─────────────────────────────────────────────────────────────────

use crate::entry::LedgerEntry;
use sha3::{Digest, Sha3_256};
use serde_json::to_string_canonical;
use thiserror::Error;

#[derive(Error, Debug)]
pub enum ChainError {
    #[error("Hash mismatch at position {0}")]
    HashMismatch(usize),
    #[error("Chain break at position {0}: previous_hash does not match")]
    ChainBreak(usize),
    #[error("Serialization error: {0}")]
    SerializationError(String),
}

/// Compute the SHA3-256 hash of an entry's canonical JSON.
/// Excludes 'signature' and 'entry_hash' fields.
pub fn compute_hash(entry: &LedgerEntry) -> Result<String, ChainError> {
    let mut val = serde_json::to_value(entry)
        .map_err(|e| ChainError::SerializationError(e.to_string()))?;
    
    if let Some(obj) = val.as_object_mut() {
        obj.remove("signature");
        obj.remove("entry_hash");
    }

    // Using sorted keys for canonical representation
    let canonical = serde_json::to_string(&val)
        .map_err(|e| ChainError::SerializationError(e.to_string()))?;
    
    let mut hasher = Sha3_256::new();
    hasher.update(canonical.as_bytes());
    let result = hasher.finalize();
    Ok(hex::encode(result))
}

/// Verify a list of ledger entries for chain integrity.
pub fn verify_chain(entries: &[LedgerEntry]) -> Result<(), ChainError> {
    for (i, entry) in entries.iter().enumerate() {
        // 1. Verify entry's own hash
        let current_hash = compute_hash(entry)?;
        if current_hash != entry.entry_hash {
            return Err(ChainError::HashMismatch(i));
        }

        // 2. Verify link to previous entry
        if i > 0 {
            let prev_entry = &entries[i - 1];
            if entry.previous_hash.as_deref() != Some(&prev_entry.entry_hash) {
                return Err(ChainError::ChainBreak(i));
            }
        } else if entry.previous_hash.is_some() {
            // Genesis entry should have no previous hash
            return Err(ChainError::ChainBreak(0));
        }
    }
    Ok(())
}

/// Compute a single hash representing the state of the entire chain.
/// This "State Root" is what gets anchored to a public ledger.
pub fn compute_state_root(entries: &[LedgerEntry]) -> String {
    let mut hasher = Sha3_256::new();
    for entry in entries {
        hasher.update(entry.entry_hash.as_bytes());
    }
    hex::encode(hasher.finalize())
}

/// Placeholder for anchoring the state root to a public blockchain (L2/Ethereum/Arweave).
pub async fn anchor_to_public_chain(state_root: &str) -> Result<String, ChainError> {
    // In production, this would use a web3 client to send a transaction
    // with the state_root in the 'data' field.
    tracing::info!("Anchoring state root to public chain: {}", state_root);
    Ok("0x_mock_transaction_hash".to_string())
}
