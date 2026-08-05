"""
Cases API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from ..core.database import get_db
from ..models import Case, User
from .auth import get_current_user
from .schemas import CaseCreate, CaseUpdate, CaseResponse

router = APIRouter()


@router.post("/", response_model=CaseResponse, status_code=status.HTTP_201_CREATED)
async def create_case(
    request: CaseCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new investigation case"""
    from ..core.security import generate_case_number
    
    case = Case(
        case_number=generate_case_number(),
        title=request.title,
        description=request.description,
        priority=request.priority,
        metadata=request.metadata or {},
        owner_id=current_user.id
    )
    
    db.add(case)
    db.commit()
    db.refresh(case)
    
    return case


@router.get("/", response_model=List[CaseResponse])
async def list_cases(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List cases for current user"""
    cases = db.query(Case).filter(
        Case.owner_id == current_user.id
    ).offset(skip).limit(limit).all()
    
    return cases


@router.get("/{case_id}", response_model=CaseResponse)
async def get_case(
    case_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get case by ID"""
    case = db.query(Case).filter(
        Case.id == case_id,
        Case.owner_id == current_user.id
    ).first()
    
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    return case


@router.put("/{case_id}", response_model=CaseResponse)
async def update_case(
    case_id: int,
    request: CaseUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update case"""
    case = db.query(Case).filter(
        Case.id == case_id,
        Case.owner_id == current_user.id
    ).first()
    
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    update_data = request.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(case, key, value)
    
    db.commit()
    db.refresh(case)
    
    return case


@router.delete("/{case_id}")
async def delete_case(
    case_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete case"""
    case = db.query(Case).filter(
        Case.id == case_id,
        Case.owner_id == current_user.id
    ).first()
    
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    db.delete(case)
    db.commit()
    
    return {"message": "Case deleted successfully"}
