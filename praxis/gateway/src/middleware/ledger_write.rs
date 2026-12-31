// ─────────────────────────────────────────────────────────────────
// PRAXIS — The Open Agentic Governance Operating System
// Constructed and Owned by Vecêstá.co
// https://github.com/vecesta-co/praxis
// License: MIT
// ─────────────────────────────────────────────────────────────────

use axum::{
    extract::Request,
    middleware::Next,
    response::Response,
};
use cryptoledger::{LedgerEntry, ActionType};
use serde_json::json;

pub async fn ledger_write_middleware(
    req: Request,
    next: Next,
) -> Response {
    let agent_id = req.headers()
        .get("X-Agent-ID")
        .and_then(|v| v.to_str().ok())
        .unwrap_or("anonymous")
        .to_string();

    let session_id = req.headers()
        .get("X-Session-ID")
        .and_then(|v| v.to_str().ok())
        .unwrap_or("default")
        .to_string();

    // 1. Run the request
    let response = next.run(req).await;
    let status_code = response.status().as_u16();

    // 2. Log the action to CryptoLedger in the background
    // This ensures sub-millisecond overhead for the proxying itself
    tokio::spawn(async move {
        let entry = LedgerEntry::new(
            agent_id,
            session_id,
            ActionType::LLMRequest,
            json!({ "status": status_code }),
            None,
        );
        
        // In a real implementation, we would append to the store
        tracing::debug!("Ledger Entry Created: {}", entry.id);
    });

    response
}
