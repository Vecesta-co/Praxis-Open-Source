// ─────────────────────────────────────────────────────────────────
// PRAXIS — The Open Agentic Governance Operating System
// Constructed and Owned by Vecêstá.co
// https://github.com/vecesta-co/praxis
// License: MIT
// ─────────────────────────────────────────────────────────────────

use axum::{
    extract::Request,
    http::HeaderValue,
    middleware::Next,
    response::Response,
};
use uuid::Uuid;

pub async fn intercept_middleware(mut req: Request, next: Next) -> Response {
    let trace_id = req
        .headers()
        .get("X-Praxis-Trace-ID")
        .and_then(|v| v.to_str().ok())
        .filter(|s| s.len() <= 128 && s.is_ascii())
        .map(|s| s.to_string())
        .unwrap_or_else(|| Uuid::now_v7().to_string());

    let agent_id = req
        .headers()
        .get("X-Agent-ID")
        .and_then(|v| v.to_str().ok())
        .unwrap_or("anonymous");

    tracing::debug!(trace_id = %trace_id, agent_id = %agent_id, "Intercepting request");

    if let Ok(val) = HeaderValue::from_str(&trace_id) {
        req.headers_mut().insert("X-Praxis-Trace-ID", val);
    }

    let mut response = next.run(req).await;

    if let Ok(val) = HeaderValue::from_str(&trace_id) {
        response.headers_mut().insert("X-Praxis-Trace-ID", val);
    }

    response
}
