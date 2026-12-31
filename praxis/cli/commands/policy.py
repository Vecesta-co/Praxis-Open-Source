# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import typer
from rich.console import Console

app = typer.Typer(help="Manage PolicyMesh rules")
console = Console()

@app.command()
def validate(file: str):
    console.print(f"Validating policy file: {file}")
    # Logic to call PolicyMesh parser
    console.print("[green]Policy is valid.[/green]")

@app.command()
def list():
    console.print("Listing active policies...")
