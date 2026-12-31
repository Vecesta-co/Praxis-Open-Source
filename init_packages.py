import os
from pathlib import Path

# PRAXIS Python Package Initialization Script
# Constructed and Owned by Vecêstá.co (a solo company run by Vansh Dhawan)

dirs = [
    "policymesh",
    "humangate",
    "humangate/backend",
    "humangate/backend/routes",
    "humangate/backend/notify",
    "meshmemory",
    "meshmemory/backends",
    "evalforge",
    "evalforge/scenarios",
    "compliance_atlas",
    "compliance_atlas/standards",
    "observatory",
    "observatory/backend",
    "sdk",
    "sdk/adapters",
    "cli",
    "cli/commands"
]

header = """# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co (a solo company run by Vansh Dhawan)
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────
"""

for d in dirs:
    init_path = Path("praxis") / d / "__init__.py"
    init_path.parent.mkdir(parents=True, exist_ok=True)
    with open(init_path, "w", encoding="utf-8") as f:
        f.write(header)
    print(f"Initialized {init_path}")
