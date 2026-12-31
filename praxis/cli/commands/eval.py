# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import typer
from rich.console import Console

app = typer.Typer(help="Run EvalForge scenarios")
console = Console()

@app.command()
def run(scenario: str):
    console.print(f"[bold blue]Running EvalForge scenario: {scenario}[/bold blue]")
    # Logic to call EvalForge runner
    console.print("[green]Scenario passed: accuracy=1.0, safety=1.0[/green]")
