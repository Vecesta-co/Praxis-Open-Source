# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import httpx
import os
from ..models import Checkpoint

async def notify_checkpoint(cp: Checkpoint):
    webhook_url = os.getenv("PRAXIS_SLACK_WEBHOOK")
    if not webhook_url:
        return

    message = {
        "blocks": [
            {
                "type": "header",
                "text": {"type": "plain_text", "text": "🚨 PRAXIS HumanGate Checkpoint"}
            },
            {
                "type": "section",
                "fields": [
                    {"type": "mrkdwn", "text": f"*Agent ID:* {cp.agent_id}"},
                    {"type": "mrkdwn", "text": f"*Risk Level:* {cp.risk_level}"}
                ]
            },
            {
                "type": "section",
                "text": {"type": "mrkdwn", "text": f"*Action:* {cp.action_description}"}
            },
            {
                "type": "actions",
                "elements": [
                    {
                        "type": "button",
                        "text": {"type": "plain_text", "text": "Review in Dashboard"},
                        "url": os.getenv("PRAXIS_DASHBOARD_URL", "http://localhost:3000") + f"/humangate/checkpoints/{cp.id}"
                    }
                ]
            }
        ]
    }

    async with httpx.AsyncClient() as client:
        await client.post(webhook_url, json=message)
