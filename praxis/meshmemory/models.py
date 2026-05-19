# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

from pydantic import BaseModel
from typing import Optional, List, Any, Dict

class MemoryEntry(BaseModel):
    id: Optional[str] = None
    agent_id: str
    key: str
    value: Any
    expiry: Optional[int] = None
    scope: str = "private"
    allowed_readers: List[str] = []
