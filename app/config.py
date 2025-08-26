# Location: app/config.py
"""
Configuration module.

Responsibilities:
- Load environment variables for secrets like Slack webhook and SMTP credentials
- Centralized access for all modules
"""

import os
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# -------------------------
# Slack
# -------------------------
SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL", "")

# -------------------------
# Email / Brevo SMTP
# -------------------------
SMTP_HOST = os.getenv("SMTP_HOST", "smtp-relay.brevo.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")

# -------------------------
# Optional default sender email
# -------------------------
DEFAULT_FROM_EMAIL = os.getenv("DEFAULT_FROM_EMAIL", SMTP_USER)
