# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import typer
import subprocess
from rich.console import Console

app = typer.Typer(help="Start PRAXIS services")
console = Console()

@app.callback(invoke_without_command=True)
def main():
    console.print("[bold blue]Starting all PRAXIS services via Docker Compose...[/bold blue]")
    try:
        subprocess.run(["docker-compose", "up", "-d"], check=True)
        console.print("[green]Services started successfully.[/green]")
    except Exception as e:
        console.print(f"[red]Error starting services: {e}[/red]")
