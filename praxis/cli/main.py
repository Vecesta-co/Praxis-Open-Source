# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import typer
from rich.console import Console
from .commands import init, verify, status, report, policy, eval, serve

app = typer.Typer(
    name="praxis",
    help="PRAXIS — The Open Agentic Governance Operating System CLI",
    add_completion=False,
)

console = Console()

app.add_typer(init.app, name="init")
app.add_typer(verify.app, name="verify")
app.add_typer(status.app, name="status")
app.add_typer(report.app, name="report")
app.add_typer(policy.app, name="policy")
app.add_typer(eval.app, name="eval")
app.add_typer(serve.app, name="serve")

@app.callback()
def main():
    """
    Constructed and Owned by Vecêstá.co
    'Every agent. Every action. Every proof. Yours alone.'
    """
    pass

if __name__ == "__main__":
    app()
