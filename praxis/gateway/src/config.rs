// ─────────────────────────────────────────────────────────────────
// PRAXIS — The Open Agentic Governance Operating System
// Constructed and Owned by Vecêstá.co
// https://github.com/vecesta-co/praxis
// License: MIT
// ─────────────────────────────────────────────────────────────────

use serde::Deserialize;
use config::{Config, ConfigError, File};

#[derive(Debug, Deserialize)]
pub struct GatewayConfig {
    pub database_url: String,
    pub redis_url: String,
    pub log_level: String,
}

impl GatewayConfig {
    pub fn load() -> Result<Self, ConfigError> {
        let s = Config::builder()
            .add_source(File::with_name("config/gateway").required(false))
            .add_source(config::Environment::with_prefix("PRAXIS"))
            .build()?;

        s.try_deserialize()
    }
}
