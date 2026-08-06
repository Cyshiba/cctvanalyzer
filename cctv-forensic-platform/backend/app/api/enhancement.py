from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..db.session import get_db

router = APIRouter()


@router.get("/")
async def list_enhancements(db: Session = Depends(get_db)):
    return []


@router.post("/enhance")
async def enhance_frame(db: Session = Depends(get_db)):
    return {"message": "Enhancement started"}
