# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import json
from pathlib import Path
from typing import Any, Dict, List, Optional
from jinja2 import Environment, FileSystemLoader, select_autoescape
from .standards.euaiact import EUAIActMapper


class ComplianceReporter:
    """Generates compliance evidence reports in JSON and escaped HTML formats."""

    def __init__(self, template_dir: str | Path = ""):
        self.template_dir = (
            Path(template_dir)
            if template_dir
            else Path(__file__).resolve().parent / "templates"
        )
        self.env = Environment(
            loader=FileSystemLoader(str(self.template_dir)),
            autoescape=select_autoescape(["html", "xml", "jinja2"]),
        )

    def build_report(
        self,
        standard: str,
        entries: List[Dict[str, Any]],
        policy_config: Dict[str, Any],
        ledger_valid: Optional[bool] = None,
    ) -> Dict[str, Any]:
        if standard.lower() == "euaiact":
            mapper = EUAIActMapper()
            items = [item.model_dump() for item in mapper.generate_report(entries, policy_config, ledger_valid=ledger_valid)]
            return {
                "standard": "EU AI Act (indicator mapping — not legal certification)",
                "ledger_verified": ledger_valid,
                "entries_analyzed": len(entries),
                "articles": items,
            }
        raise ValueError(f"Unsupported automated standard: '{standard}'. Supported: euaiact")

    def generate_html(
        self,
        standard: str,
        entries: List[Dict[str, Any]],
        policy_config: Dict[str, Any],
        ledger_valid: Optional[bool] = None,
    ) -> str:
        report = self.build_report(standard, entries, policy_config, ledger_valid=ledger_valid)
        template = self.env.get_template("euaiact_report.html.jinja2")
        return template.render(report=report)

    def save_json(self, data: Dict[str, Any], output_path: str | Path) -> Path:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(data, indent=2), encoding="utf-8")
        return out

    def save_html(self, html_content: str, output_path: str | Path) -> Path:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html_content, encoding="utf-8")
        return out
