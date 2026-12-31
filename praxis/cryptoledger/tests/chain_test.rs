// ─────────────────────────────────────────────────────────────────
// PRAXIS — The Open Agentic Governance Operating System
// Constructed and Owned by Vecêstá.co
// https://github.com/vecesta-co/praxis
// License: MIT
// ─────────────────────────────────────────────────────────────────

#[cfg(test)]
mod tests {
    use cryptoledger::entry::{LedgerEntry, ActionType};
    use cryptoledger::chain::{compute_hash, verify_chain};
    use serde_json::json;

    #[test]
    fn test_hash_consistency() {
        let entry = LedgerEntry::new(
            "agent-1".to_string(),
            "session-1".to_string(),
            ActionType::ToolCall,
            json!({"tool": "search"}),
            None,
        );
        
        let hash1 = compute_hash(&entry).unwrap();
        let hash2 = compute_hash(&entry).unwrap();
        
        assert_eq!(hash1, hash2);
    }

    #[test]
    fn test_chain_verification() {
        let mut entry1 = LedgerEntry::new(
            "agent-1".to_string(),
            "session-1".to_string(),
            ActionType::Custom,
            json!({}),
            None,
        );
        entry1.entry_hash = compute_hash(&entry1).unwrap();

        let mut entry2 = LedgerEntry::new(
            "agent-1".to_string(),
            "session-1".to_string(),
            ActionType::Custom,
            json!({}),
            Some(entry1.entry_hash.clone()),
        );
        entry2.entry_hash = compute_hash(&entry2).unwrap();

        let chain = vec![entry1, entry2];
        assert!(verify_chain(&chain).is_ok());
    }
}
