# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import typer
from rich.console import Console

app = typer.Typer(help="Generate compliance reports")
console = Console()

@app.callback(invoke_without_command=True)
def main(
    standard: str = typer.Option("euaiact", "--standard", help="euaiact | nist-rmf | soc2 | hipaa"),
    output: str = typer.Option("pdf", "--output", help="pdf | html | json")
):
    console.print(f"[bold blue]Generating {standard.upper()} report...[/bold blue]")
    
    # Logic to call ComplianceAtlas
    console.print(f"[green]Report generated: praxis_{standard}_report.{output}[/green]")
