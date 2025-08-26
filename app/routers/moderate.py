"""
Router: Moderate
Purpose: Handles text and image moderation endpoints asynchronously.

- Uses async LLM-based classification (app/services/classifier.py)
- Stores moderation requests/results in the database
- Triggers notifications (Slack/Email) when inappropriate content is detected
"""

import hashlib
import json
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession

from app.database import get_session
from app.models.moderation import ModerationRequest as DBModerationRequest, ModerationResult
from app.schemas import ModerationRequest, ModerationResponse
from app.utils import notify as notify_utils
from app.services import classifier

router = APIRouter()


# -------------------------
# Async Text Moderation Processor
# -------------------------
async def process_text_request(request_id: int, content: str, email: str):
    """
    Background task: Classifies text, stores result, triggers notifications if flagged.
    """
    result = await classifier.classify_text(content)

    async for session in get_session():
        mr = ModerationResult(
            request_id=request_id,
            classification=result.get("classification", "safe"),
            confidence=float(result.get("confidence", 0.95)),
            reasoning=result.get("reasoning", ""),
            llm_response=json.dumps(result),
        )
        session.add(mr)

        req = await session.get(DBModerationRequest, request_id)
        if req:
            req.status = "flagged" if mr.classification != "safe" else "safe"
            session.add(req)
            await session.commit()

            # Only notify if classification is valid flagged content
            if req.status == "flagged" and mr.classification not in ["error"]:
                await notify_utils.notify_all(request_id, email, result)


# -------------------------
# Text Moderation Endpoint
# -------------------------
@router.post("/moderate/text", response_model=ModerationResponse, tags=["Moderation"])
async def moderate_text(
    payload: ModerationRequest,
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(get_session)
) -> ModerationResponse:
    if not payload.content or not payload.content.strip():
        raise HTTPException(status_code=400, detail="Content cannot be empty.")

    content_hash = hashlib.sha256(payload.content.encode("utf-8")).hexdigest()
    req = DBModerationRequest(
        content_type="text",
        content_hash=content_hash,
        email=payload.email,
        status="processing",
    )
    session.add(req)
    await session.commit()
    await session.refresh(req)

    background_tasks.add_task(process_text_request, req.id, payload.content, payload.email)

    return ModerationResponse(
        email=payload.email,
        input_type="text",
        is_flagged=False,
        labels=[],
        confidence=0.0,
        reasoning="Processing in background",
        provider="openai"
    )


# -------------------------
# Async Image Moderation Processor
# -------------------------
async def process_image_request(request_id: int, image_identifier: str, email: str):
    """
    Background task: Classifies image, stores result, triggers notifications if flagged.
    """
    result = await classifier.classify_image(image_url=image_identifier)

    async for session in get_session():
        mr = ModerationResult(
            request_id=request_id,
            classification=result.get("classification", "safe"),
            confidence=float(result.get("confidence", 0.95)),
            reasoning=result.get("reasoning", ""),
            llm_response=json.dumps(result),
        )
        session.add(mr)

        req = await session.get(DBModerationRequest, request_id)
        if req:
            req.status = "flagged" if mr.classification != "safe" else "safe"
            session.add(req)
            await session.commit()

            # Only notify if classification is valid flagged content
            if req.status == "flagged" and mr.classification not in ["error"]:
                await notify_utils.notify_all(request_id, email, result)


# -------------------------
# Image Moderation Endpoint
# -------------------------
@router.post("/moderate/image", response_model=ModerationResponse, tags=["Moderation"])
async def moderate_image(
    payload: ModerationRequest,
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(get_session)
) -> ModerationResponse:
    if not payload.image_url and not payload.image_base64:
        raise HTTPException(status_code=400, detail="Either image_url or image_base64 must be provided.")

    image_identifier = payload.image_url or payload.image_base64
    content_hash = hashlib.sha256(image_identifier.encode("utf-8")).hexdigest()

    req = DBModerationRequest(
        content_type="image",
        content_hash=content_hash,
        email=payload.email,
        status="processing",
    )
    session.add(req)
    await session.commit()
    await session.refresh(req)

    background_tasks.add_task(process_image_request, req.id, image_identifier, payload.email)

    return ModerationResponse(
        email=payload.email,
        input_type="image",
        is_flagged=False,
        labels=[],
        confidence=0.0,
        reasoning="Processing in background",
        provider="openai"
    )
