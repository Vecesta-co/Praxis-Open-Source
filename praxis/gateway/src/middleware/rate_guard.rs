// ─────────────────────────────────────────────────────────────────
// PRAXIS — The Open Agentic Governance Operating System
// Constructed and Owned by Vecêstá.co
// https://github.com/vecesta-co/praxis
// License: MIT
// ─────────────────────────────────────────────────────────────────

use axum::{
    extract::Request,
    http::StatusCode,
    middleware::Next,
    response::Response,
};
use std::env;

pub async fn rate_guard_middleware(req: Request, next: Next) -> Result<Response, StatusCode> {
    let agent_id = req
        .headers()
        .get("X-Agent-ID")
        .and_then(|v| v.to_str().ok())
        .unwrap_or("anonymous");

    let redis_url = env::var("REDIS_URL").unwrap_or_else(|_| "redis://praxis-redis:6379".into());
    let client = redis::Client::open(redis_url).map_err(|_| StatusCode::INTERNAL_SERVER_ERROR)?;
    let mut conn = client
        .get_async_connection()
        .await
        .map_err(|_| StatusCode::INTERNAL_SERVER_ERROR)?;

    let key = format!("ratelimit:{}", agent_id);
    let limit: i64 = 100;
    let window: i64 = 60;

    // Single atomic INCR; only set EXPIRE on first increment so the window is fixed
    let count: i64 = redis::cmd("INCR")
        .arg(&key)
        .query_async(&mut conn)
        .await
        .map_err(|_| StatusCode::INTERNAL_SERVER_ERROR)?;

    if count == 1 {
        let _: () = redis::cmd("EXPIRE")
            .arg(&key)
            .arg(window)
            .query_async(&mut conn)
            .await
            .map_err(|_| StatusCode::INTERNAL_SERVER_ERROR)?;
    }

    if count > limit {
        tracing::warn!("Global rate limit exceeded for agent: {}", agent_id);
        return Err(StatusCode::TOO_MANY_REQUESTS);
    }

    Ok(next.run(req).await)
}
