"""
Database Models for CCTV Forensic Platform
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Float, ForeignKey, Text, JSON, Enum as SQLEnum, LargeBinary
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

from ..core.database import Base


class UserRole(enum.Enum):
    """User roles for RBAC"""
    SUPER_ADMIN = "super_admin"
    ADMIN = "admin"
    INVESTIGATOR = "investigator"
    ANALYST = "analyst"
    VIEWER = "viewer"


class SubscriptionPlan(enum.Enum):
    """Subscription plans"""
    FREE = "free"
    BASIC = "basic"
    PROFESSIONAL = "professional"
    ENTERPRISE = "enterprise"


class EvidenceType(enum.Enum):
    """Types of evidence"""
    VIDEO = "video"
    IMAGE = "image"
    FRAME = "frame"
    ENHANCED_IMAGE = "enhanced_image"
    COMPOSITE = "composite"
    DOCUMENT = "document"
    OCR_RESULT = "ocr_result"


class EnhancementType(enum.Enum):
    """Types of image enhancements"""
    SUPER_RESOLUTION = "super_resolution"
    DEBLUR = "deblur"
    SHARPEN = "sharpen"
    DENOISE = "denoise"
    BRIGHTNESS = "brightness"
    CONTRAST = "contrast"
    COLOR_CORRECTION = "color_correction"
    LOW_LIGHT = "low_light"


class User(Base):
    """User model with authentication and 2FA support"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(100), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255))
    
    # Role and permissions
    role = Column(SQLEnum(UserRole), default=UserRole.INVESTIGATOR)
    
    # 2FA
    two_factor_enabled = Column(Boolean, default=False)
    two_factor_secret = Column(String(255))
    
    # Subscription
    subscription_plan = Column(SQLEnum(SubscriptionPlan), default=SubscriptionPlan.FREE)
    subscription_expires_at = Column(DateTime)
    ai_credits = Column(Integer, default=100)
    
    # Status
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    last_login_at = Column(DateTime)
    failed_login_attempts = Column(Integer, default=0)
    locked_until = Column(DateTime)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    cases = relationship("Case", back_populates="owner", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="user")
    refresh_tokens = relationship("RefreshToken", back_populates="user", cascade="all, delete-orphan")


class RefreshToken(Base):
    """Refresh token model for JWT authentication"""
    __tablename__ = "refresh_tokens"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    token_hash = Column(String(255), unique=True, index=True, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    revoked = Column(Boolean, default=False)
    revoked_at = Column(DateTime)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="refresh_tokens")


class Case(Base):
    """Case model for organizing investigations"""
    __tablename__ = "cases"
    
    id = Column(Integer, primary_key=True, index=True)
    case_number = Column(String(100), unique=True, index=True, nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    
    # Owner
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Status
    status = Column(String(50), default="active")  # active, closed, archived
    priority = Column(String(20), default="medium")  # low, medium, high, critical
    
    # Metadata
    metadata = Column(JSON, default=dict)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    closed_at = Column(DateTime)
    
    # Relationships
    owner = relationship("User", back_populates="cases")
    evidence_items = relationship("Evidence", back_populates="case", cascade="all, delete-orphan")
    reports = relationship("Report", back_populates="case", cascade="all, delete-orphan")


class Evidence(Base):
    """Evidence model with chain of custody"""
    __tablename__ = "evidence"
    
    id = Column(Integer, primary_key=True, index=True)
    evidence_id = Column(String(100), unique=True, index=True, nullable=False)
    case_id = Column(Integer, ForeignKey("cases.id"), nullable=False)
    
    # Type and storage
    evidence_type = Column(SQLEnum(EvidenceType), nullable=False)
    original_filename = Column(String(255), nullable=False)
    storage_path = Column(String(500), nullable=False)
    file_size = Column(Integer)
    mime_type = Column(String(100))
    
    # Integrity verification
    sha256_hash = Column(String(64), index=True)
    md5_hash = Column(String(32))
    
    # Metadata
    duration_seconds = Column(Float)  # For videos
    frame_count = Column(Integer)  # For videos
    resolution = Column(String(20))  # e.g., "1920x1080"
    metadata = Column(JSON, default=dict)
    
    # Chain of custody
    uploaded_by = Column(Integer, ForeignKey("users.id"))
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())
    notes = Column(Text)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    case = relationship("Case", back_populates="evidence_items")
    uploader = relationship("User", foreign_keys=[uploaded_by])
    frames = relationship("Frame", back_populates="evidence", cascade="all, delete-orphan")
    enhancements = relationship("Enhancement", back_populates="evidence", cascade="all, delete-orphan")
    custody_records = relationship("CustodyRecord", back_populates="evidence", cascade="all, delete-orphan")


class Frame(Base):
    """Extracted video frame model"""
    __tablename__ = "frames"
    
    id = Column(Integer, primary_key=True, index=True)
    frame_number = Column(Integer, nullable=False)
    evidence_id = Column(Integer, ForeignKey("evidence.id"), nullable=False)
    
    # Storage
    storage_path = Column(String(500), nullable=False)
    thumbnail_path = Column(String(500))
    
    # Timing
    timestamp_seconds = Column(Float)  # Position in original video
    
    # Quality metrics
    blur_score = Column(Float)
    brightness_score = Column(Float)
    contrast_score = Column(Float)
    sharpness_score = Column(Float)
    overall_quality_score = Column(Float)
    
    # Analysis results
    detected_objects = Column(JSON, default=list)  # Person, vehicle, etc.
    tracked_persons = Column(JSON, default=list)  # Person_001, Person_002, etc.
    ocr_results = Column(JSON, default=list)
    
    # Metadata
    is_favorite = Column(Boolean, default=False)
    notes = Column(Text)
    tags = Column(JSON, default=list)
    is_locked = Column(Boolean, default=False)  # Prevent deletion
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    evidence = relationship("Evidence", back_populates="frames")


class Enhancement(Base):
    """Image enhancement log for forensic integrity"""
    __tablename__ = "enhancements"
    
    id = Column(Integer, primary_key=True, index=True)
    evidence_id = Column(Integer, ForeignKey("evidence.id"), nullable=False)
    
    # Enhancement details
    enhancement_type = Column(SQLEnum(EnhancementType), nullable=False)
    original_path = Column(String(500), nullable=False)
    enhanced_path = Column(String(500), nullable=False)
    
    # Parameters used
    parameters = Column(JSON, default=dict)
    
    # Quality metrics
    quality_improvement = Column(Float)
    confidence_score = Column(Float)
    
    # Forensic integrity
    preserves_evidence = Column(Boolean, default=True)
    enhancement_log = Column(Text)  # Detailed log of operations
    
    # Performed by
    performed_by = Column(Integer, ForeignKey("users.id"))
    performed_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    evidence = relationship("Evidence", back_populates="enhancements")
    performer = relationship("User")


class CustodyRecord(Base):
    """Chain of custody records for evidence"""
    __tablename__ = "custody_records"
    
    id = Column(Integer, primary_key=True, index=True)
    evidence_id = Column(Integer, ForeignKey("evidence.id"), nullable=False)
    
    # Custody details
    action = Column(String(100), nullable=False)  # transferred, viewed, copied, enhanced, etc.
    from_user_id = Column(Integer, ForeignKey("users.id"))
    to_user_id = Column(Integer, ForeignKey("users.id"))
    
    # Details
    notes = Column(Text)
    location = Column(String(255))
    reason = Column(String(255))
    
    # Timestamps
    recorded_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    evidence = relationship("Evidence", back_populates="custody_records")
    from_user = relationship("User", foreign_keys=[from_user_id])
    to_user = relationship("User", foreign_keys=[to_user_id])


class Report(Base):
    """Investigation report model"""
    __tablename__ = "reports"
    
    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, ForeignKey("cases.id"), nullable=False)
    
    # Report details
    title = Column(String(255), nullable=False)
    report_type = Column(String(50))  # pdf, csv, json
    storage_path = Column(String(500))
    
    # Content
    summary = Column(Text)
    findings = Column(JSON, default=list)
    evidence_included = Column(JSON, default=list)
    
    # Generated by
    generated_by = Column(Integer, ForeignKey("users.id"))
    generated_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    case = relationship("Case", back_populates="reports")
    generator = relationship("User")


class AuditLog(Base):
    """Audit log for security and compliance"""
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    
    # Action details
    action = Column(String(100), nullable=False)
    resource_type = Column(String(50))
    resource_id = Column(Integer)
    
    # Request details
    ip_address = Column(String(45))
    user_agent = Column(String(255))
    request_method = Column(String(10))
    request_path = Column(String(255))
    
    # Additional data
    metadata = Column(JSON, default=dict)
    success = Column(Boolean, default=True)
    error_message = Column(Text)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="audit_logs")


class AIProviderConfig(Base):
    """AI Provider configuration model"""
    __tablename__ = "ai_provider_configs"
    
    id = Column(Integer, primary_key=True, index=True)
    provider_name = Column(String(50), unique=True, nullable=False)
    
    # Configuration
    api_url = Column(String(500))
    api_key_encrypted = Column(LargeBinary)
    model = Column(String(100))
    temperature = Column(Float, default=0.3)
    max_tokens = Column(Integer, default=4096)
    timeout = Column(Integer, default=60)
    max_retries = Column(Integer, default=3)
    
    # Status
    is_enabled = Column(Boolean, default=True)
    is_healthy = Column(Boolean, default=True)
    last_health_check = Column(DateTime)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class SystemLog(Base):
    """System logs for monitoring"""
    __tablename__ = "system_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Log details
    level = Column(String(20))  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    component = Column(String(100))
    message = Column(Text, nullable=False)
    
    # Context
    metadata = Column(JSON, default=dict)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
