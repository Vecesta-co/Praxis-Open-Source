// ─────────────────────────────────────────────────────────────────
// PRAXIS — The Open Agentic Governance Operating System
// Constructed and Owned by Vecêstá.co
// https://github.com/vecesta-co/praxis
// License: MIT
// ─────────────────────────────────────────────────────────────────

use axum::{http::StatusCode, response::IntoResponse, Json};
use serde::{Deserialize, Serialize};
use serde_json::json;

#[derive(Debug, Deserialize, Serialize)]
pub struct OpenAIRequest {
    pub model: String,
    pub messages: Vec<serde_json::Value>,
    pub temperature: Option<f32>,
}

pub async fn handle_openai_proxy(Json(payload): Json<OpenAIRequest>) -> impl IntoResponse {
    tracing::info!("Proxying OpenAI request for model: {}", payload.model);

    (
        StatusCode::OK,
        Json(json!({
            "id": "chatcmpl-praxis",
            "object": "chat.completion",
            "created": chrono::Utc::now().timestamp(),
            "model": payload.model,
            "choices": [{
                "index": 0,
                "message": {
                    "role": "assistant",
                    "content": "PRAXIS Proxy Response (stub — configure upstream provider)"
                },
                "finish_reason": "stop"
            }]
        })),
    )
}
