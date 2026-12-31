// ─────────────────────────────────────────────────────────────────
// PRAXIS — The Open Agentic Governance Operating System
// Constructed and Owned by Vecêstá.co
// https://github.com/vecesta-co/praxis
// License: MIT
// ─────────────────────────────────────────────────────────────────

use crate::entry::LedgerEntry;
use crate::chain::{verify_chain, ChainError};
use crate::signer::Signer;
use thiserror::Error;

#[derive(Error, Debug)]
pub enum VerificationError {
    #[error("Chain integrity failure: {0}")]
    ChainBroken(#[from] ChainError),
    #[error("Signature mismatch at position {0}")]
    InvalidSignature(usize),
    #[error("Missing timestamp token at position {0}")]
    MissingTimestamp(usize),
}

/// Perform a full verification of a ledger chain, including hash integrity,
/// signature validity, and timestamp presence.
pub fn full_verify(entries: &[LedgerEntry], public_key: &[u8]) -> Result<(), VerificationError> {
    // 1. Verify Hash Chain
    verify_chain(entries)?;

    // 2. Verify Signatures
    for (i, entry) in entries.iter().enumerate() {
        if !Signer::verify(public_key, entry.entry_hash.as_bytes(), &entry.signature) {
            return Err(VerificationError::InvalidSignature(i));
        }
        
        // 3. Verify Timestamp (Optional depending on policy, here we log warning)
        if entry.timestamp_token.is_none() {
            tracing::warn!("Entry {} missing RFC 3161 timestamp token", entry.id);
        }
    }

    Ok(())
}
