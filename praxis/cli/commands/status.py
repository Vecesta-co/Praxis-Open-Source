# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

from pathlib import Path
import httpx
import typer
from rich.console import Console
from rich.table import Table

app = typer.Typer(help="Check live PRAXIS service health")
console = Console()


def _probe(url: str) -> str:
    try:
        resp = httpx.get(url, timeout=1.5)
        if resp.status_code == 200:
            return "[green]ONLINE[/green]"
        return f"[yellow]HTTP {resp.status_code}[/yellow]"
    except Exception:
        return "[red]OFFLINE[/red]"


@app.callback(invoke_without_command=True)
def main(
    audit_db: str = typer.Option("praxis_audit.db", "--db", help="Local AuditLedger database path"),
):
    table = Table(title="PRAXIS System Status (Live Probe)")
    table.add_column("Service", style="cyan")
    table.add_column("Status")
    table.add_column("Endpoint / Path", style="magenta")

    table.add_row("Gateway", _probe("http://localhost:8080/health"), "http://localhost:8080/health")
    table.add_row("HumanGate", _probe("http://localhost:8081/health"), "http://localhost:8081/health")
    table.add_row("Observatory", _probe("http://localhost:8082/health"), "http://localhost:8082/health")

    db_path = Path(audit_db)
    ledger_state = "[green]PRESENT[/green]" if db_path.exists() else "[yellow]NOT INITIALIZED[/yellow]"
    table.add_row("AuditLedger (SQLite)", ledger_state, str(db_path))

    console.print(table)
