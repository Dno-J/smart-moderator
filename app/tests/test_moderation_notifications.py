# Location: app/tests/test_moderation_notifications.py
import pytest
from unittest.mock import patch
from sqlmodel import select
from httpx import AsyncClient, ASGITransport

from app.main import app
from app.database import get_session
from app.models.moderation import ModerationRequest, ModerationResult, NotificationLog
from app.utils.notify import notify_all

TEST_EMAIL = "tester@example.com"
MOCK_RESULT = {
    "classification": "toxic",
    "confidence": 0.99,
    "reasoning": "Detected toxic language in the content"
}

@pytest.mark.asyncio
async def test_moderation_and_notifications():
    with patch("app.services.classifier.classify_text", return_value=MOCK_RESULT), \
         patch("app.utils.notify.send_slack", return_value="sent") as mock_slack, \
         patch("app.utils.notify.send_email", return_value="sent") as mock_email:

        async for session in get_session():
            content_hash = "dummyhash123"
            req = ModerationRequest(
                content_hash=content_hash,
                email=TEST_EMAIL,
                content_type="text",
                status="processing"
            )
            session.add(req)
            await session.commit()
            await session.refresh(req)

            await notify_all(request_id=req.id, email=TEST_EMAIL, result=MOCK_RESULT)

            logs = await session.exec(
                select(NotificationLog).where(NotificationLog.request_id == req.id)
            )
            logs = logs.all()

            for log in logs:
                print(f"Channel: {log.channel}, Status: {log.status}, Sent At: {log.sent_at}")

            assert mock_slack.called
            assert mock_email.called

@pytest.mark.asyncio
async def test_text_endpoint():
    payload = {"email": TEST_EMAIL, "content": "You are an idiot!"}

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/api/v1/moderate/text", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert "confidence" in data
        assert data["email"] == TEST_EMAIL

@pytest.mark.asyncio
async def test_image_endpoint_missing_fields():
    payload = {"email": TEST_EMAIL}

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/api/v1/moderate/image", json=payload)
        assert response.status_code == 400
        assert response.json()["detail"] == "Either image_url or image_base64 must be provided."

@pytest.mark.asyncio
async def test_analytics_summary():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get(f"/api/v1/analytics/summary?user={TEST_EMAIL}")
        assert response.status_code == 200
        data = response.json()
        assert "total_requests" in data
        assert "flagged" in data
        assert "safe" in data
