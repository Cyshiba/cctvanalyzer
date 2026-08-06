from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..db.session import get_db

router = APIRouter()


@router.get("/dashboard")
async def admin_dashboard(db: Session = Depends(get_db)):
    return {"message": "Admin dashboard"}


@router.get("/users")
async def admin_list_users(db: Session = Depends(get_db)):
    return []


@router.get("/providers")
async def admin_list_providers(db: Session = Depends(get_db)):
    return []
