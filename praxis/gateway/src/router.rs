// ─────────────────────────────────────────────────────────────────
// PRAXIS — The Open Agentic Governance Operating System
// Constructed and Owned by Vecêstá.co
// https://github.com/vecesta-co/praxis
// License: MIT
// ─────────────────────────────────────────────────────────────────

use axum::{
    routing::{get, post},
    Router,
    middleware,
};
use crate::middleware::{
    intercept::intercept_middleware,
    policy_check::policy_check_middleware,
    ledger_write::ledger_write_middleware,
    rate_guard::rate_guard_middleware,
};
use crate::proxy::{
    openai::handle_openai_proxy,
    anthropic::handle_anthropic_proxy,
    generic::handle_generic_proxy,
};

pub async fn create_router() -> anyhow::Result<Router> {
    let router = Router::new()
        .route("/health", get(crate::health::health_check))
        
        // Governance Proxy Endpoints
        .route("/v1/chat/completions", post(handle_openai_proxy))
        .route("/v1/messages", post(handle_anthropic_proxy))
        .route("/proxy/generic", post(handle_generic_proxy))
        
        // Ledger Endpoints (Direct Access)
        .route("/ledger/append", post(|| async { "Append" }))
        .route("/ledger/verify", post(|| async { "Verify" }))
        
        // Middleware stack: Rate Limit -> Identity/Intercept -> Policy Check -> Ledger Write
        .layer(middleware::from_fn(ledger_write_middleware))
        .layer(middleware::from_fn(policy_check_middleware))
        .layer(middleware::from_fn(intercept_middleware))
        .layer(middleware::from_fn(rate_guard_middleware));

    Ok(router)
}
