# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import json
from pathlib import Path
import typer
import yaml
from rich.console import Console

app = typer.Typer(help="Validate and inspect EvalForge scenarios")
console = Console()


@app.command()
def validate(scenario: str):
    """Validate an EvalForge YAML scenario file."""
    path = Path(scenario)
    if not path.exists():
        console.print(f"[red]Scenario file not found: {path}[/red]")
        raise typer.Exit(code=1)
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        console.print(f"[red]Malformed YAML: {exc}[/red]")
        raise typer.Exit(code=1)
    if not isinstance(data, dict) or not data.get("steps"):
        console.print("[red]Scenario must be a YAML mapping containing a non-empty 'steps' list.[/red]")
        raise typer.Exit(code=1)
    console.print(
        json.dumps(
            {
                "valid": True,
                "name": data.get("name", path.stem),
                "steps": len(data.get("steps", [])),
                "assertions": len(data.get("assertions", [])),
            },
            indent=2,
        )
    )
