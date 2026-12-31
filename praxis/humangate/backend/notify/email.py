# ─────────────────────────────────────────────────────────────────
# PRAXIS — The Open Agentic Governance Operating System
# Constructed and Owned by Vecêstá.co
# https://github.com/vecesta-co/praxis
# License: MIT
# ─────────────────────────────────────────────────────────────────

import asyncio
import os
import smtplib
from email.message import EmailMessage


def _send_email_sync(
    host: str,
    port: int,
    sender: str,
    recipient: str,
    subject: str,
    body: str,
    username: str | None,
    password: str | None,
    use_tls: bool,
) -> None:
    msg = EmailMessage()
    msg["From"] = sender
    msg["To"] = recipient
    msg["Subject"] = subject
    msg.set_content(body)

    with smtplib.SMTP(host, port, timeout=10) as smtp:
        if use_tls:
            smtp.starttls()
        if username and password:
            smtp.login(username, password)
        smtp.send_message(msg)


async def notify_checkpoint(cp) -> bool:
    """
    Send a HumanGate checkpoint notification over SMTP when configured via env:
      PRAXIS_SMTP_HOST, PRAXIS_ALERT_EMAIL, PRAXIS_SMTP_FROM,
      PRAXIS_SMTP_PORT (default 587), PRAXIS_SMTP_USER, PRAXIS_SMTP_PASSWORD,
      PRAXIS_SMTP_USE_TLS (default 'true').

    Returns True if sent, False if SMTP notifications are not configured.
    """
    host = os.getenv("PRAXIS_SMTP_HOST")
    recipient = os.getenv("PRAXIS_ALERT_EMAIL")
    if not host or not recipient:
        return False

    port = int(os.getenv("PRAXIS_SMTP_PORT", "587"))
    sender = os.getenv("PRAXIS_SMTP_FROM", "praxis-alerts@localhost")
    username = os.getenv("PRAXIS_SMTP_USER")
    password = os.getenv("PRAXIS_SMTP_PASSWORD")
    use_tls = os.getenv("PRAXIS_SMTP_USE_TLS", "true").lower() in ("1", "true", "yes")

    risk_val = cp.risk_level.value if hasattr(cp.risk_level, "value") else str(cp.risk_level)
    status_val = cp.status.value if hasattr(cp.status, "value") else str(cp.status)
    subject = f"[PRAXIS HumanGate] {risk_val} checkpoint #{cp.id} ({cp.agent_id})"
    body = (
        f"Checkpoint ID: {cp.id}\n"
        f"Agent ID: {cp.agent_id}\n"
        f"Session ID: {cp.session_id}\n"
        f"Risk Level: {risk_val}\n"
        f"Status: {status_val}\n"
        f"Action: {cp.action_description}\n"
    )
    await asyncio.to_thread(
        _send_email_sync,
        host,
        port,
        sender,
        recipient,
        subject,
        body,
        username,
        password,
        use_tls,
    )
    return True
