"""
Security utilities for authentication, authorization, and encryption
"""
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from jose import JWTError, jwt
from passlib.context import CryptContext
from pyotp import TOTP
import secrets
import hashlib

from .config import get_settings

settings = get_settings()

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash a password"""
    return pwd_context.hash(password)


def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token"""
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.JWT_EXPIRATION_MINUTES)
    
    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)
    return encoded_jwt


def create_refresh_token(data: Dict[str, Any]) -> str:
    """Create a JWT refresh token"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=settings.JWT_REFRESH_EXPIRATION_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(to_encode, settings.JWT_REFRESH_SECRET, algorithm=settings.JWT_ALGORITHM)
    return encoded_jwt


def decode_token(token: str, is_refresh: bool = False) -> Optional[Dict[str, Any]]:
    """Decode and validate a JWT token"""
    secret = settings.JWT_REFRESH_SECRET if is_refresh else settings.JWT_SECRET
    try:
        payload = jwt.decode(token, secret, algorithms=[settings.JWT_ALGORITHM])
        token_type = payload.get("type")
        expected_type = "refresh" if is_refresh else "access"
        
        if token_type != expected_type:
            return None
            
        return payload
    except JWTError:
        return None


def generate_totp_secret() -> str:
    """Generate a TOTP secret for 2FA"""
    return secrets.token_hex(16)


def verify_totp(secret: str, code: str) -> bool:
    """Verify a TOTP code"""
    try:
        totp = TOTP(secret)
        return totp.verify(code)
    except Exception:
        return False


def get_totp_uri(secret: str, username: str, issuer: str = "CCTV Forensic") -> str:
    """Generate TOTP URI for QR code generation"""
    totp = TOTP(secret)
    return totp.provisioning_uri(name=username, issuer_name=issuer)


def generate_evidence_hash(file_path: str, algorithm: str = "sha256") -> str:
    """Generate hash for evidence file integrity verification"""
    hash_func = getattr(hashlib, algorithm, hashlib.sha256)
    hasher = hash_func()
    
    with open(file_path, 'rb') as f:
        while chunk := f.read(8192):
            hasher.update(chunk)
    
    return hasher.hexdigest()


def verify_evidence_integrity(file_path: str, expected_hash: str, algorithm: str = "sha256") -> bool:
    """Verify evidence file integrity"""
    current_hash = generate_evidence_hash(file_path, algorithm)
    return current_hash == expected_hash


def generate_case_number() -> str:
    """Generate a unique case number"""
    timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    random_suffix = secrets.token_hex(4)
    return f"CASE-{timestamp}-{random_suffix.upper()}"


def generate_evidence_id() -> str:
    """Generate a unique evidence ID"""
    timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S%f")
    random_suffix = secrets.token_hex(6)
    return f"EVD-{timestamp}-{random_suffix.upper()}"
