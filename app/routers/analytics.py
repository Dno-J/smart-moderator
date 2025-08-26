# Location: app/routers/analytics.py
"""
Router: Analytics
Purpose: Provides moderation analytics per user/email.

Returns:
- Total requests
- Flagged/safe counts
- Breakdown by classification
- Average confidence
- Last 10 results
"""

from fastapi import APIRouter, Depends
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from typing import Dict, List
from pydantic import BaseModel

from app.database import get_session
from app.models.moderation import ModerationRequest, ModerationResult

router = APIRouter()


class RecentResult(BaseModel):
    request_id: int
    classification: str
    confidence: float


class AnalyticsSummary(BaseModel):
    user: str
    total_requests: int
    flagged: int
    safe: int
    by_classification: Dict[str, int]
    avg_confidence: float
    recent: List[RecentResult]


@router.get("/analytics/summary", response_model=AnalyticsSummary, tags=["Analytics"])
async def analytics_summary(user: str, session: AsyncSession = Depends(get_session)):
    """
    Returns moderation analytics summary for a given user (email).

    Steps:
    1. Fetch all moderation requests for the user.
    2. Fetch associated results.
    3. Compute totals, flagged/safe counts, classification breakdown,
       average confidence, and last 10 results.
    """
    # Fetch all moderation requests for the user
    result = await session.execute(
        select(ModerationRequest).where(ModerationRequest.email == user)
    )
    requests = result.scalars().all()
    total_requests = len(requests)

    # Return empty summary if no requests
    if total_requests == 0:
        return AnalyticsSummary(
            user=user,
            total_requests=0,
            flagged=0,
            safe=0,
            by_classification={},
            avg_confidence=0.0,
            recent=[],
        )

    # Get all request IDs for the user
    request_ids = [r.id for r in requests]

    # Fetch all moderation results for these requests
    result = await session.execute(
        select(ModerationResult).where(ModerationResult.request_id.in_(request_ids))
    )
    results = result.scalars().all()

    by_class: Dict[str, int] = {}
    confidences: List[float] = []
    flagged = 0
    safe_count = 0

    # Aggregate results
    for r in results:
        by_class[r.classification] = by_class.get(r.classification, 0) + 1
        confidences.append(float(r.confidence))
        if r.classification == "safe":
            safe_count += 1
        else:
            flagged += 1

    # Compute average confidence
    avg_confidence = round(sum(confidences) / len(confidences), 3) if confidences else 0.0

    # Get last 10 results
    recent = sorted(results, key=lambda r: r.id, reverse=True)[:10]
    recent_simple = [
        RecentResult(
            request_id=r.request_id,
            classification=r.classification,
            confidence=r.confidence
        )
        for r in recent
    ]

    return AnalyticsSummary(
        user=user,
        total_requests=total_requests,
        flagged=flagged,
        safe=safe_count,
        by_classification=by_class,
        avg_confidence=avg_confidence,
        recent=recent_simple,
    )
