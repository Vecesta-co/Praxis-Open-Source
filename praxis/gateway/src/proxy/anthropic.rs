// ─────────────────────────────────────────────────────────────────
// PRAXIS — The Open Agentic Governance Operating System
// Constructed and Owned by Vecêstá.co
// https://github.com/vecesta-co/praxis
// License: MIT
// ─────────────────────────────────────────────────────────────────

use axum::{http::StatusCode, response::IntoResponse, Json};
use reqwest::Client;
use serde::{Deserialize, Serialize};
use serde_json::{json, Value};
use std::env;

#[derive(Debug, Deserialize, Serialize)]
pub struct AnthropicRequest {
    pub model: String,
    pub messages: Vec<Value>,
    pub max_tokens: i32,
}

pub async fn handle_anthropic_proxy(Json(payload): Json<AnthropicRequest>) -> impl IntoResponse {
    let api_key = match env::var("ANTHROPIC_API_KEY") {
        Ok(k) if !k.trim().is_empty() => k,
        _ => {
            return (
                StatusCode::SERVICE_UNAVAILABLE,
                Json(json!({ "error": "ANTHROPIC_API_KEY is not configured" })),
            );
        }
    };
    let base = env::var("ANTHROPIC_API_BASE")
        .unwrap_or_else(|_| "https://api.anthropic.com/v1".to_string());
    let url = format!("{}/messages", base.trim_end_matches('/'));

    let client = Client::new();
    match client
        .post(&url)
        .header("x-api-key", api_key)
        .header("anthropic-version", "2023-06-01")
        .json(&payload)
        .send()
        .await
    {
        Ok(resp) => {
            let status = StatusCode::from_u16(resp.status().as_u16())
                .unwrap_or(StatusCode::BAD_GATEWAY);
            let body = resp
                .json::<Value>()
                .await
                .unwrap_or_else(|_| json!({ "error": "Invalid JSON from upstream Anthropic endpoint" }));
            (status, Json(body))
        }
        Err(err) => {
            tracing::error!("Anthropic upstream request failed: {}", err);
            (
                StatusCode::BAD_GATEWAY,
                Json(json!({ "error": format!("Upstream request failed: {}", err) })),
            )
        }
    }
}
