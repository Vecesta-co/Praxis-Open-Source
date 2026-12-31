// ─────────────────────────────────────────────────────────────────
// PRAXIS — The Open Agentic Governance Operating System
// Constructed and Owned by Vecêstá.co
// https://github.com/vecesta-co/praxis
// License: MIT
// ─────────────────────────────────────────────────────────────────

use super::LedgerStore;
use crate::entry::{ActionType, LedgerEntry};
use anyhow::Result;
use async_trait::async_trait;
use chrono::{DateTime, Utc};
use sqlx::postgres::PgPool;
use uuid::Uuid;

pub struct PostgresLedgerStore {
    pool: PgPool,
}

type RawRow = (
    String,
    String,
    String,
    String,
    String,
    Option<String>,
    String,
    String,
    Option<String>,
    String,
);

fn parse_action_type(raw: &str) -> ActionType {
    match raw {
        "ToolCall" => ActionType::ToolCall,
        "LLMRequest" => ActionType::LLMRequest,
        "LLMResponse" => ActionType::LLMResponse,
        "MemoryRead" => ActionType::MemoryRead,
        "MemoryWrite" => ActionType::MemoryWrite,
        "PolicyCheck" => ActionType::PolicyCheck,
        "HumanGateEvent" => ActionType::HumanGateEvent,
        _ => ActionType::Custom,
    }
}

fn row_to_entry(row: RawRow) -> Result<LedgerEntry> {
    let id = Uuid::parse_str(&row.0)?;
    let payload: serde_json::Value = serde_json::from_str(&row.4)?;
    let created_at: DateTime<Utc> = DateTime::parse_from_rfc3339(&row.9)?.with_timezone(&Utc);
    Ok(LedgerEntry {
        id,
        agent_id: row.1,
        session_id: row.2,
        action_type: parse_action_type(&row.3),
        payload,
        previous_hash: row.5,
        entry_hash: row.6,
        signature: row.7,
        timestamp_token: row.8,
        created_at,
    })
}

impl PostgresLedgerStore {
    pub async fn new(database_url: &str) -> Result<Self> {
        let pool = PgPool::connect(database_url).await?;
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
            )",
        )
        .execute(&pool)
        .await?;
        Ok(Self { pool })
    }
}

#[async_trait]
impl LedgerStore for PostgresLedgerStore {
    async fn append(&self, entry: LedgerEntry) -> Result<()> {
        sqlx::query(
            "INSERT INTO ledger_entries (id, agent_id, session_id, action_type, payload, previous_hash, entry_hash, signature, timestamp_token, created_at)
             VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)",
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

    async fn get_by_id(&self, id: &Uuid) -> Result<Option<LedgerEntry>> {
        let row = sqlx::query_as::<_, RawRow>(
            "SELECT id, agent_id, session_id, action_type, payload, previous_hash, entry_hash, signature, timestamp_token, created_at
             FROM ledger_entries WHERE id = $1",
        )
        .bind(id.to_string())
        .fetch_optional(&self.pool)
        .await?;
        row.map(row_to_entry).transpose()
    }

    async fn get_latest(&self, agent_id: &str) -> Result<Option<LedgerEntry>> {
        let row = sqlx::query_as::<_, RawRow>(
            "SELECT id, agent_id, session_id, action_type, payload, previous_hash, entry_hash, signature, timestamp_token, created_at
             FROM ledger_entries WHERE agent_id = $1 ORDER BY created_at DESC LIMIT 1",
        )
        .bind(agent_id)
        .fetch_optional(&self.pool)
        .await?;
        row.map(row_to_entry).transpose()
    }

    async fn get_chain(&self, agent_id: &str) -> Result<Vec<LedgerEntry>> {
        let rows = sqlx::query_as::<_, RawRow>(
            "SELECT id, agent_id, session_id, action_type, payload, previous_hash, entry_hash, signature, timestamp_token, created_at
             FROM ledger_entries WHERE agent_id = $1 ORDER BY created_at ASC",
        )
        .bind(agent_id)
        .fetch_all(&self.pool)
        .await?;
        rows.into_iter().map(row_to_entry).collect()
    }
}
