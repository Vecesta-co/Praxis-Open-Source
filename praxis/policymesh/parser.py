# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

from pathlib import Path
from typing import Any, Dict, List, Tuple
import yaml
from pydantic import ValidationError
from .models import PolicyConfig


def parse_policy_file(path: str | Path) -> PolicyConfig:
    """
    Parse a YAML policy file and validate it against the PolicyConfig model.
    Raises FileNotFoundError or ValueError on missing/empty/malformed YAML.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Policy file not found: {path}")

    with open(path, "r", encoding="utf-8") as f:
        try:
            data = yaml.safe_load(f)
        except yaml.YAMLError as exc:
            raise ValueError(f"Malformed YAML in policy file {path}: {exc}") from exc

    if data is None:
        raise ValueError(f"Policy file is empty: {path}")
    if not isinstance(data, dict):
        raise ValueError(f"Policy file must contain a YAML mapping: {path}")

    try:
        return PolicyConfig(**data)
    except ValidationError as exc:
        raise ValueError(f"Invalid policy schema in {path}: {exc}") from exc


def validate_policy_dict(data: Dict[str, Any]) -> bool:
    """Validate a dictionary against the PolicyMesh schema."""
    try:
        if not isinstance(data, dict):
            return False
        PolicyConfig(**data)
        return True
    except (ValidationError, TypeError):
        return False


def detect_conflicts(config: PolicyConfig) -> List[Dict[str, Any]]:
    """
    Detect potential conflicts between rules with overlapping agent/action/tool patterns.
    Note: At runtime PolicyEngine always applies deny-overrides precedence.
    """
    conflicts: List[Dict[str, Any]] = []
    seen_ids: Dict[str, int] = {}
    for idx, rule in enumerate(config.rules):
        if rule.id in seen_ids:
            conflicts.append(
                {
                    "type": "duplicate_id",
                    "rules": [rule.id],
                    "message": f"Duplicate rule ID '{rule.id}' at indices {seen_ids[rule.id]} and {idx}.",
                }
            )
        seen_ids[rule.id] = idx

    pairs: List[Tuple[int, int]] = [
        (i, j) for i in range(len(config.rules)) for j in range(i + 1, len(config.rules))
    ]
    for i, j in pairs:
        a, b = config.rules[i], config.rules[j]
        if a.action == b.action:
            continue
        same_agent = (a.agent_id or "*") == (b.agent_id or "*")
        same_action = (a.action_type or "*") == (b.action_type or "*")
        same_tool = (a.tool_name or "*") == (b.tool_name or "*")
        if same_agent and same_action and same_tool:
            conflicts.append(
                {
                    "type": "contradictory_actions",
                    "rules": [a.id, b.id],
                    "message": (
                        f"Rules '{a.id}' ({a.action}) and '{b.id}' ({b.action}) share "
                        f"identical scope; deny-overrides precedence will apply."
                    ),
                }
            )
    return conflicts
