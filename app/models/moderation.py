# Location: app/models/moderation.py
"""
Database models for Smart Content Moderator.
Defines tables for moderation requests, results, and notification logs.
"""

from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime


class ModerationRequest(SQLModel, table=True):
    """
    Stores incoming moderation requests (text or image).
    """
    __tablename__ = "moderation_requests"

    id: Optional[int] = Field(default=None, primary_key=True)
    content_type: str = Field(index=True, max_length=10)  # 'text' or 'image'
    content_hash: str = Field(index=True)  # for deduplication
    status: str = Field(default="pending", max_length=20)
    email: str = Field(index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    result: Optional["ModerationResult"] = Relationship(back_populates="request")
    notifications: List["NotificationLog"] = Relationship(back_populates="request")


class ModerationResult(SQLModel, table=True):
    """
    LLM moderation results linked to a request.
    """
    __tablename__ = "moderation_results"

    id: Optional[int] = Field(default=None, primary_key=True)
    request_id: int = Field(foreign_key="moderation_requests.id")

    classification: str = Field(max_length=50)  # toxic, spam, harassment, safe
    confidence: float
    reasoning: str
    llm_response: str

    # Relationship
    request: Optional["ModerationRequest"] = Relationship(back_populates="result")


class NotificationLog(SQLModel, table=True):
    """
    Tracks Slack/Email notifications triggered by moderation.
    """
    __tablename__ = "notification_logs"

    id: Optional[int] = Field(default=None, primary_key=True)
    request_id: int = Field(foreign_key="moderation_requests.id")
    channel: str = Field(max_length=20)  # slack, email
    status: str = Field(max_length=20)   # sent, failed
    sent_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationship
    request: Optional["ModerationRequest"] = Relationship(back_populates="notifications")
