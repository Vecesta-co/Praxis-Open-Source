// ─────────────────────────────────────────────────────────────────
// PRAXIS — The Open Agentic Governance Operating System
// Constructed and Owned by Vecêstá.co
// https://github.com/vecesta-co/praxis
// License: MIT
// ─────────────────────────────────────────────────────────────────

use anyhow::{bail, Result};
use base64::{engine::general_purpose, Engine as _};
use reqwest::Client;

/// HTTP RFC 3161 Timestamp Authority (TSA) client.
pub struct TimestampClient {
    tsa_url: String,
    http_client: Client,
}

impl TimestampClient {
    pub fn new(tsa_url: String) -> Self {
        Self {
            tsa_url,
            http_client: Client::new(),
        }
    }

    /// Submit a timestamp query to the configured TSA endpoint and return the
    /// base64-encoded response token bytes. Fails explicitly on empty URL or
    /// non-success HTTP status rather than returning a simulated token.
    pub async fn get_timestamp_token(&self, request_bytes: &[u8]) -> Result<String> {
        if self.tsa_url.trim().is_empty() {
            bail!("TSA URL is not configured");
        }

        let response = self
            .http_client
            .post(&self.tsa_url)
            .header("Content-Type", "application/timestamp-query")
            .body(request_bytes.to_vec())
            .send()
            .await?;

        let status = response.status();
        if !status.is_success() {
            bail!("TSA endpoint returned HTTP {}", status);
        }

        let token_bytes = response.bytes().await?;
        if token_bytes.is_empty() {
            bail!("TSA endpoint returned an empty timestamp token");
        }

        Ok(general_purpose::STANDARD.encode(token_bytes))
    }
}
