from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..db.session import get_db

router = APIRouter()


@router.get("/")
async def list_evidence(db: Session = Depends(get_db)):
    return []


@router.post("/upload")
async def upload_evidence(db: Session = Depends(get_db)):
    return {"message": "Evidence uploaded"}
