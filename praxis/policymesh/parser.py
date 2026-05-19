# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import yaml
from pathlib import Path
from typing import Dict, Any
from .models import PolicyConfig

def parse_policy_file(path: str | Path) -> PolicyConfig:
    """
    Parses a YAML policy file and validates it against the PolicyConfig model.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Policy file not found: {path}")
        
    with open(path, "r") as f:
        data = yaml.safe_load(f)
        
    return PolicyConfig(**data)

def validate_policy_dict(data: Dict[str, Any]) -> bool:
    """
    Validates a dictionary against the PolicyMesh schema.
    """
    try:
        PolicyConfig(**data)
        return True
    except Exception:
        return False
