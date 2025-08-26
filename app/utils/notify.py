"""
Notification Utilities (Async Version)
- Sends Slack and Email alerts for flagged content
- Logs notification status to the database asynchronously
"""

import os
import smtplib
from email.mime.text import MIMEText
import requests
from typing import Dict

from app.database import get_session
from app.models.moderation import NotificationLog


# -------------------------
# Slack Notification
# -------------------------
def send_slack(result: Dict, request_id: int) -> str:
    webhook = os.getenv("SLACK_WEBHOOK_URL")
    if not webhook:
        return "skipped:no_webhook"

    text = (
        f"*🚨 Content Flagged*\n"
        f"Request ID: {request_id}\n"
        f"Classification: {result.get('classification')}\n"
        f"Confidence: {result.get('confidence')}\n"
        f"Reason: {result.get('reasoning')}"
    )

    try:
        resp = requests.post(webhook, json={"text": text}, timeout=10)
        if 200 <= resp.status_code < 300:
            return "sent"
        return f"failed:{resp.status_code}:{resp.text}"
    except Exception as e:
        return f"failed:{e.__class__.__name__}"


# -------------------------
# Email Notification
# -------------------------
def send_email(email_to: str, result: Dict, request_id: int) -> str:
    host = os.getenv("SMTP_HOST")
    port = int(os.getenv("SMTP_PORT", "587"))
    user = os.getenv("SMTP_USER")
    pwd = os.getenv("SMTP_PASSWORD")
    sender = os.getenv("DEFAULT_FROM_EMAIL", user)

    if not all([host, port, user, pwd, sender, email_to]):
        return "skipped:missing_smtp_env"

    subject = f"[Alert] Content flagged (req {request_id})"
    body = (
        f"⚠️ Your content was flagged.\n\n"
        f"Request ID: {request_id}\n"
        f"Classification: {result.get('classification')}\n"
        f"Confidence: {result.get('confidence')}\n"
        f"Reason: {result.get('reasoning')}\n"
    )

    msg = MIMEText(body, "plain", "utf-8")
    msg["From"] = sender
    msg["To"] = email_to
    msg["Subject"] = subject

    try:
        with smtplib.SMTP(host, port, timeout=15) as s:
            s.starttls()
            s.login(user, pwd)
            s.sendmail(sender, [email_to], msg.as_string())
        return "sent"
    except Exception as e:
        return f"failed:{e.__class__.__name__}"


# -------------------------
# Async Orchestrator
# -------------------------
async def notify_all(request_id: int, email: str, result: Dict):
    """
    Async version of notification orchestrator:
    - Sends Slack + Email notifications
    - Logs the notification statuses in the database asynchronously
    """
    import asyncio
    loop = None
    try:
        loop = asyncio.get_running_loop()
        slack_status, email_status = await asyncio.gather(
            loop.run_in_executor(None, send_slack, result, request_id),
            loop.run_in_executor(None, send_email, email, result, request_id),
        )
    except RuntimeError:
        slack_status = send_slack(result, request_id)
        email_status = send_email(email, result, request_id)

    async for s in get_session():
        if slack_status != "skipped:no_webhook":
            s.add(NotificationLog(request_id=request_id, channel="slack", status=slack_status))
        if email_status != "skipped:missing_smtp_env":
            s.add(NotificationLog(request_id=request_id, channel="email", status=email_status))
        await s.commit()
