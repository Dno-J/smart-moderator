# Location: app/schemas.py

"""
Schemas for the Content Moderation API
--------------------------------------
This file defines Pydantic models used for:
1. Text moderation requests/responses
2. Image moderation requests/responses
3. Unified LLM moderation pipeline
"""

from pydantic import BaseModel, HttpUrl, Field, EmailStr
from typing import List, Optional


# ===== TEXT MODERATION =====

class TextModerationResponse(BaseModel):
    """Schema for text moderation results (via LLM)"""
    email: EmailStr
    content: str
    is_flagged: bool = Field(default=False, example=False)
    labels: List[str] = Field(default_factory=list, example=["toxic", "harassment"])
    confidence: float = Field(default=0.0, ge=0.0, le=1.0, example=0.92)
    reasoning: str = Field(default="Processing in background", example="Detected toxic language pattern")


# ===== IMAGE MODERATION =====

class ImageModerationResponse(BaseModel):
    """Schema for image moderation results (via LLM)"""
    email: EmailStr
    image_source: str = Field(..., example="url")  # "url" or "base64"
    image_url: Optional[HttpUrl] = None
    is_flagged: bool = Field(default=False, example=False)
    labels: List[str] = Field(default_factory=list, example=["nudity", "violence"])
    confidence: float = Field(default=0.0, ge=0.0, le=1.0, example=0.87)
    reasoning: str = Field(default="Processing in background", example="Detected explicit content with high probability")


# ===== UNIFIED LLM MODERATION REQUEST =====

class ModerationRequest(BaseModel):
    """Schema for unified moderation (text or image) via LLM API"""
    email: EmailStr = Field(..., example="user@example.com")
    content: Optional[str] = Field(None, example="This is spam content")
    image_url: Optional[HttpUrl] = None
    image_base64: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "email": "user@example.com",
                "content": "You are an idiot!",
                "image_url": None,
                "image_base64": None
            }
        }


# ===== UNIFIED LLM MODERATION RESPONSE =====

class ModerationResponse(BaseModel):
    """Unified response for moderation (text/image) with async-ready defaults"""
    email: EmailStr
    input_type: str = Field(..., example="text")  # "text" or "image"
    is_flagged: bool = Field(default=False, example=False)
    labels: List[str] = Field(default_factory=list, example=["harassment"])
    confidence: float = Field(default=0.0, ge=0.0, le=1.0, example=0.91)
    reasoning: str = Field(default="Processing in background", example="Detected harassment")
    provider: str = Field(default="openai", example="openai")  # which LLM handled the request

    class Config:
        json_schema_extra = {
            "example": {
                "email": "user@example.com",
                "input_type": "text",
                "is_flagged": False,
                "labels": [],
                "confidence": 0.0,
                "reasoning": "Processing in background",
                "provider": "openai"
            }
        }
