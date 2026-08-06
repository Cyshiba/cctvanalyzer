from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..db.session import get_db

router = APIRouter()


@router.post("/chat")
async def chat_with_investigation(db: Session = Depends(get_db)):
    return {"message": "Chat response"}


@router.get("/history")
async def get_chat_history(db: Session = Depends(get_db)):
    return []
