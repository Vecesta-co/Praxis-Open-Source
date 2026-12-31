# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

"""
SQLite-backed, hash-chained, Ed25519-signed AuditLedger for the Python runtime.

Security note:
    This ledger provides **tamper-evident** audit logging using canonical JSON,
    SHA3-256 hash chaining, and optional Ed25519 signatures. It detects any
    modification, insertion, or deletion of historical entries when verified
    with `verify()`.

    It does NOT claim physical immutability against an attacker who holds
    both the SQLite database file and the Ed25519 signing private key and
    rewrites the entire chain from genesis. To mitigate that threat, anchor
    chain head hashes externally or verify against a pinned head hash.

    For post-quantum Dilithium3 / ML-DSA-65 signing, see the Rust
    `praxis/cryptoledger` crate.
"""

from __future__ import annotations

import base64
import hashlib
import json
import sqlite3
import threading
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)
from pydantic import BaseModel, Field

GENESIS_HASH = "0" * 64
SENSITIVE_KEYS = frozenset(
    {
        "password",
        "passwd",
        "secret",
        "api_key",
        "apikey",
        "token",
        "access_token",
        "refresh_token",
        "authorization",
        "private_key",
        "master_key",
        "ssn",
        "credit_card",
    }
)


def _canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def redact_sensitive(
    data: Optional[Dict[str, Any]],
    extra_fields: Optional[Sequence[str]] = None,
) -> Dict[str, Any]:
    """Recursively redact sensitive fields before writing to the audit ledger."""
    if not data:
        return {}
    blocklist = set(SENSITIVE_KEYS)
    if extra_fields:
        if isinstance(extra_fields, (str, bytes)):
            raise TypeError(
                "extra_fields must be a sequence of field names (e.g. ['custom_secret']), not a bare string"
            )
        blocklist.update(f.strip().lower() for f in extra_fields if isinstance(f, str) and f.strip())

    def _walk(value: Any) -> Any:
        if isinstance(value, dict):
            return {
                k: ("[REDACTED]" if str(k).strip().lower() in blocklist else _walk(v))
                for k, v in value.items()
            }
        if isinstance(value, (list, tuple)):
            return [_walk(v) for v in value]
        return value

    return _walk(data)


class AuditEntry(BaseModel):
    seq: int
    id: str
    chain_id: str
    timestamp: str
    agent_id: str
    session_id: str
    correlation_id: str
    action_type: str
    tool_name: Optional[str] = None
    decision: str
    reason: str = ""
    matched_rule: Optional[str] = None
    payload: Dict[str, Any] = Field(default_factory=dict)
    previous_hash: str
    entry_hash: str
    signature: Optional[str] = None
    public_key: Optional[str] = None


class VerificationResult(BaseModel):
    valid: bool
    entries_checked: int
    chain_id: str
    head_hash: Optional[str] = None
    errors: List[str] = Field(default_factory=list)


class AuditLedger:
    """Thread-safe, append-only SQLite hash-chained audit ledger."""

    def __init__(
        self,
        db_path: str | Path = "praxis_audit.db",
        signing_key: Optional[Ed25519PrivateKey] = None,
        enable_signing: bool = True,
    ):
        self.db_path = Path(db_path)
        self._lock = threading.Lock()
        self._signing_key: Optional[Ed25519PrivateKey] = None
        if enable_signing:
            self._signing_key = signing_key or Ed25519PrivateKey.generate()
        self._init_db()

    @property
    def public_key_b64(self) -> Optional[str]:
        if not self._signing_key:
            return None
        raw = self._signing_key.public_key().public_bytes_raw()
        return base64.b64encode(raw).decode("ascii")

    @contextmanager
    def _connect(self):
        conn = sqlite3.connect(str(self.db_path), timeout=30.0)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_db(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS audit_entries (
                    seq INTEGER PRIMARY KEY AUTOINCREMENT,
                    id TEXT UNIQUE NOT NULL,
                    chain_id TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    agent_id TEXT NOT NULL,
                    session_id TEXT NOT NULL,
                    correlation_id TEXT NOT NULL,
                    action_type TEXT NOT NULL,
                    tool_name TEXT,
                    decision TEXT NOT NULL,
                    reason TEXT NOT NULL,
                    matched_rule TEXT,
                    payload_json TEXT NOT NULL,
                    previous_hash TEXT NOT NULL,
                    entry_hash TEXT NOT NULL,
                    signature TEXT,
                    public_key TEXT
                )
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_audit_chain ON audit_entries (chain_id, seq)"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_audit_agent ON audit_entries (agent_id)"
            )
            # Best-effort DB-level append-only guard against accidental updates/deletes
            conn.execute(
                """
                CREATE TRIGGER IF NOT EXISTS prevent_audit_update
                BEFORE UPDATE ON audit_entries
                BEGIN
                    SELECT RAISE(ABORT, 'Audit entries are append-only');
                END;
                """
            )
            conn.execute(
                """
                CREATE TRIGGER IF NOT EXISTS prevent_audit_delete
                BEFORE DELETE ON audit_entries
                BEGIN
                    SELECT RAISE(ABORT, 'Audit entries are append-only');
                END;
                """
            )

    @staticmethod
    def _compute_hash(record: Dict[str, Any]) -> str:
        hashable = {
            "id": record["id"],
            "chain_id": record["chain_id"],
            "timestamp": record["timestamp"],
            "agent_id": record["agent_id"],
            "session_id": record["session_id"],
            "correlation_id": record["correlation_id"],
            "action_type": record["action_type"],
            "tool_name": record["tool_name"],
            "decision": record["decision"],
            "reason": record["reason"],
            "matched_rule": record["matched_rule"],
            "payload_json": record["payload_json"],
            "previous_hash": record["previous_hash"],
        }
        digest = hashlib.sha3_256(_canonical_json(hashable).encode("utf-8"))
        return digest.hexdigest()

    def append(
        self,
        *,
        agent_id: str,
        session_id: str,
        action_type: str,
        decision: str,
        reason: str = "",
        tool_name: Optional[str] = None,
        matched_rule: Optional[str] = None,
        payload: Optional[Dict[str, Any]] = None,
        redact_fields: Optional[Sequence[str]] = None,
        correlation_id: Optional[str] = None,
        chain_id: str = "default",
    ) -> AuditEntry:
        """Append a redacted, hash-chained, optionally signed entry."""
        safe_payload = redact_sensitive(payload, extra_fields=redact_fields)
        payload_json = _canonical_json(safe_payload)
        entry_id = str(uuid.uuid4())
        corr_id = correlation_id or str(uuid.uuid4())
        timestamp = datetime.now(timezone.utc).isoformat()

        with self._lock:
            with self._connect() as conn:
                row = conn.execute(
                    "SELECT entry_hash FROM audit_entries WHERE chain_id = ? ORDER BY seq DESC LIMIT 1",
                    (chain_id,),
                ).fetchone()
                previous_hash = row["entry_hash"] if row else GENESIS_HASH

                record: Dict[str, Any] = {
                    "id": entry_id,
                    "chain_id": chain_id,
                    "timestamp": timestamp,
                    "agent_id": agent_id,
                    "session_id": session_id,
                    "correlation_id": corr_id,
                    "action_type": action_type,
                    "tool_name": tool_name,
                    "decision": decision,
                    "reason": reason,
                    "matched_rule": matched_rule,
                    "payload_json": payload_json,
                    "previous_hash": previous_hash,
                }
                entry_hash = self._compute_hash(record)
                signature_b64: Optional[str] = None
                pub_b64: Optional[str] = None
                if self._signing_key is not None:
                    sig = self._signing_key.sign(entry_hash.encode("ascii"))
                    signature_b64 = base64.b64encode(sig).decode("ascii")
                    pub_b64 = self.public_key_b64

                cursor = conn.execute(
                    """
                    INSERT INTO audit_entries (
                        id, chain_id, timestamp, agent_id, session_id, correlation_id,
                        action_type, tool_name, decision, reason, matched_rule,
                        payload_json, previous_hash, entry_hash, signature, public_key
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        entry_id,
                        chain_id,
                        timestamp,
                        agent_id,
                        session_id,
                        corr_id,
                        action_type,
                        tool_name,
                        decision,
                        reason,
                        matched_rule,
                        payload_json,
                        previous_hash,
                        entry_hash,
                        signature_b64,
                        pub_b64,
                    ),
                )
                seq = int(cursor.lastrowid)

        return AuditEntry(
            seq=seq,
            id=entry_id,
            chain_id=chain_id,
            timestamp=timestamp,
            agent_id=agent_id,
            session_id=session_id,
            correlation_id=corr_id,
            action_type=action_type,
            tool_name=tool_name,
            decision=decision,
            reason=reason,
            matched_rule=matched_rule,
            payload=safe_payload,
            previous_hash=previous_hash,
            entry_hash=entry_hash,
            signature=signature_b64,
            public_key=pub_b64,
        )

    def get_entries(
        self,
        chain_id: str = "default",
        agent_id: Optional[str] = None,
        limit: int = 1000,
    ) -> List[AuditEntry]:
        query = "SELECT * FROM audit_entries WHERE chain_id = ?"
        params: List[Any] = [chain_id]
        if agent_id:
            query += " AND agent_id = ?"
            params.append(agent_id)
        query += " ORDER BY seq ASC LIMIT ?"
        params.append(limit)

        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()

        return [
            AuditEntry(
                seq=r["seq"],
                id=r["id"],
                chain_id=r["chain_id"],
                timestamp=r["timestamp"],
                agent_id=r["agent_id"],
                session_id=r["session_id"],
                correlation_id=r["correlation_id"],
                action_type=r["action_type"],
                tool_name=r["tool_name"],
                decision=r["decision"],
                reason=r["reason"],
                matched_rule=r["matched_rule"],
                payload=json.loads(r["payload_json"]),
                previous_hash=r["previous_hash"],
                entry_hash=r["entry_hash"],
                signature=r["signature"],
                public_key=r["public_key"],
            )
            for r in rows
        ]

    def verify(
        self,
        chain_id: str = "default",
        expected_head_hash: Optional[str] = None,
        trusted_public_key_b64: Optional[str] = None,
    ) -> VerificationResult:
        """
        Verify hash-chain linkage, SHA3-256 entry hashes, and Ed25519 signatures.
        """
        errors: List[str] = []
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM audit_entries WHERE chain_id = ? ORDER BY seq ASC",
                (chain_id,),
            ).fetchall()

        expected_prev = GENESIS_HASH
        head_hash: Optional[str] = None

        for idx, r in enumerate(rows):
            record = dict(r)
            if record["previous_hash"] != expected_prev:
                errors.append(
                    f"Entry #{idx} (id={record['id']}): previous_hash mismatch "
                    f"(expected {expected_prev[:12]}..., got {record['previous_hash'][:12]}...)"
                )

            recomputed = self._compute_hash(record)
            if recomputed != record["entry_hash"]:
                errors.append(
                    f"Entry #{idx} (id={record['id']}): entry_hash tampered "
                    f"(expected {recomputed[:12]}..., got {record['entry_hash'][:12]}...)"
                )

            sig_b64 = record.get("signature")
            pub_b64 = trusted_public_key_b64 or record.get("public_key")
            if sig_b64 and not pub_b64:
                errors.append(f"Entry #{idx} (id={record['id']}): signature present without public_key")
            elif sig_b64 and pub_b64:
                try:
                    pub = Ed25519PublicKey.from_public_bytes(base64.b64decode(pub_b64))
                    pub.verify(base64.b64decode(sig_b64), record["entry_hash"].encode("ascii"))
                except (InvalidSignature, ValueError):
                    errors.append(f"Entry #{idx} (id={record['id']}): invalid Ed25519 signature")
            elif trusted_public_key_b64 and not sig_b64:
                errors.append(f"Entry #{idx} (id={record['id']}): missing signature")

            expected_prev = record["entry_hash"]
            head_hash = record["entry_hash"]

        if expected_head_hash and head_hash != expected_head_hash:
            errors.append(
                f"Chain head hash mismatch (expected {expected_head_hash[:12]}..., "
                f"got {(head_hash or 'NONE')[:12]}...)"
            )

        return VerificationResult(
            valid=len(errors) == 0,
            entries_checked=len(rows),
            chain_id=chain_id,
            head_hash=head_hash,
            errors=errors,
        )

    def export_json(self, output_path: str | Path, chain_id: str = "default") -> Path:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        entries = [e.model_dump() for e in self.get_entries(chain_id=chain_id, limit=100_000)]
        verification = self.verify(chain_id=chain_id).model_dump()
        out.write_text(
            json.dumps({"chain_id": chain_id, "verification": verification, "entries": entries}, indent=2),
            encoding="utf-8",
        )
        return out

    def anchor_head(
        self,
        anchor_path: str | Path,
        chain_id: str = "default",
    ) -> Dict[str, Any]:
        """
        Persist the current chain head hash as an external signed receipt (JSONL).
        Store `anchor_path` separately from the SQLite database (ideally in WORM /
        object-locked storage or a separate host) to detect full DB rewrites.
        """
        ver = self.verify(chain_id=chain_id)
        if not ver.valid or not ver.head_hash:
            raise ValueError(
                f"Cannot anchor invalid or empty chain '{chain_id}' (errors={ver.errors})"
            )
        receipt: Dict[str, Any] = {
            "chain_id": chain_id,
            "entries_checked": ver.entries_checked,
            "head_hash": ver.head_hash,
            "anchored_at": datetime.now(timezone.utc).isoformat(),
            "public_key": self.public_key_b64,
            "signature": None,
        }
        if self._signing_key is not None:
            msg = f"{chain_id}:{ver.entries_checked}:{ver.head_hash}".encode("ascii")
            receipt["signature"] = base64.b64encode(self._signing_key.sign(msg)).decode("ascii")

        out = Path(anchor_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("a", encoding="utf-8") as fh:
            fh.write(_canonical_json(receipt) + "\n")
        return receipt

    def verify_against_anchor(
        self,
        anchor_path: str | Path,
        chain_id: str = "default",
        trusted_public_key_b64: Optional[str] = None,
    ) -> VerificationResult:
        """
        Verify the SQLite ledger against the latest externally pinned head-hash
        receipt stored in `anchor_path`. Detects full chain rewrites or truncation.
        """
        path = Path(anchor_path)
        if not path.exists():
            return VerificationResult(
                valid=False,
                entries_checked=0,
                chain_id=chain_id,
                errors=[f"Anchor file not found: {path}"],
            )
        matching = []
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            rec = json.loads(line)
            if rec.get("chain_id") == chain_id:
                matching.append(rec)
        if not matching:
            return VerificationResult(
                valid=False,
                entries_checked=0,
                chain_id=chain_id,
                errors=[f"No anchor receipts found for chain '{chain_id}' in {path}"],
            )

        latest = matching[-1]
        errors: List[str] = []
        pub_b64 = trusted_public_key_b64 or latest.get("public_key")
        sig_b64 = latest.get("signature")
        if sig_b64 and pub_b64:
            try:
                pub = Ed25519PublicKey.from_public_bytes(base64.b64decode(pub_b64))
                msg = f"{chain_id}:{latest['entries_checked']}:{latest['head_hash']}".encode("ascii")
                pub.verify(base64.b64decode(sig_b64), msg)
            except (InvalidSignature, ValueError, KeyError):
                errors.append("Anchor receipt signature verification failed")

        entries = self.get_entries(chain_id=chain_id, limit=100_000)
        anchored_count = int(latest.get("entries_checked", 0))
        anchored_hash = latest.get("head_hash")
        ver = self.verify(chain_id=chain_id, trusted_public_key_b64=trusted_public_key_b64)
        errors.extend(ver.errors)
        if len(entries) < anchored_count:
            errors.append(
                f"Chain truncated: expected at least {anchored_count} entries from anchor, found {len(entries)}"
            )
        elif anchored_count > 0 and entries[anchored_count - 1].entry_hash != anchored_hash:
            errors.append(
                f"Anchored entry #{anchored_count - 1} hash mismatch "
                f"(expected {anchored_hash[:12]}..., got {entries[anchored_count - 1].entry_hash[:12]}...)"
            )

        return VerificationResult(
            valid=len(errors) == 0,
            entries_checked=ver.entries_checked,
            chain_id=chain_id,
            head_hash=ver.head_hash,
            errors=errors,
        )
