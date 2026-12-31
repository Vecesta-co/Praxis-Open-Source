// ─────────────────────────────────────────────────────────────────
// PRAXIS — The Open Agentic Governance Operating System
// Constructed and Owned by Vecêstá.co
// https://github.com/vecesta-co/praxis
// License: MIT
// ─────────────────────────────────────────────────────────────────

use axum::{http::StatusCode, response::IntoResponse, Json};
use reqwest::Client;
use serde_json::{json, Value};
use std::env;

pub async fn handle_generic_proxy(Json(payload): Json<Value>) -> impl IntoResponse {
    let upstream = match env::var("PRAXIS_GENERIC_UPSTREAM_URL") {
        Ok(u) if !u.trim().is_empty() => u,
        _ => {
            return (
                StatusCode::SERVICE_UNAVAILABLE,
                Json(json!({ "error": "PRAXIS_GENERIC_UPSTREAM_URL is not configured" })),
            );
        }
    };

    let client = Client::new();
    match client.post(&upstream).json(&payload).send().await {
        Ok(resp) => {
            let status = StatusCode::from_u16(resp.status().as_u16())
                .unwrap_or(StatusCode::BAD_GATEWAY);
            let body = resp
                .json::<Value>()
                .await
                .unwrap_or_else(|_| json!({ "error": "Invalid JSON from upstream endpoint" }));
            (status, Json(body))
        }
        Err(err) => {
            tracing::error!("Generic upstream request failed: {}", err);
            (
                StatusCode::BAD_GATEWAY,
                Json(json!({ "error": format!("Upstream request failed: {}", err) })),
            )
        }
    }
}
