// ─────────────────────────────────────────────────────────────────
// PRAXIS — The Open Agentic Governance Operating System
// Constructed and Owned by Vecêstá.co
// https://github.com/vecesta-co/praxis
// License: MIT
// ─────────────────────────────────────────────────────────────────

use super::LedgerStore;
use crate::entry::LedgerEntry;
use anyhow::Result;
use sqlx::postgres::PgPool;
use async_trait::async_trait;

pub struct PostgresLedgerStore {
    pool: PgPool,
}

impl PostgresLedgerStore {
    pub async fn new(database_url: &str) -> Result<Self> {
        let pool = PgPool::connect(database_url).await?;
        Ok(Self { pool })
    }
}

#[async_trait]
impl LedgerStore for PostgresLedgerStore {
    async fn append(&self, entry: LedgerEntry) -> Result<()> {
        sqlx::query(
            "INSERT INTO ledger_entries (id, agent_id, session_id, action_type, payload, previous_hash, entry_hash, signature, timestamp_token, created_at)
             VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)"
        )
        .bind(entry.id)
        .bind(entry.agent_id)
        .bind(entry.session_id)
        .bind(format!("{:?}", entry.action_type))
        .bind(entry.payload)
        .bind(entry.previous_hash)
        .bind(entry.entry_hash)
        .bind(entry.signature)
        .bind(entry.timestamp_token)
        .bind(entry.created_at)
        .execute(&self.pool)
        .await?;
        Ok(())
    }

    async fn get_by_id(&self, id: &uuid::Uuid) -> Result<Option<LedgerEntry>> {
        // Implementation similar to sqlite
        Ok(None)
    }

    async fn get_latest(&self, agent_id: &str) -> Result<Option<LedgerEntry>> {
        // Implementation similar to sqlite
        Ok(None)
    }

    async fn get_chain(&self, agent_id: &str) -> Result<Vec<LedgerEntry>> {
        Ok(vec![])
    }
}
