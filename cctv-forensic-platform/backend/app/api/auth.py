from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional
import pyotp

from ..db.session import get_db
from ..models.tables import User, AuditLog
from ..core.security import verify_password, get_password_hash, create_access_token, create_refresh_token, decode_token
from ..core.config import settings


router = APIRouter()


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    email: Optional[str] = None
    user_id: Optional[int] = None
    role: Optional[str] = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str
    totp_code: Optional[str] = None


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    full_name: str


class RefreshTokenRequest(BaseModel):
    refresh_token: str


def create_audit_log(db: Session, user_id: int, action: str, details: dict = None, ip_address: str = None):
    audit_log = AuditLog(
        user_id=user_id,
        action=action,
        resource_type="user",
        resource_id=user_id,
        ip_address=ip_address,
        details=details or {}
    )
    db.add(audit_log)
    db.commit()


@router.post("/register", response_model=dict)
async def register(request: RegisterRequest, db: Session = Depends(get_db)):
    # Check if user exists
    existing_user = db.query(User).filter(User.email == request.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create new user
    hashed_password = get_password_hash(request.password)
    new_user = User(
        email=request.email,
        hashed_password=hashed_password,
        full_name=request.full_name,
        is_active=True,
        is_verified=False
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    create_audit_log(db, new_user.id, "user_registered", {"email": request.email})
    
    return {"message": "User registered successfully", "user_id": new_user.id}


@router.post("/login", response_model=Token)
async def login(request: LoginRequest, db: Session = Depends(get_db)):
    # Find user
    user = db.query(User).filter(User.email == request.email).first()
    if not user or not verify_password(request.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    if not user.is_active:
        raise HTTPException(status_code=400, detail="User account is disabled")
    
    # Check 2FA if enabled
    if user.two_factor_enabled:
        if not request.totp_code:
            raise HTTPException(
                status_code=400,
                detail="Two-factor authentication required. Provide TOTP code."
            )
        totp = pyotp.TOTP(user.two_factor_secret)
        if not totp.verify(request.totp_code):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid two-factor authentication code"
            )
    
    # Update last login
    user.last_login = datetime.utcnow()
    db.commit()
    
    # Generate tokens
    access_token_expires = timedelta(minutes=15)
    access_token = create_access_token(
        data={"sub": user.email, "user_id": user.id, "role": user.role.value},
        expires_delta=access_token_expires
    )
    refresh_token = create_refresh_token(
        data={"sub": user.email, "user_id": user.id},
        expires_delta=timedelta(days=7)
    )
    
    create_audit_log(db, user.id, "user_login", {"email": request.email})
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }


@router.post("/refresh", response_model=Token)
async def refresh_token(request: RefreshTokenRequest, db: Session = Depends(get_db)):
    payload = decode_token(request.refresh_token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )
    
    user_id = payload.get("user_id")
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive"
        )
    
    # Generate new access token
    access_token_expires = timedelta(minutes=15)
    access_token = create_access_token(
        data={"sub": user.email, "user_id": user.id, "role": user.role.value},
        expires_delta=access_token_expires
    )
    refresh_token = create_refresh_token(
        data={"sub": user.email, "user_id": user.id},
        expires_delta=timedelta(days=7)
    )
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }


@router.post("/setup-2fa", response_model=dict)
async def setup_2fa(
    db: Session = Depends(get_db),
    current_user: User = Depends(lambda: None)  # Will be replaced with actual dependency
):
    # This endpoint would require proper auth dependency
    totp = pyotp.random_base32()
    provisioning_uri = pyotp.TOTP(totp).provisioning_uri(
        name=current_user.email,
        issuer_name=settings.TOTP_ISSUER
    )
    
    return {
        "secret": totp,
        "qr_code_uri": provisioning_uri
    }


@router.post("/verify-2fa", response_model=dict)
async def verify_2fa(
    totp_code: str,
    secret: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(lambda: None)
):
    totp = pyotp.TOTP(secret)
    if not totp.verify(totp_code):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid TOTP code"
        )
    
    # Enable 2FA for user
    current_user.two_factor_enabled = True
    current_user.two_factor_secret = secret
    db.commit()
    
    create_audit_log(db, current_user.id, "2fa_enabled")
    
    return {"message": "Two-factor authentication enabled successfully"}
