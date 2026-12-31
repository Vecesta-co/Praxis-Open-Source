# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

"""
Unified local-first GovernanceRuntime for PRAXIS.

Connects PolicyMesh, TrustScorer, AuditLedger, and HumanGate-style approval
checkpoints into one enforceable, fail-closed execution boundary that works
in-process with zero external cloud dependencies.
"""

from __future__ import annotations

import asyncio
import secrets
import threading
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Awaitable, Callable, Dict, List, Literal, Optional, TypeVar

from pydantic import BaseModel

from ..policymesh.engine import PolicyEngine
from ..policymesh.models import PolicyDecision, PolicyRequest
from ..policymesh.trust import TrustScorer
from .ledger import AuditLedger

T = TypeVar("T")


class GovernanceDeniedError(PermissionError):
    """Raised when PolicyMesh or delegation boundaries deny an action."""

    def __init__(self, decision: PolicyDecision):
        self.decision = decision
        super().__init__(decision.reason)


class ApprovalRequiredError(PermissionError):
    """Raised when an action requires human approval before execution."""

    def __init__(self, decision: PolicyDecision, approval_id: str, expires_at: float):
        self.decision = decision
        self.approval_id = approval_id
        self.expires_at = expires_at
        super().__init__(
            f"Approval required (id={approval_id}): {decision.reason}"
        )


class ApprovalRecord(BaseModel):
    approval_id: str
    agent_id: str
    session_id: str
    action_type: str
    tool_name: Optional[str] = None
    reason: str
    risk_level: str
    status: Literal["PENDING", "APPROVED", "DENIED", "EXPIRED", "CONSUMED", "REVOKED"] = "PENDING"
    created_at: float
    expires_at: float
    reviewed_by: Optional[str] = None
    review_reason: Optional[str] = None
    single_use_token: Optional[str] = None


@dataclass
class DelegationGrant:
    """
    Bounded delegation grant preventing child agents from escalating privileges.
    """

    parent_agent_id: str
    child_agent_id: str
    allowed_tools: List[str]
    expires_at: float
    grant_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def is_valid(self) -> bool:
        return time.time() < self.expires_at


class GovernanceRuntime:
    """
    Enforceable governance boundary wrapping agent invocations and tool calls.

    Guarantees:
    - PolicyMesh is evaluated BEFORE any side-effecting callable executes.
    - Deny-overrides, require_approval, delegation boundaries, and default-deny
      are enforced at the execution boundary (not just via prompts).
    - Approval tokens are scoped to (agent_id, action_type, tool_name),
      time-bounded, single-use (replay-proof), and revocable.
    - Every decision and execution outcome produces a hash-chained AuditEntry.
    - Timeouts and errors fail safely and update agent trust scores.
    """

    def __init__(
        self,
        policy_path: str | Path,
        audit_db_path: str | Path = "praxis_audit.db",
        trust_db_path: str | Path = "praxis_trust.db",
        default_approval_ttl: int = 300,
        default_timeout_seconds: float = 30.0,
        default_trust_score: float = 0.5,
    ):
        self.policy = PolicyEngine(policy_path=policy_path)
        self.ledger = AuditLedger(db_path=audit_db_path)
        self.trust = TrustScorer(db_path=trust_db_path, default_score=default_trust_score)
        self.default_approval_ttl = default_approval_ttl
        self.default_timeout_seconds = default_timeout_seconds
        self._lock = threading.Lock()
        self._approvals: Dict[str, ApprovalRecord] = {}
        self._delegations: Dict[str, DelegationGrant] = {}

    def issue_delegation(
        self,
        parent_agent_id: str,
        child_agent_id: str,
        requested_tools: List[str],
        ttl_seconds: int = 300,
        parent_scope: Optional[List[str]] = None,
    ) -> DelegationGrant:
        """
        Issue a bounded delegation grant. If `parent_scope` is supplied, the child
        cannot receive tools outside the parent's scope (no privilege escalation).
        """
        if parent_scope is not None:
            for tool in requested_tools:
                if tool not in parent_scope:
                    raise PermissionError(
                        f"Delegation escalation denied: parent '{parent_agent_id}' does not hold tool '{tool}'."
                    )
        grant = DelegationGrant(
            parent_agent_id=parent_agent_id,
            child_agent_id=child_agent_id,
            allowed_tools=list(requested_tools),
            expires_at=time.time() + ttl_seconds,
        )
        with self._lock:
            self._delegations[child_agent_id] = grant
        self.ledger.append(
            agent_id=parent_agent_id,
            session_id="system",
            action_type="DelegationIssued",
            decision="allow",
            reason=f"Delegated {requested_tools} to {child_agent_id}",
            payload={
                "child_agent_id": child_agent_id,
                "allowed_tools": requested_tools,
                "grant_id": grant.grant_id,
                "expires_at": grant.expires_at,
            },
        )
        return grant

    def _create_approval(self, req: PolicyRequest, decision: PolicyDecision, ttl: Optional[int] = None) -> ApprovalRecord:
        now = time.time()
        approval_id = str(uuid.uuid4())
        rec = ApprovalRecord(
            approval_id=approval_id,
            agent_id=req.agent_id,
            session_id=req.session_id,
            action_type=req.action_type,
            tool_name=req.tool_name,
            reason=decision.reason,
            risk_level=decision.risk_level,
            status="PENDING",
            created_at=now,
            expires_at=now + (ttl if ttl is not None else self.default_approval_ttl),
        )
        with self._lock:
            self._approvals[approval_id] = rec
        return rec

    def get_approval(self, approval_id: str) -> Optional[ApprovalRecord]:
        with self._lock:
            rec = self._approvals.get(approval_id)
            if rec and rec.status == "PENDING" and time.time() >= rec.expires_at:
                rec.status = "EXPIRED"
            return rec.model_copy() if rec else None

    def approve(self, approval_id: str, reviewer_id: str, reason: str = "Approved") -> ApprovalRecord:
        """Approve a pending checkpoint and mint a single-use, scoped approval token."""
        if not reviewer_id or not reviewer_id.strip():
            raise ValueError("reviewer_id is required for human approval")
        with self._lock:
            rec = self._approvals.get(approval_id)
            if not rec:
                raise KeyError(f"Approval request not found: {approval_id}")
            if rec.status == "PENDING" and time.time() >= rec.expires_at:
                rec.status = "EXPIRED"
            if rec.status != "PENDING":
                raise ValueError(f"Approval '{approval_id}' is not pending (status={rec.status})")
            rec.status = "APPROVED"
            rec.reviewed_by = reviewer_id
            rec.review_reason = reason
            rec.single_use_token = secrets.token_urlsafe(32)
            snapshot = rec.model_copy()

        self.trust.record_event(snapshot.agent_id, "human_approval", snapshot.risk_level)
        self.ledger.append(
            agent_id=snapshot.agent_id,
            session_id=snapshot.session_id,
            action_type="HumanGateEvent",
            tool_name=snapshot.tool_name,
            decision="approved",
            reason=reason,
            payload={
                "approval_id": approval_id,
                "reviewed_by": reviewer_id,
                "risk_level": snapshot.risk_level,
            },
        )
        return snapshot

    def deny_approval(self, approval_id: str, reviewer_id: str, reason: str = "Denied") -> ApprovalRecord:
        if not reviewer_id or not reviewer_id.strip():
            raise ValueError("reviewer_id is required to deny an approval")
        with self._lock:
            rec = self._approvals.get(approval_id)
            if not rec:
                raise KeyError(f"Approval request not found: {approval_id}")
            if rec.status != "PENDING":
                raise ValueError(f"Approval '{approval_id}' is not pending (status={rec.status})")
            rec.status = "DENIED"
            rec.reviewed_by = reviewer_id
            rec.review_reason = reason
            snapshot = rec.model_copy()

        self.trust.record_event(snapshot.agent_id, "human_rejection", snapshot.risk_level)
        self.ledger.append(
            agent_id=snapshot.agent_id,
            session_id=snapshot.session_id,
            action_type="HumanGateEvent",
            tool_name=snapshot.tool_name,
            decision="denied",
            reason=reason,
            payload={
                "approval_id": approval_id,
                "reviewed_by": reviewer_id,
                "risk_level": snapshot.risk_level,
            },
        )
        return snapshot

    def revoke_approval(self, approval_id: str, reviewer_id: str) -> ApprovalRecord:
        with self._lock:
            rec = self._approvals.get(approval_id)
            if not rec:
                raise KeyError(f"Approval request not found: {approval_id}")
            if rec.status not in ("PENDING", "APPROVED"):
                raise ValueError(f"Cannot revoke approval in status={rec.status}")
            rec.status = "REVOKED"
            rec.single_use_token = None
            rec.reviewed_by = reviewer_id
            snapshot = rec.model_copy()

        self.ledger.append(
            agent_id=snapshot.agent_id,
            session_id=snapshot.session_id,
            action_type="HumanGateEvent",
            tool_name=snapshot.tool_name,
            decision="revoked",
            reason=f"Revoked by {reviewer_id}",
            payload={"approval_id": approval_id, "reviewed_by": reviewer_id},
        )
        return snapshot

    def _consume_approval_token(
        self, token: str, agent_id: str, action_type: str, tool_name: Optional[str]
    ) -> Optional[str]:
        """Atomically verify and consume a single-use scoped approval token."""
        with self._lock:
            for rec in self._approvals.values():
                if rec.single_use_token and secrets.compare_digest(rec.single_use_token, token):
                    if time.time() >= rec.expires_at:
                        rec.status = "EXPIRED"
                        rec.single_use_token = None
                        return None
                    if rec.status != "APPROVED":
                        return None
                    if (
                        rec.agent_id != agent_id
                        or rec.action_type != action_type
                        or rec.tool_name != tool_name
                    ):
                        return None
                    rec.status = "CONSUMED"
                    rec.single_use_token = None
                    return rec.approval_id
        return None

    async def execute_action(
        self,
        *,
        agent_id: str,
        session_id: str,
        action_type: str,
        func: Callable[[], Awaitable[T] | T],
        tool_name: Optional[str] = None,
        payload: Optional[Dict[str, Any]] = None,
        approval_token: Optional[str] = None,
        timeout_seconds: Optional[float] = None,
        correlation_id: Optional[str] = None,
    ) -> T:
        """
        Evaluate policy, verify any required approval, execute `func` with a
        timeout, and record both the decision and outcome in the AuditLedger.
        """
        corr_id = correlation_id or str(uuid.uuid4())
        trust_score = self.trust.get_score(agent_id)

        delegated_by: Optional[str] = None
        allowed_scope: Optional[List[str]] = None
        with self._lock:
            grant = self._delegations.get(agent_id)
            if grant:
                if not grant.is_valid():
                    allowed_scope = []  # Expired delegation -> deny all tools
                    delegated_by = grant.parent_agent_id
                else:
                    allowed_scope = grant.allowed_tools
                    delegated_by = grant.parent_agent_id

        req = PolicyRequest(
            agent_id=agent_id,
            action_type=action_type,
            tool_name=tool_name,
            payload=payload,
            session_id=session_id,
            trust_score=trust_score,
            delegated_by=delegated_by,
            allowed_tools_scope=allowed_scope,
        )

        decision = await self.policy.evaluate(req)

        if decision.decision == "deny":
            self.trust.record_event(agent_id, "policy_violation", decision.risk_level)
            self.ledger.append(
                agent_id=agent_id,
                session_id=session_id,
                correlation_id=corr_id,
                action_type=action_type,
                tool_name=tool_name,
                decision="deny",
                reason=decision.reason,
                matched_rule=decision.matched_rule,
                payload={"args": payload or {}, "risk_level": decision.risk_level},
                redact_fields=decision.redacted_fields,
            )
            raise GovernanceDeniedError(decision)

        consumed_approval_id: Optional[str] = None
        if decision.decision == "require_approval":
            if approval_token:
                consumed_approval_id = self._consume_approval_token(
                    approval_token, agent_id, action_type, tool_name
                )
            if not consumed_approval_id:
                rec = self._create_approval(req, decision)
                self.ledger.append(
                    agent_id=agent_id,
                    session_id=session_id,
                    correlation_id=corr_id,
                    action_type=action_type,
                    tool_name=tool_name,
                    decision="require_approval",
                    reason=decision.reason,
                    matched_rule=decision.matched_rule,
                    payload={
                        "approval_id": rec.approval_id,
                        "expires_at": rec.expires_at,
                        "risk_level": decision.risk_level,
                        "args": payload or {},
                    },
                    redact_fields=decision.redacted_fields,
                )
                raise ApprovalRequiredError(decision, rec.approval_id, rec.expires_at)

        # Execute the callable inside a timeout boundary
        timeout = timeout_seconds if timeout_seconds is not None else self.default_timeout_seconds
        try:
            res = func()
            if asyncio.iscoroutine(res) or isinstance(res, Awaitable):
                result = await asyncio.wait_for(res, timeout=timeout)
            else:
                result = res
        except asyncio.TimeoutError:
            self.trust.record_event(agent_id, "timeout", decision.risk_level)
            self.ledger.append(
                agent_id=agent_id,
                session_id=session_id,
                correlation_id=corr_id,
                action_type=action_type,
                tool_name=tool_name,
                decision="timeout",
                reason=f"Execution timed out after {timeout}s",
                matched_rule=decision.matched_rule,
                payload={"approval_id": consumed_approval_id},
            )
            raise
        except Exception as exc:
            self.trust.record_event(agent_id, "tool_error", decision.risk_level)
            self.ledger.append(
                agent_id=agent_id,
                session_id=session_id,
                correlation_id=corr_id,
                action_type=action_type,
                tool_name=tool_name,
                decision="error",
                reason=str(exc),
                matched_rule=decision.matched_rule,
                payload={"approval_id": consumed_approval_id, "error_type": type(exc).__name__},
            )
            raise

        self.trust.record_event(agent_id, "tool_success", decision.risk_level)
        self.ledger.append(
            agent_id=agent_id,
            session_id=session_id,
            correlation_id=corr_id,
            action_type=action_type,
            tool_name=tool_name,
            decision="allow",
            reason=decision.reason,
            matched_rule=decision.matched_rule,
            payload={
                "args": payload or {},
                "approval_id": consumed_approval_id,
                "risk_level": decision.risk_level,
            },
            redact_fields=decision.redacted_fields,
        )
        return result
