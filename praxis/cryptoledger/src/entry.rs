// ─────────────────────────────────────────────────────────────────
// PRAXIS — The Open Agentic Governance Operating System
// Constructed and Owned by Vecêstá.co
// https://github.com/vecesta-co/praxis
// License: MIT
// ─────────────────────────────────────────────────────────────────

use serde::{Deserialize, Serialize};
use uuid::Uuid;
use chrono::{DateTime, Utc};
use serde_json::Value;

#[derive(Debug, Serialize, Deserialize, Clone, PartialEq)]
pub enum ActionType {
    ToolCall,
    LLMRequest,
    LLMResponse,
    MemoryRead,
    MemoryWrite,
    PolicyCheck,
    HumanGateEvent,
    Custom,
}

#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct LedgerEntry {
    /// Time-ordered UUID (v7)
    pub id: Uuid,
    pub agent_id: String,
    pub session_id: String,
    pub action_type: ActionType,
    pub payload: Value,
    /// Hash of the previous entry in the chain
    pub previous_hash: Option<String>,
    /// SHA3-256 hash of the canonical JSON representation
    pub entry_hash: String,
    /// ML-DSA-65 signature, hex-encoded
    pub signature: String,
    /// RFC 3161 timestamp token, base64
    pub timestamp_token: Option<String>,
    pub created_at: DateTime<Utc>,
}

impl LedgerEntry {
    pub fn new(
        agent_id: String,
        session_id: String,
        action_type: ActionType,
        payload: Value,
        previous_hash: Option<String>,
    ) -> Self {
        Self {
            id: Uuid::now_v7(),
            agent_id,
            session_id,
            action_type,
            payload,
            previous_hash,
            entry_hash: String::new(),
            signature: String::new(),
            timestamp_token: None,
            created_at: Utc::now(),
        }
    }
}
