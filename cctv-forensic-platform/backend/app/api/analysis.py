from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..db.session import get_db

router = APIRouter()


@router.get("/")
async def list_analysis(db: Session = Depends(get_db)):
    return []


@router.post("/analyze")
async def analyze_evidence(db: Session = Depends(get_db)):
    return {"message": "Analysis started"}
