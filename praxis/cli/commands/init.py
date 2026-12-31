# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import base64
import secrets
from pathlib import Path
import typer
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from rich.console import Console

app = typer.Typer(help="Initialize local PRAXIS environment and keys")
console = Console()


@app.callback(invoke_without_command=True)
def main(
    generate_keys: bool = typer.Option(False, "--generate-keys", help="Generate Ed25519 audit signing keypair"),
    env_file: str = typer.Option(".env", "--env-file", help="Path to environment file to create if missing"),
    keys_dir: str = typer.Option("keys", "--keys-dir", help="Directory for generated keypair"),
):
    console.print("[bold blue]Initializing PRAXIS...[/bold blue]")

    env_path = Path(env_file)
    if not env_path.exists():
        master_key = secrets.token_hex(32)
        humangate_token = secrets.token_urlsafe(32)
        env_path.write_text(
            "\n".join(
                [
                    "PRAXIS_ENV=development",
                    "DATABASE_URL=sqlite+aiosqlite:///./humangate.db",
                    f"PRAXIS_MEMORY_MASTER_KEY={master_key}",
                    f"PRAXIS_HUMANGATE_TOKEN={humangate_token}",
                    "",
                ]
            ),
            encoding="utf-8",
        )
        console.print(f"[green]Created {env_path} with fresh random secrets.[/green]")
    else:
        console.print(f"[yellow]{env_path} already exists; leaving untouched.[/yellow]")

    if generate_keys:
        out_dir = Path(keys_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        priv = Ed25519PrivateKey.generate()
        priv_b64 = base64.b64encode(priv.private_bytes_raw()).decode("ascii")
        pub_b64 = base64.b64encode(priv.public_key().public_bytes_raw()).decode("ascii")
        (out_dir / "audit_ed25519.key").write_text(priv_b64, encoding="utf-8")
        (out_dir / "audit_ed25519.pub").write_text(pub_b64, encoding="utf-8")
        console.print(
            f"[green]Generated Ed25519 signing keypair in {out_dir} "
            "(for Rust PQ Dilithium3 keys, use praxis/cryptoledger).[/green]"
        )

    console.print("[bold green]PRAXIS initialization complete.[/bold green]")
