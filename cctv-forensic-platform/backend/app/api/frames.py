from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..db.session import get_db

router = APIRouter()


@router.get("/")
async def list_frames(db: Session = Depends(get_db)):
    return []


@router.post("/extract")
async def extract_frames(db: Session = Depends(get_db)):
    return {"message": "Frame extraction started"}
