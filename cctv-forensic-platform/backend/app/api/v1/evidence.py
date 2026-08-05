"""
Evidence API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional

from ..core.database import get_db
from ..models import Evidence, Case, User
from .auth import get_current_user
from .schemas import EvidenceResponse

router = APIRouter()


@router.post("/upload", response_model=EvidenceResponse)
async def upload_evidence(
    case_id: int = Form(...),
    file: UploadFile = File(...),
    notes: Optional[str] = Form(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upload evidence file (video or image)"""
    from ..core.security import generate_evidence_id, generate_evidence_hash
    import os
    from datetime import datetime
    
    # Verify case exists and belongs to user
    case = db.query(Case).filter(
        Case.id == case_id,
        Case.owner_id == current_user.id
    ).first()
    
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    # Determine evidence type
    content_type = file.content_type or ""
    if content_type.startswith("video/"):
        evidence_type = "video"
    elif content_type.startswith("image/"):
        evidence_type = "image"
    else:
        # Infer from extension
        ext = file.filename.split(".")[-1].lower()
        if ext in ["mp4", "avi", "mov", "mkv", "webm"]:
            evidence_type = "video"
        elif ext in ["jpg", "jpeg", "png", "bmp", "tiff"]:
            evidence_type = "image"
        else:
            raise HTTPException(status_code=400, detail="Unsupported file type")
    
    # Create storage path
    from ..core.config import get_settings
    settings = get_settings()
    storage_dir = os.path.join(settings.STORAGE_PATH, "original", str(case_id))
    os.makedirs(storage_dir, exist_ok=True)
    
    # Save file
    timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S%f")
    filename = f"{timestamp}_{file.filename}"
    file_path = os.path.join(storage_dir, filename)
    
    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    # Generate hashes
    sha256_hash = generate_evidence_hash(file_path)
    md5_hash = generate_evidence_hash(file_path, "md5")
    
    # Get file size
    file_size = os.path.getsize(file_path)
    
    # Create evidence record
    evidence = Evidence(
        evidence_id=generate_evidence_id(),
        case_id=case_id,
        evidence_type=evidence_type,
        original_filename=file.filename,
        storage_path=file_path,
        file_size=file_size,
        mime_type=content_type,
        sha256_hash=sha256_hash,
        md5_hash=md5_hash,
        uploaded_by=current_user.id,
        notes=notes
    )
    
    db.add(evidence)
    db.commit()
    db.refresh(evidence)
    
    return evidence


@router.get("/", response_model=List[EvidenceResponse])
async def list_evidence(
    case_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List evidence for case or user"""
    query = db.query(Evidence).join(Case).filter(
        Case.owner_id == current_user.id
    )
    
    if case_id:
        query = query.filter(Evidence.case_id == case_id)
    
    evidence = query.offset(skip).limit(limit).all()
    return evidence


@router.get("/{evidence_id}", response_model=EvidenceResponse)
async def get_evidence(
    evidence_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get evidence by ID"""
    evidence = db.query(Evidence).join(Case).filter(
        Evidence.id == evidence_id,
        Case.owner_id == current_user.id
    ).first()
    
    if not evidence:
        raise HTTPException(status_code=404, detail="Evidence not found")
    
    return evidence


@router.delete("/{evidence_id}")
async def delete_evidence(
    evidence_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete evidence"""
    import os
    
    evidence = db.query(Evidence).join(Case).filter(
        Evidence.id == evidence_id,
        Case.owner_id == current_user.id
    ).first()
    
    if not evidence:
        raise HTTPException(status_code=404, detail="Evidence not found")
    
    # Delete file
    if os.path.exists(evidence.storage_path):
        os.remove(evidence.storage_path)
    
    db.delete(evidence)
    db.commit()
    
    return {"message": "Evidence deleted successfully"}
