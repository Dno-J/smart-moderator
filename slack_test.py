# slack_test.py
import os
import requests

url = "https://hooks.slack.com/services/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"

payload = {"text": "🚀 Slack webhook is working from Python!"}

resp = requests.post(url, json=payload)

print(resp.status_code, resp.text)
