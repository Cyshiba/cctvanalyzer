"""
Enhancement API endpoints - placeholder
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..core.database import get_db
from ..models import User
from .auth import get_current_user
from .schemas import EnhancementRequest, EnhancementResponse, CompositeRequest, CompositeResponse

router = APIRouter()


@router.post("/", response_model=EnhancementResponse)
async def enhance_image(
    request: EnhancementRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Enhance image/frame"""
    # This would trigger Celery task for enhancement
    return {
        "id": 1,
        "enhancement_type": request.enhancement_type,
        "original_path": "",
        "enhanced_path": "",
        "parameters": request.parameters or {},
        "quality_improvement": None,
        "confidence_score": None,
        "preserves_evidence": True,
        "performed_by": current_user.id,
        "performed_at": None
    }


@router.post("/composite", response_model=CompositeResponse)
async def generate_composite(
    request: CompositeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate forensic composite image"""
    return {
        "composite_path": "",
        "quality_score": 0.0,
        "confidence_score": 0.0,
        "frames_used": request.frame_ids,
        "generated_at": None
    }
