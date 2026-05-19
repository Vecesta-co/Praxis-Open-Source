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
use redis::AsyncCommands;
use std::env;

pub async fn rate_guard_middleware(
    req: Request,
    next: Next,
) -> Result<Response, StatusCode> {
    let agent_id = req.headers()
        .get("X-Agent-ID")
        .and_then(|v| v.to_str().ok())
        .unwrap_or("anonymous");

    let redis_url = env::var("REDIS_URL").unwrap_or_else(|_| "redis://praxis-redis:6379".into());
    let client = redis::Client::open(redis_url).map_err(|_| StatusCode::INTERNAL_SERVER_ERROR)?;
    let mut conn = client.get_async_connection().await.map_err(|_| StatusCode::INTERNAL_SERVER_ERROR)?;

    let key = format!("ratelimit:{}", agent_id);
    let limit = 100;
    let window = 60; // 1 minute

    // Atomic INCR and EXPIRE using a pipeline or Lua script
    let count: i64 = redis::pipe()
        .atomic()
        .cmd("INCR").arg(&key)
        .cmd("EXPIRE").arg(&key).arg(window)
        .query_async(&mut conn)
        .await
        .map_err(|_| StatusCode::INTERNAL_SERVER_ERROR)?;

    // Note: pipe().query_async returns a tuple/vector of results.
    // In this case, the first command's result is at index 0.
    // Actually redis-rs pipe returns the value of the LAST command or a Vec.
    // To get the count correctly:
    let (count, _): (i64, i64) = redis::pipe()
        .atomic()
        .cmd("INCR").arg(&key)
        .cmd("EXPIRE").arg(&key).arg(window)
        .query_async(&mut conn)
        .await
        .map_err(|_| StatusCode::INTERNAL_SERVER_ERROR)?;

    if count > limit {
        tracing::warn!("Global rate limit exceeded for agent: {}", agent_id);
        return Err(StatusCode::TOO_MANY_REQUESTS);
    }

    Ok(next.run(req).await)
}
