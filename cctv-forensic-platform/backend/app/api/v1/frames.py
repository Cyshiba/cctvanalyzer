"""
Frames API endpoints - placeholder
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from ..core.database import get_db
from ..models import Frame, Evidence, Case, User
from .auth import get_current_user
from .schemas import FrameResponse, FrameExtractRequest

router = APIRouter()


@router.post("/extract", response_model=dict)
async def extract_frames(
    request: FrameExtractRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Extract frames from video evidence"""
    # This would trigger a Celery task for background processing
    return {
        "message": "Frame extraction started",
        "task_id": "task_123",  # Would come from Celery
        "evidence_id": request.evidence_id,
        "mode": request.mode
    }


@router.get("/evidence/{evidence_id}", response_model=List[FrameResponse])
async def list_frames(
    evidence_id: int,
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List frames for evidence"""
    # Verify access
    evidence = db.query(Evidence).join(Case).filter(
        Evidence.id == evidence_id,
        Case.owner_id == current_user.id
    ).first()
    
    if not evidence:
        raise HTTPException(status_code=404, detail="Evidence not found")
    
    frames = db.query(Frame).filter(
        Frame.evidence_id == evidence_id
    ).offset(skip).limit(limit).all()
    
    return frames


@router.get("/{frame_id}", response_model=FrameResponse)
async def get_frame(
    frame_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get frame by ID"""
    frame = db.query(Frame).join(Evidence).join(Case).filter(
        Frame.id == frame_id,
        Case.owner_id == current_user.id
    ).first()
    
    if not frame:
        raise HTTPException(status_code=404, detail="Frame not found")
    
    return frame
