"""
Reports API endpoints - placeholder
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from ..core.database import get_db
from ..models import Report, Case, User
from .auth import get_current_user
from .schemas import ReportGenerateRequest, ReportResponse

router = APIRouter()


@router.post("/generate", response_model=ReportResponse)
async def generate_report(
    request: ReportGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate investigation report"""
    # This would trigger report generation
    return {
        "id": 1,
        "case_id": request.case_id,
        "title": request.title,
        "report_type": request.report_format,
        "storage_path": None,
        "summary": None,
        "generated_by": current_user.id,
        "generated_at": None
    }


@router.get("/case/{case_id}", response_model=List[ReportResponse])
async def list_reports(
    case_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List reports for case"""
    reports = db.query(Report).join(Case).filter(
        Report.case_id == case_id,
        Case.owner_id == current_user.id
    ).all()
    
    return reports
