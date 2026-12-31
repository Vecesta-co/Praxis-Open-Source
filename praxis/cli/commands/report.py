# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

from pathlib import Path
import typer
from rich.console import Console
from ...compliance_atlas.reporter import ComplianceReporter
from ...core.ledger import AuditLedger
from ...policymesh.parser import parse_policy_file

app = typer.Typer(help="Generate compliance evidence reports from real AuditLedger data")
console = Console()


@app.callback(invoke_without_command=True)
def main(
    standard: str = typer.Option("euaiact", "--standard", help="Supported automated standard: euaiact"),
    output_format: str = typer.Option("json", "--format", help="json | html"),
    policy: str = typer.Option(..., "--policy", help="Path to PolicyMesh YAML file"),
    db: str = typer.Option("praxis_audit.db", "--db", help="Path to AuditLedger SQLite database"),
    out: str = typer.Option("", "--out", help="Output file path"),
):
    if output_format not in ("json", "html"):
        console.print(f"[red]Unsupported format '{output_format}'. Use 'json' or 'html'.[/red]")
        raise typer.Exit(code=1)

    try:
        policy_cfg = parse_policy_file(policy).model_dump()
    except (FileNotFoundError, ValueError) as exc:
        console.print(f"[red]Policy error: {exc}[/red]")
        raise typer.Exit(code=1)

    db_path = Path(db)
    if not db_path.exists():
        console.print(f"[red]Audit database not found: {db_path}[/red]")
        raise typer.Exit(code=1)

    ledger = AuditLedger(db_path=db_path, enable_signing=False)
    verification = ledger.verify()
    entries = [e.model_dump() for e in ledger.get_entries(limit=100_000)]

    reporter = ComplianceReporter()
    out_path = Path(out) if out else Path(f"praxis_{standard}_report.{output_format}")

    try:
        if output_format == "json":
            data = reporter.build_report(standard, entries, policy_cfg, ledger_valid=verification.valid)
            reporter.save_json(data, out_path)
        else:
            html = reporter.generate_html(standard, entries, policy_cfg, ledger_valid=verification.valid)
            reporter.save_html(html, out_path)
    except ValueError as exc:
        console.print(f"[red]{exc}[/red]")
        raise typer.Exit(code=1)

    console.print(f"[green]Compliance report written to {out_path} (ledger_valid={verification.valid})[/green]")
