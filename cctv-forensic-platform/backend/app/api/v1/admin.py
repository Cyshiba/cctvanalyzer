"""
Admin API endpoints - placeholder
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from ..core.database import get_db
from ..models import User, AIProviderConfig
from .auth import get_current_user
from .schemas import UsageStats, ProviderStatus

router = APIRouter()


@router.get("/stats", response_model=UsageStats)
async def get_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get system usage statistics"""
    # Only admins
    return {
        "total_users": 0,
        "active_users": 0,
        "total_cases": 0,
        "total_evidence": 0,
        "total_frames": 0,
        "ai_credits_used": 0,
        "storage_used_bytes": 0
    }


@router.get("/providers", response_model=List[ProviderStatus])
async def list_providers(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List AI provider configurations"""
    providers = db.query(AIProviderConfig).all()
    return [
        {
            "name": p.provider_name,
            "is_enabled": p.is_enabled,
            "is_healthy": p.is_healthy,
            "last_health_check": p.last_health_check,
            "model": p.model
        }
        for p in providers
    ]
