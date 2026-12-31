# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import asyncio
import json
import typer
from rich.console import Console
from rich.table import Table
from ...policymesh.engine import PolicyEngine
from ...policymesh.models import PolicyRequest
from ...policymesh.parser import detect_conflicts, parse_policy_file

app = typer.Typer(help="Validate, inspect, and simulate PolicyMesh rules")
console = Console()


@app.command()
def validate(file: str):
    """Validate a PolicyMesh YAML file and report conflicts."""
    try:
        cfg = parse_policy_file(file)
    except (FileNotFoundError, ValueError) as exc:
        console.print(f"[red]Policy invalid: {exc}[/red]")
        raise typer.Exit(code=1)

    console.print(
        f"[green]Policy valid:[/green] version={cfg.version}, "
        f"rules={len(cfg.rules)}, global_rate_limit={cfg.global_rate_limit}"
    )
    conflicts = detect_conflicts(cfg)
    if conflicts:
        console.print(f"[yellow]Warnings ({len(conflicts)} potential conflicts):[/yellow]")
        for c in conflicts:
            console.print(f"  [yellow]- {c['message']}[/yellow]")


@app.command("list")
def list_rules(file: str):
    """List rules defined in a PolicyMesh YAML file."""
    try:
        cfg = parse_policy_file(file)
    except (FileNotFoundError, ValueError) as exc:
        console.print(f"[red]Error: {exc}[/red]")
        raise typer.Exit(code=1)

    table = Table(title=f"PolicyMesh Rules ({file})")
    table.add_column("ID", style="cyan")
    table.add_column("Action")
    table.add_column("Agent Pattern")
    table.add_column("Tool Pattern")
    table.add_column("Min Trust")
    for r in cfg.rules:
        table.add_row(
            r.id,
            r.action,
            r.agent_id or "*",
            r.tool_name or "*",
            str(r.min_trust) if r.min_trust is not None else "-",
        )
    console.print(table)


@app.command()
def simulate(
    file: str,
    agent_id: str = typer.Option(..., "--agent-id", help="Namespaced agent ID (e.g. org/env/agent)"),
    action_type: str = typer.Option("ToolCall", "--action-type"),
    tool_name: str = typer.Option("", "--tool"),
    trust_score: float = typer.Option(0.5, "--trust"),
):
    """Dry-run a single action against a PolicyMesh YAML file."""
    engine = PolicyEngine(policy_path=file)
    req = PolicyRequest(
        agent_id=agent_id,
        action_type=action_type,
        tool_name=tool_name or None,
        session_id="cli-simulation",
        trust_score=trust_score,
    )
    decision = asyncio.run(engine.evaluate(req, count_rate_limit=False))
    console.print(json.dumps(decision.model_dump(), indent=2))
