from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..db.session import get_db

router = APIRouter()


@router.get("/")
async def list_cases(db: Session = Depends(get_db)):
    return []


@router.post("/")
async def create_case(db: Session = Depends(get_db)):
    return {"message": "Case created"}
