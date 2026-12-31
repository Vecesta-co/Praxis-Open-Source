# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

from pathlib import Path
from typing import Optional
import typer
from rich.console import Console
from ...core.ledger import AuditLedger

app = typer.Typer(help="Verify AuditLedger hash-chain integrity")
console = Console()


@app.callback(invoke_without_command=True)
def main(
    db: str = typer.Option("praxis_audit.db", "--db", help="Path to AuditLedger SQLite database"),
    chain_id: str = typer.Option("default", "--chain-id", help="Chain ID to verify"),
    expected_head: Optional[str] = typer.Option(None, "--expected-head", help="Pinned head hash to verify against"),
    public_key: Optional[str] = typer.Option(None, "--public-key", help="Trusted Ed25519 public key (base64)"),
):
    db_path = Path(db)
    if not db_path.exists():
        console.print(f"[red]Audit database not found: {db_path}[/red]")
        raise typer.Exit(code=1)

    console.print(f"[bold blue]Verifying AuditLedger ({db_path}, chain={chain_id})...[/bold blue]")
    ledger = AuditLedger(db_path=db_path, enable_signing=False)
    result = ledger.verify(
        chain_id=chain_id,
        expected_head_hash=expected_head,
        trusted_public_key_b64=public_key,
    )

    if result.valid:
        console.print(
            f"[green]VERIFIED: {result.entries_checked} entries checked, 0 errors. "
            f"Head hash: {result.head_hash or 'EMPTY'}[/green]"
        )
    else:
        console.print(
            f"[red]VERIFICATION FAILED: {result.entries_checked} entries checked, "
            f"{len(result.errors)} error(s).[/red]"
        )
        for err in result.errors:
            console.print(f"  [red]- {err}[/red]")
        raise typer.Exit(code=1)
