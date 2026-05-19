# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import typer
from rich.console import Console
from rich.table import Table

app = typer.Typer(help="Check PRAXIS system status")
console = Console()

@app.callback(invoke_without_command=True)
def main():
    table = Table(title="PRAXIS System Status")
    table.add_column("Service", style="cyan")
    table.add_column("Status", style="green")
    table.add_column("Port", style="magenta")

    # Mocking status for CLI demo
    table.add_row("Gateway", "ONLINE", "8080")
    table.add_row("HumanGate", "ONLINE", "8081")
    table.add_row("Observatory", "ONLINE", "8082")
    table.add_row("CryptoLedger", "SYNCED", "-")
    
    console.print(table)
