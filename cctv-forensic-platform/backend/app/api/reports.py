from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..db.session import get_db

router = APIRouter()


@router.get("/")
async def list_reports(db: Session = Depends(get_db)):
    return []


@router.post("/generate")
async def generate_report(db: Session = Depends(get_db)):
    return {"message": "Report generation started"}
