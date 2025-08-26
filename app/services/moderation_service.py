# Location: app/services/moderation_service.py
"""
Moderation Service Layer
- Provides a single entry point for content moderation
- Currently supports text moderation via async LLM
- Can be extended to image moderation in the future
"""

from typing import Dict, Union
from fastapi import BackgroundTasks
from sqlmodel import Session
from app.services import classifier


async def moderate_content(
    content: str,
    email: str,
    content_type: str,
    background_tasks: BackgroundTasks = None,
    session: Session = None,
) -> Dict[str, Union[str, float]]:
    """
    Moderate content asynchronously based on type.

    Args:
        content (str): Text or image identifier
        email (str): User email
        content_type (str): 'text' or 'image'
        background_tasks (BackgroundTasks, optional): For async notifications
        session (Session, optional): DB session (not used yet, for future extensions)

    Returns:
        dict: {
            classification: str ('toxic'|'spam'|'harassment'|'safe'|'nsfw'|'error'),
            confidence: float,
            reasoning: str
        }
    """

    if content_type == "text":
        # Call async text classifier
        return await classifier.classify_text(content)

    if content_type == "image":
        # Call async image classifier
        return await classifier.classify_image(image_url=content)

    # Fallback for unknown content type
    return {
        "classification": "safe",
        "confidence": 0.99,
        "reasoning": "Unknown content type, defaulting to safe."
    }
