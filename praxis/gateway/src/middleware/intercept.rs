// ─────────────────────────────────────────────────────────────────
// PRAXIS — The Open Agentic Governance Operating System
// Constructed and Owned by Vecêstá.co
// https://github.com/vecesta-co/praxis
// License: MIT
// ─────────────────────────────────────────────────────────────────

use ax_body::Body;
use axum::{
    extract::Request,
    middleware::Next,
    response::Response,
    http::HeaderValue,
};
use uuid::Uuid;

pub async fn intercept_middleware(
    mut req: Request,
    next: Next,
) -> Response {
    // Fix for Flaw 7: Generate and propagate Trace-ID
    let trace_id = req.headers()
        .get("X-Praxis-Trace-ID")
        .and_then(|v| v.to_str().ok())
        .map(|s| s.to_string())
        .unwrap_or_else(|| Uuid::now_v7().to_string());

    let agent_id = req.headers()
        .get("X-Agent-ID")
        .and_then(|v| v.to_str().ok())
        .unwrap_or("anonymous");

    tracing::debug!(trace_id = %trace_id, agent_id = %agent_id, "Intercepting request");

    // Inject Trace-ID into request headers for downstream services
    req.headers_mut().insert("X-Praxis-Trace-ID", HeaderValue::from_str(&trace_id).unwrap());

    let mut response = next.run(req).await;

    // Also return Trace-ID in the response headers for the client
    response.headers_mut().insert("X-Praxis-Trace-ID", HeaderValue::from_str(&trace_id).unwrap());

    response
}
