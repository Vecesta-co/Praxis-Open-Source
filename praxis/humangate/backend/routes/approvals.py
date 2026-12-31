# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

"""
Unified alias for the authenticated, expiration-enforced HumanGate router.

Previously this module contained duplicate unauthenticated approve/deny routes
that lacked X-Reviewer-Token verification, expiration enforcement, and atomic
conditional SQL updates. Re-exporting checkpoints.router guarantees consistent
authorization regardless of which module is imported.
"""

from .checkpoints import router

__all__ = ["router"]
