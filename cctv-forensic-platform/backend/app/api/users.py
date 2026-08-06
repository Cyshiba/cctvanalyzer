from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from ..db.session import get_db
from ..models.tables import User

router = APIRouter()


@router.get("/me")
async def get_current_user_profile(db: Session = Depends(get_db)):
    return {"message": "Profile endpoint"}


@router.get("/")
async def list_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return users
