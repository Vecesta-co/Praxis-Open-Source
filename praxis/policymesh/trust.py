# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import time
import sqlite3
from pathlib import Path
from typing import Optional

class TrustScorer:
    def __init__(self, db_path: str | Path = "trust.db", default_score: float = 0.5):
        self.db_path = Path(db_path)
        self.default_score = max(0.0, min(1.0, default_score))
        self._init_db()
        self.decay_factor = 0.99
        self.decay_interval = 3600

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS trust_scores (
                    agent_id TEXT PRIMARY KEY,
                    score REAL NOT NULL,
                    last_updated INTEGER NOT NULL
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS trust_history (
                    agent_id TEXT NOT NULL,
                    score REAL NOT NULL,
                    event TEXT NOT NULL,
                    risk_multiplier REAL NOT NULL,
                    timestamp INTEGER NOT NULL
                )
            """)

    def get_score(self, agent_id: str) -> float:
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT score, last_updated FROM trust_scores WHERE agent_id = ?",
                (agent_id,)
            ).fetchone()
            if not row:
                return self.default_score
            score, last_updated = row
            now = int(time.time())
            intervals = (now - last_updated) // self.decay_interval
            if intervals > 0:
                score = score * (self.decay_factor ** intervals)
                self._update_score(agent_id, score, "decay", 1.0)
            return max(0.0, min(1.0, score))

    def record_event(self, agent_id: str, event_type: str, risk_level: str = "MEDIUM"):
        # Fix for Flaw 6: Weighted impact based on risk level
        risk_multipliers = {
            "LOW": 0.5,
            "MEDIUM": 1.0,
            "HIGH": 2.0,
            "CRITICAL": 5.0
        }
        multiplier = risk_multipliers.get(risk_level, 1.0)

        deltas = {
            "human_approval": 0.05,
            "tool_success": 0.01,
            "session_complete": 0.02,
            "policy_violation": -0.20,
            "timeout": -0.05,
            "tool_error": -0.03,
            "human_rejection": -0.15
        }
        
        base_delta = deltas.get(event_type, 0.0)
        actual_delta = base_delta * multiplier
        
        current = self.get_score(agent_id)
        new_score = max(0.0, min(1.0, current + actual_delta))
        self._update_score(agent_id, new_score, event_type, multiplier)

    def _update_score(self, agent_id: str, score: float, event: str, multiplier: float):
        now = int(time.time())
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO trust_scores (agent_id, score, last_updated) VALUES (?, ?, ?)",
                (agent_id, score, now)
            )
            conn.execute(
                "INSERT INTO trust_history (agent_id, score, event, risk_multiplier, timestamp) VALUES (?, ?, ?, ?, ?)",
                (agent_id, score, event, multiplier, now)
            )
