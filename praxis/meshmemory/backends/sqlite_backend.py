# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

"""
SQLite storage backend for MeshMemory.

Uses parameterized queries, agent-scoped primary keys, and TTL expiration.
"""

from __future__ import annotations

import asyncio
import json
import sqlite3
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional


def _parse_sqlite_path(backend_url: str) -> str:
    if backend_url == ":memory:" or backend_url.endswith("://:memory:"):
        return ":memory:"
    for prefix in ("sqlite+aiosqlite:///", "sqlite:///"):
        if backend_url.startswith(prefix):
            return backend_url[len(prefix) :]
    return backend_url


class SqliteMemoryBackend:
    """Async-friendly SQLite backend for encrypted agent memory entries."""

    def __init__(self, backend_url: str = "sqlite:///memory.db"):
        raw_path = _parse_sqlite_path(backend_url)
        self.db_path = raw_path
        self._is_memory = raw_path == ":memory:"
        self._mem_conn: Optional[sqlite3.Connection] = None
        if self._is_memory:
            self._mem_conn = sqlite3.connect(":memory:", check_same_thread=False)
            self._mem_conn.row_factory = sqlite3.Row
        else:
            Path(raw_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        if self._mem_conn is not None:
            return self._mem_conn
        conn = sqlite3.connect(self.db_path, timeout=30.0)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        conn = self._connect()
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS mesh_memory (
                id TEXT NOT NULL,
                agent_id TEXT NOT NULL,
                key TEXT NOT NULL,
                value TEXT NOT NULL,
                expiry INTEGER,
                scope TEXT NOT NULL DEFAULT 'private',
                allowed_readers TEXT NOT NULL DEFAULT '[]',
                created_at INTEGER NOT NULL,
                PRIMARY KEY (agent_id, key)
            )
            """
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_memory_expiry ON mesh_memory (expiry)"
        )
        conn.commit()
        if not self._is_memory:
            conn.close()

    def _store_sync(
        self,
        agent_id: str,
        key: str,
        value: str,
        expiry: Optional[int],
        scope: str,
        allowed_readers: Optional[List[str]],
    ) -> str:
        entry_id = str(uuid.uuid4())
        readers_json = json.dumps(allowed_readers or [])
        now = int(time.time())
        conn = self._connect()
        try:
            conn.execute(
                """
                INSERT INTO mesh_memory (id, agent_id, key, value, expiry, scope, allowed_readers, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(agent_id, key) DO UPDATE SET
                    id=excluded.id,
                    value=excluded.value,
                    expiry=excluded.expiry,
                    scope=excluded.scope,
                    allowed_readers=excluded.allowed_readers,
                    created_at=excluded.created_at
                """,
                (entry_id, agent_id, key, value, expiry, scope, readers_json, now),
            )
            conn.commit()
        finally:
            if not self._is_memory:
                conn.close()
        return entry_id

    async def store(
        self,
        agent_id: str,
        key: str,
        value: str,
        expiry: Optional[int] = None,
        scope: str = "private",
        allowed_readers: Optional[List[str]] = None,
    ) -> str:
        return await asyncio.to_thread(
            self._store_sync, agent_id, key, value, expiry, scope, allowed_readers
        )

    def _get_sync(self, agent_id: str, key: str) -> Optional[Dict[str, Any]]:
        conn = self._connect()
        try:
            row = conn.execute(
                """
                SELECT id, agent_id, key, value, expiry, scope, allowed_readers, created_at
                FROM mesh_memory
                WHERE agent_id = ? AND key = ?
                """,
                (agent_id, key),
            ).fetchone()
        finally:
            if not self._is_memory:
                conn.close()

        if not row:
            return None

        expiry = row["expiry"]
        if expiry is not None and expiry <= int(time.time()):
            return None

        return {
            "id": row["id"],
            "agent_id": row["agent_id"],
            "key": row["key"],
            "value": row["value"],
            "expiry": expiry,
            "scope": row["scope"],
            "allowed_readers": json.loads(row["allowed_readers"]),
            "created_at": row["created_at"],
        }

    async def get(self, agent_id: str, key: str) -> Optional[Dict[str, Any]]:
        return await asyncio.to_thread(self._get_sync, agent_id, key)

    def _delete_sync(self, agent_id: str, key: str) -> bool:
        conn = self._connect()
        try:
            cur = conn.execute(
                "DELETE FROM mesh_memory WHERE agent_id = ? AND key = ?",
                (agent_id, key),
            )
            conn.commit()
            return cur.rowcount > 0
        finally:
            if not self._is_memory:
                conn.close()

    async def delete(self, agent_id: str, key: str) -> bool:
        return await asyncio.to_thread(self._delete_sync, agent_id, key)

    def _delete_expired_sync(self, now_ts: int) -> int:
        conn = self._connect()
        try:
            cur = conn.execute(
                "DELETE FROM mesh_memory WHERE expiry IS NOT NULL AND expiry <= ?",
                (now_ts,),
            )
            conn.commit()
            return cur.rowcount
        finally:
            if not self._is_memory:
                conn.close()

    async def delete_expired(self, now_ts: int) -> int:
        return await asyncio.to_thread(self._delete_expired_sync, now_ts)
