// ─────────────────────────────────────────────────────────────────
// PRAXIS — The Open Agentic Governance Operating System
// Constructed and Owned by Vecêstá.co
// https://github.com/vecesta-co/praxis
// License: MIT
// ─────────────────────────────────────────────────────────────────

pub mod sqlite;
pub mod postgres;

use async_trait::async_trait;
use crate::entry::LedgerEntry;
use anyhow::Result;

#[async_trait]
pub trait LedgerStore: Send + Sync {
    async fn append(&self, entry: LedgerEntry) -> Result<()>;
    async fn get_by_id(&self, id: &uuid::Uuid) -> Result<Option<LedgerEntry>>;
    async fn get_latest(&self, agent_id: &str) -> Result<Option<LedgerEntry>>;
    async fn get_chain(&self, agent_id: &str) -> Result<Vec<LedgerEntry>>;
}
