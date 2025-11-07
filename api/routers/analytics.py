from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel

from ..database import get_db
from ..services import AnalyticsService
from ..config import settings
from ..auth import is_admin_user

router = APIRouter(prefix=f"{settings.api_prefix}/analytics", tags=["analytics"])

class UsageStatsResponse(BaseModel):
    total_queries: int
    successful_responses: int
    human_handoffs: int
    top_questions: list

@router.get("/usage", response_model=UsageStatsResponse)
async def get_usage_analytics(db: Session = Depends(get_db), 
                             current_user: str = Depends(is_admin_user)):
    """Get usage statistics (admin only)"""
    stats = AnalyticsService.get_usage_stats(db)
    return UsageStatsResponse(**stats)

@router.get("/conversations")
async def get_conversation_analytics(db: Session = Depends(get_db),
                                   current_user: str = Depends(is_admin_user)):
    """Get conversation analytics (admin only)"""
    from ..models import ChatSession, ChatMessage
    
    # Get active sessions count
    active_sessions = db.query(ChatSession).filter(ChatSession.is_active.is_(True)).count()  # type: ignore
    
    # Get average response time (simplified - would need timestamps in real implementation)
    # For now, we'll return a mock value
    avg_response_time = 2.5  # seconds
    
    # Get satisfaction ratings (based on human handoffs)
    total_messages = db.query(ChatMessage).count()
    human_handoff_messages = db.query(ChatMessage).filter(ChatMessage.needs_human_handoff.is_(True)).count()
    
    if total_messages > 0:
        satisfaction_rate = (total_messages - human_handoff_messages) / total_messages * 100
        dissatisfaction_rate = human_handoff_messages / total_messages * 100
    else:
        satisfaction_rate = 100
        dissatisfaction_rate = 0
    
    return {
        "active_sessions": active_sessions,
        "avg_response_time": avg_response_time,
        "satisfaction_ratings": {
            "positive": round(satisfaction_rate, 2),
            "negative": round(dissatisfaction_rate, 2)
        }
    }