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
pub struct OpenAIRequest {
    pub model: String,
    pub messages: Vec<Value>,
    pub temperature: Option<f32>,
}

pub async fn handle_openai_proxy(Json(payload): Json<OpenAIRequest>) -> impl IntoResponse {
    let api_key = match env::var("OPENAI_API_KEY") {
        Ok(k) if !k.trim().is_empty() => k,
        _ => {
            return (
                StatusCode::SERVICE_UNAVAILABLE,
                Json(json!({ "error": "OPENAI_API_KEY is not configured" })),
            );
        }
    };
    let base = env::var("OPENAI_API_BASE")
        .unwrap_or_else(|_| "https://api.openai.com/v1".to_string());
    let url = format!("{}/chat/completions", base.trim_end_matches('/'));

    let client = Client::new();
    match client
        .post(&url)
        .bearer_auth(api_key)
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
                .unwrap_or_else(|_| json!({ "error": "Invalid JSON from upstream OpenAI endpoint" }));
            (status, Json(body))
        }
        Err(err) => {
            tracing::error!("OpenAI upstream request failed: {}", err);
            (
                StatusCode::BAD_GATEWAY,
                Json(json!({ "error": format!("Upstream request failed: {}", err) })),
            )
        }
    }
}
