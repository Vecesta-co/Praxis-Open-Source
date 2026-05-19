// ─────────────────────────────────────────────────────────────────
// PRAXIS — The Open Agentic Governance Operating System
// Constructed and Owned by Vecêstá.co
// https://github.com/vecesta-co/praxis
// License: MIT
// ─────────────────────────────────────────────────────────────────

pub mod config;
pub mod router;
pub mod middleware;
pub mod proxy;
pub mod health;
pub mod error;

pub use error::GatewayError;
