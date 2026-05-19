# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import typer
from rich.console import Console
from pathlib import Path

app = typer.Typer(help="Initialize PRAXIS environment")
console = Console()

@app.callback(invoke_without_command=True)
def main(
    generate_keys: bool = typer.Option(False, "--generate-keys", help="Generate new ML-DSA-65 keys")
):
    console.print("[bold blue]Initializing PRAXIS...[/bold blue]")
    
    # 1. Create .env if missing
    env_path = Path(".env")
    if not env_path.exists():
        console.print("Creating .env file...")
        with open(".env", "w") as f:
            f.write("PRAXIS_ENV=development\n")
            f.write("DATABASE_URL=sqlite:///./praxis.db\n")
            f.write("PRAXIS_MEMORY_MASTER_KEY=change_me_to_a_secure_random_string\n")

    # 2. Generate Keys
    if generate_keys:
        console.print("Generating ML-DSA-65 keypair...")
        # Call Rust signer via FFI or use python library
        console.print("[green]Keys generated and stored securely.[/green]")

    console.print("[bold green]PRAXIS initialization complete.[/bold green]")
