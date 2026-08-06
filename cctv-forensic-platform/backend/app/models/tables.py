from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Float, JSON, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from ..db.session import Base


class UserRole(str, enum.Enum):
    SUPER_ADMIN = "super_admin"
    ADMIN = "admin"
    INVESTIGATOR = "investigator"
    ANALYST = "analyst"
    VIEWER = "viewer"


class SubscriptionPlan(str, enum.Enum):
    FREE = "free"
    BASIC = "basic"
    PROFESSIONAL = "professional"
    ENTERPRISE = "enterprise"


class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255))
    role = Column(SQLEnum(UserRole), default=UserRole.INVESTIGATOR)
    subscription_plan = Column(SQLEnum(SubscriptionPlan), default=SubscriptionPlan.FREE)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    two_factor_enabled = Column(Boolean, default=False)
    two_factor_secret = Column(String(255))
    ai_credits = Column(Integer, default=10)
    storage_used_gb = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = Column(DateTime)
    
    cases = relationship("Case", back_populates="owner", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="user")


class Case(Base):
    __tablename__ = "cases"
    
    id = Column(Integer, primary_key=True, index=True)
    case_number = Column(String(100), unique=True, index=True, nullable=False)
    title = Column(String(500), nullable=False)
    description = Column(Text)
    status = Column(String(50), default="active")
    priority = Column(String(50), default="medium")
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    closed_at = Column(DateTime)
    
    owner = relationship("User", back_populates="cases")
    evidence_items = relationship("Evidence", back_populates="case", cascade="all, delete-orphan")
    chain_of_custody = relationship("ChainOfCustody", back_populates="case")


class Evidence(Base):
    __tablename__ = "evidence"
    
    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, ForeignKey("cases.id"), nullable=False)
    name = Column(String(500), nullable=False)
    description = Column(Text)
    evidence_type = Column(String(50))  # video, image, document
    file_path = Column(String(1000), nullable=False)
    original_hash_sha256 = Column(String(64))
    original_hash_md5 = Column(String(32))
    file_size_bytes = Column(BigInteger)
    duration_seconds = Column(Float)  # for videos
    frame_count = Column(Integer)
    resolution = Column(String(50))
    upload_timestamp = Column(DateTime, default=datetime.utcnow)
    uploaded_by = Column(Integer, ForeignKey("users.id"))
    metadata_json = Column(JSON)
    is_processed = Column(Boolean, default=False)
    
    case = relationship("Case", back_populates="evidence_items")
    frames = relationship("Frame", back_populates="evidence", cascade="all, delete-orphan")
    enhancements = relationship("Enhancement", back_populates="evidence")
    custody_records = relationship("ChainOfCustody", back_populates="evidence")


class Frame(Base):
    __tablename__ = "frames"
    
    id = Column(Integer, primary_key=True, index=True)
    evidence_id = Column(Integer, ForeignKey("evidence.id"), nullable=False)
    frame_number = Column(Integer, nullable=False)
    timestamp_seconds = Column(Float)
    file_path = Column(String(1000), nullable=False)
    thumbnail_path = Column(String(1000))
    hash_sha256 = Column(String(64))
    is_key_frame = Column(Boolean, default=False)
    quality_score = Column(Float)
    blur_score = Column(Float)
    brightness = Column(Float)
    sharpness = Column(Float)
    detected_objects = Column(JSON)  # {persons: [], vehicles: [], etc}
    tracked_persons = Column(JSON)  # {Person_001: {...}, Person_002: {...}}
    notes = Column(Text)
    is_favorite = Column(Boolean, default=False)
    is_locked = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    evidence = relationship("Evidence", back_populates="frames")
    ocr_results = relationship("OCRResult", back_populates="frame")


class Enhancement(Base):
    __tablename__ = "enhancements"
    
    id = Column(Integer, primary_key=True, index=True)
    frame_id = Column(Integer, ForeignKey("frames.id"), nullable=False)
    enhancement_type = Column(String(100))  # super_resolution, deblur, sharpen, denoise, etc
    parameters = Column(JSON)
    original_frame_path = Column(String(1000), nullable=False)
    enhanced_frame_path = Column(String(1000), nullable=False)
    quality_improvement = Column(Float)
    processing_time_ms = Column(Integer)
    ai_model_used = Column(String(255))
    forensic_integrity_verified = Column(Boolean, default=True)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    created_by = Column(Integer, ForeignKey("users.id"))
    
    evidence = relationship("Evidence", back_populates="enhancements")


class OCRResult(Base):
    __tablename__ = "ocr_results"
    
    id = Column(Integer, primary_key=True, index=True)
    frame_id = Column(Integer, ForeignKey("frames.id"), nullable=False)
    text_content = Column(Text, nullable=False)
    confidence = Column(Float)
    bounding_box = Column(JSON)  # {x, y, width, height}
    text_type = Column(String(50))  # license_plate, sign_board, document, etc
    created_at = Column(DateTime, default=datetime.utcnow)
    
    frame = relationship("Frame", back_populates="ocr_results")


class ChainOfCustody(Base):
    __tablename__ = "chain_of_custody"
    
    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, ForeignKey("cases.id"), nullable=False)
    evidence_id = Column(Integer, ForeignKey("evidence.id"), nullable=False)
    action = Column(String(100), nullable=False)  # collected, transferred, analyzed, stored, etc
    performed_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    location = Column(String(500))
    notes = Column(Text)
    signature_hash = Column(String(64))  # SHA256 of custody record
    
    case = relationship("Case", back_populates="chain_of_custody")
    evidence = relationship("Evidence", back_populates="custody_records")


class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    action = Column(String(100), nullable=False)
    resource_type = Column(String(50))
    resource_id = Column(Integer)
    ip_address = Column(String(45))
    user_agent = Column(String(500))
    details = Column(JSON)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    user = relationship("User", back_populates="audit_logs")


class AIProvider(Base):
    __tablename__ = "ai_providers"
    
    id = Column(Integer, primary_key=True, index=True)
    provider_name = Column(String(100), unique=True, nullable=False)  # openrouter, groq, gemini, openai, ollama
    api_url = Column(String(500))
    api_key = Column(String(500))
    default_model = Column(String(255))
    temperature = Column(Float, default=0.3)
    max_tokens = Column(Integer, default=2000)
    timeout_seconds = Column(Integer, default=30)
    retry_count = Column(Integer, default=3)
    is_enabled = Column(Boolean, default=True)
    health_status = Column(String(50), default="unknown")
    last_health_check = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class SystemLog(Base):
    __tablename__ = "system_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    log_level = Column(String(20), default="INFO")
    message = Column(Text, nullable=False)
    source = Column(String(100))
    details = Column(JSON)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
