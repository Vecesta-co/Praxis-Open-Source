# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

from typing import List, Optional
from pathlib import Path
from jinja2 import Environment, FileSystemLoader
from .standards.euaiact import EUAIActMapper

class ComplianceReporter:
    """
    Main interface for generating compliance reports.
    """
    
    def __init__(self, template_dir: str = "templates"):
        self.env = Environment(loader=FileSystemLoader(template_dir))
        self.euaiact_mapper = EUAIActMapper()

    def generate_html(self, standard: str, entries: List[dict], policy_config: dict) -> str:
        if standard == "euaiact":
            report_data = self.euaiact_mapper.generate_report(entries, policy_config)
            template = self.env.get_template("euaiact_report.html.jinja2")
            return template.render(report=report_data)
        else:
            raise ValueError(f"Standard {standard} not supported yet.")

    def save_pdf(self, html_content: str, output_path: str):
        # In a real implementation, use WeasyPrint
        # from weasyprint import HTML
        # HTML(string=html_content).write_pdf(output_path)
        with open(output_path, "w") as f:
            f.write(html_content) # Mocking PDF as HTML for now
