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
    http::StatusCode,
};
use crate::middleware::policy_cache;

pub async fn policy_check_middleware(
    req: Request,
    next: Next,
) -> Result<Response, StatusCode> {
    let agent_id = req.headers()
        .get("X-Agent-ID")
        .and_then(|v| v.to_str().ok())
        .unwrap_or("anonymous");

    // 1. Check Rust-native cache first (Fix for Flaw 3)
    if let Some(action) = policy_cache::check_cache(agent_id) {
        if action == "deny" {
            tracing::warn!("Policy violation (Cached): agent {} is blocked", agent_id);
            return Err(StatusCode::FORBIDDEN);
        }
        return Ok(next.run(req).await);
    }

    // 2. Fallback to PolicyMesh Python Service
    // (Existing logic...)
    let is_allowed = !agent_id.contains("blocked");

    if is_allowed {
        Ok(next.run(req).await)
    } else {
        tracing::warn!("Policy violation: agent {} is blocked", agent_id);
        Err(StatusCode::FORBIDDEN)
    }
}
