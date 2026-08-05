"""
AI Providers API endpoints - placeholder
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from ..core.database import get_db
from ..models import User, AIProviderConfig
from .auth import get_current_user
from .schemas import ProviderConfigUpdate, ProviderStatus

router = APIRouter()


@router.get("/", response_model=List[ProviderStatus])
async def list_providers(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all AI providers"""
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


@router.get("/{provider_name}", response_model=ProviderStatus)
async def get_provider(
    provider_name: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get provider configuration"""
    provider = db.query(AIProviderConfig).filter(
        AIProviderConfig.provider_name == provider_name
    ).first()
    
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found")
    
    return {
        "name": provider.provider_name,
        "is_enabled": provider.is_enabled,
        "is_healthy": provider.is_healthy,
        "last_health_check": provider.last_health_check,
        "model": provider.model
    }
