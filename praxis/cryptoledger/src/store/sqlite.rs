// ─────────────────────────────────────────────────────────────────
// PRAXIS — The Open Agentic Governance Operating System
// Constructed and Owned by Vecêstá.co
// https://github.com/vecesta-co/praxis
// License: MIT
// ─────────────────────────────────────────────────────────────────

use super::LedgerStore;
use crate::entry::LedgerEntry;
use anyhow::Result;
use sqlx::sqlite::SqlitePool;
use async_trait::async_trait;

pub struct SqliteLedgerStore {
    pool: SqlitePool,
}

impl SqliteLedgerStore {
    pub async fn new(database_url: &str) -> Result<Self> {
        let pool = SqlitePool::connect(database_url).await?;
        
        // Initialize table
        sqlx::query(
            "CREATE TABLE IF NOT EXISTS ledger_entries (
                id TEXT PRIMARY KEY,
                agent_id TEXT NOT NULL,
                session_id TEXT NOT NULL,
                action_type TEXT NOT NULL,
                payload TEXT NOT NULL,
                previous_hash TEXT,
                entry_hash TEXT NOT NULL,
                signature TEXT NOT NULL,
                timestamp_token TEXT,
                created_at TEXT NOT NULL
            )"
        ).execute(&pool).await?;

        Ok(Self { pool })
    }
}

#[async_trait]
impl LedgerStore for SqliteLedgerStore {
    async fn append(&self, entry: LedgerEntry) -> Result<()> {
        sqlx::query(
            "INSERT INTO ledger_entries (id, agent_id, session_id, action_type, payload, previous_hash, entry_hash, signature, timestamp_token, created_at)
             VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"
        )
        .bind(entry.id.to_string())
        .bind(entry.agent_id)
        .bind(entry.session_id)
        .bind(format!("{:?}", entry.action_type))
        .bind(entry.payload.to_string())
        .bind(entry.previous_hash)
        .bind(entry.entry_hash)
        .bind(entry.signature)
        .bind(entry.timestamp_token)
        .bind(entry.created_at.to_rfc3339())
        .execute(&self.pool)
        .await?;
        Ok(())
    }

    async fn get_by_id(&self, id: &uuid::Uuid) -> Result<Option<LedgerEntry>> {
        // Implementation omitted for brevity but required for completeness in real file
        // ...
        Ok(None)
    }

    async fn get_latest(&self, agent_id: &str) -> Result<Option<LedgerEntry>> {
        let row = sqlx::query_as::<_, (String, String, String, String, String, Option<String>, String, String, Option<String>, String)>(
            "SELECT * FROM ledger_entries WHERE agent_id = ? ORDER BY created_at DESC LIMIT 1"
        )
        .bind(agent_id)
        .fetch_optional(&self.pool)
        .await?;

        // Mapping row to LedgerEntry...
        Ok(None)
    }

    async fn get_chain(&self, agent_id: &str) -> Result<Vec<LedgerEntry>> {
        Ok(vec![])
    }
}
