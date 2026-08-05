"""
Pydantic schemas for API request/response validation
"""
from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


# ============================================
# Authentication Schemas
# ============================================

class RegisterRequest(BaseModel):
    """User registration request"""
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=100)
    password: str = Field(..., min_length=12)
    full_name: Optional[str] = None


class LoginRequest(BaseModel):
    """User login request"""
    identifier: str  # Can be email or username
    password: str
    totp_code: Optional[str] = Field(None, min_length=6, max_length=6)


class TokenResponse(BaseModel):
    """Token response"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class RefreshTokenRequest(BaseModel):
    """Refresh token request"""
    refresh_token: str


class Enable2FARequest(BaseModel):
    """Enable 2FA request"""
    pass


class Verify2FARequest(BaseModel):
    """Verify 2FA code request"""
    code: str = Field(..., min_length=6, max_length=6)


class UserResponse(BaseModel):
    """User response schema"""
    id: int
    email: EmailStr
    username: str
    full_name: Optional[str] = None
    role: str
    two_factor_enabled: bool
    subscription_plan: str
    ai_credits: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============================================
# Case Schemas
# ============================================

class CaseCreate(BaseModel):
    """Create case request"""
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    priority: str = "medium"
    metadata: Optional[Dict[str, Any]] = None


class CaseUpdate(BaseModel):
    """Update case request"""
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class CaseResponse(BaseModel):
    """Case response schema"""
    id: int
    case_number: str
    title: str
    description: Optional[str]
    owner_id: int
    status: str
    priority: str
    metadata: Optional[Dict[str, Any]]
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


# ============================================
# Evidence Schemas
# ============================================

class EvidenceType(str, Enum):
    VIDEO = "video"
    IMAGE = "image"
    FRAME = "frame"
    ENHANCED_IMAGE = "enhanced_image"
    COMPOSITE = "composite"
    DOCUMENT = "document"


class EvidenceCreate(BaseModel):
    """Create evidence request"""
    case_id: int
    evidence_type: EvidenceType
    original_filename: str
    notes: Optional[str] = None


class EvidenceResponse(BaseModel):
    """Evidence response schema"""
    id: int
    evidence_id: str
    case_id: int
    evidence_type: str
    original_filename: str
    storage_path: str
    file_size: Optional[int]
    sha256_hash: Optional[str]
    md5_hash: Optional[str]
    duration_seconds: Optional[float]
    frame_count: Optional[int]
    resolution: Optional[str]
    uploaded_by: Optional[int]
    uploaded_at: datetime
    notes: Optional[str]
    
    class Config:
        from_attributes = True


# ============================================
# Frame Schemas
# ============================================

class FrameExtractionMode(str, Enum):
    AUTOMATIC = "automatic"
    MANUAL = "manual"


class AutomaticExtractionConfig(BaseModel):
    """Automatic frame extraction configuration"""
    fps: Optional[float] = None  # Original, 1, 2, 5, 10, 15, 25
    every_nth_frame: Optional[int] = None
    time_interval_seconds: Optional[float] = None
    remove_duplicates: bool = True
    remove_blurry: bool = True
    motion_based: bool = False
    person_only: bool = False
    vehicle_only: bool = False


class ManualExtractionConfig(BaseModel):
    """Manual frame extraction configuration"""
    frame_numbers: List[int]
    timestamp_ranges: Optional[List[Dict[str, float]]] = None


class FrameExtractRequest(BaseModel):
    """Frame extraction request"""
    evidence_id: int
    mode: FrameExtractionMode
    automatic_config: Optional[AutomaticExtractionConfig] = None
    manual_config: Optional[ManualExtractionConfig] = None


class FrameResponse(BaseModel):
    """Frame response schema"""
    id: int
    frame_number: int
    evidence_id: int
    storage_path: str
    thumbnail_path: Optional[str]
    timestamp_seconds: float
    blur_score: Optional[float]
    brightness_score: Optional[float]
    sharpness_score: Optional[float]
    overall_quality_score: Optional[float]
    detected_objects: Optional[List[Dict[str, Any]]]
    tracked_persons: Optional[List[str]]
    ocr_results: Optional[List[Dict[str, Any]]]
    is_favorite: bool
    notes: Optional[str]
    tags: Optional[List[str]]
    is_locked: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============================================
# Analysis Schemas
# ============================================

class AnalysisRequest(BaseModel):
    """Analysis request for frames or images"""
    evidence_id: Optional[int] = None
    frame_ids: Optional[List[int]] = None
    detect_persons: bool = True
    detect_faces: bool = True
    detect_vehicles: bool = True
    detect_number_plates: bool = True
    detect_objects: bool = True
    track_persons: bool = True


class AnalysisResponse(BaseModel):
    """Analysis response schema"""
    total_frames: int
    analyzed_frames: int
    persons_detected: int
    faces_detected: int
    vehicles_detected: int
    number_plates_detected: int
    objects_detected: List[Dict[str, Any]]
    timeline: List[Dict[str, Any]]
    best_frames: List[int]


# ============================================
# Enhancement Schemas
# ============================================

class EnhancementType(str, Enum):
    SUPER_RESOLUTION = "super_resolution"
    DEBLUR = "deblur"
    SHARPEN = "sharpen"
    DENOISE = "denoise"
    BRIGHTNESS = "brightness"
    CONTRAST = "contrast"
    COLOR_CORRECTION = "color_correction"
    LOW_LIGHT = "low_light"


class EnhancementRequest(BaseModel):
    """Image enhancement request"""
    frame_id: Optional[int] = None
    evidence_id: Optional[int] = None
    enhancement_type: EnhancementType
    parameters: Optional[Dict[str, Any]] = None
    preserve_original: bool = True


class EnhancementResponse(BaseModel):
    """Enhancement response schema"""
    id: int
    enhancement_type: str
    original_path: str
    enhanced_path: str
    parameters: Dict[str, Any]
    quality_improvement: Optional[float]
    confidence_score: Optional[float]
    preserves_evidence: bool
    performed_by: Optional[int]
    performed_at: datetime
    
    class Config:
        from_attributes = True


class CompositeRequest(BaseModel):
    """Composite image generation request"""
    person_id: str  # e.g., "Person_001"
    frame_ids: List[int]
    composite_type: str = "face"  # face or body
    align_faces: bool = True


class CompositeResponse(BaseModel):
    """Composite image response schema"""
    composite_path: str
    quality_score: float
    confidence_score: float
    frames_used: List[int]
    generated_at: datetime


# ============================================
# OCR Schemas
# ============================================

class OCRRequest(BaseModel):
    """OCR request"""
    frame_id: Optional[int] = None
    image_path: Optional[str] = None
    detect_number_plates: bool = True
    detect_text: bool = True


class OCRResult(BaseModel):
    """OCR result schema"""
    text: str
    confidence: float
    bounding_box: List[List[int]]
    type: str  # number_plate, text, etc.


class OCRResponse(BaseModel):
    """OCR response schema"""
    results: List[OCRResult]
    processed_at: datetime


# ============================================
# AI Chat Schemas
# ============================================

class ChatMessage(BaseModel):
    """Chat message"""
    role: str  # user, assistant, system
    content: str


class ChatRequest(BaseModel):
    """AI chat request"""
    case_id: Optional[int] = None
    evidence_id: Optional[int] = None
    messages: List[ChatMessage]
    provider: Optional[str] = None
    model: Optional[str] = None


class ChatResponse(BaseModel):
    """AI chat response"""
    response: str
    model: str
    usage: Dict[str, int]
    finish_reason: str


# ============================================
# Report Schemas
# ============================================

class ReportFormat(str, Enum):
    PDF = "pdf"
    CSV = "csv"
    JSON = "json"


class ReportGenerateRequest(BaseModel):
    """Report generation request"""
    case_id: int
    title: str
    report_format: ReportFormat
    include_timeline: bool = True
    include_evidence: bool = True
    include_best_frames: bool = True
    include_composite: bool = False
    include_enhancement_logs: bool = True


class ReportResponse(BaseModel):
    """Report response schema"""
    id: int
    case_id: int
    title: str
    report_type: str
    storage_path: Optional[str]
    summary: Optional[str]
    generated_by: Optional[int]
    generated_at: datetime
    
    class Config:
        from_attributes = True


# ============================================
# Admin Schemas
# ============================================

class ProviderConfigUpdate(BaseModel):
    """AI Provider configuration update"""
    api_url: Optional[str] = None
    api_key: Optional[str] = None
    model: Optional[str] = None
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None
    timeout: Optional[int] = None
    max_retries: Optional[int] = None
    is_enabled: Optional[bool] = None


class ProviderStatus(BaseModel):
    """AI Provider status"""
    name: str
    is_enabled: bool
    is_healthy: bool
    last_health_check: Optional[datetime]
    model: str


class UsageStats(BaseModel):
    """Usage statistics"""
    total_users: int
    active_users: int
    total_cases: int
    total_evidence: int
    total_frames: int
    ai_credits_used: int
    storage_used_bytes: int


# ============================================
# Search Schemas
# ============================================

class SearchRequest(BaseModel):
    """Search request"""
    case_id: Optional[int] = None
    person_id: Optional[str] = None
    vehicle: Optional[str] = None
    clothing_color: Optional[str] = None
    has_helmet: Optional[bool] = None
    has_bag: Optional[bool] = None
    has_weapon: Optional[bool] = None
    number_plate: Optional[str] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    time_from: Optional[str] = None
    time_to: Optional[str] = None


class SearchResult(BaseModel):
    """Search result"""
    frame_id: int
    evidence_id: int
    case_id: int
    timestamp_seconds: float
    matched_criteria: List[str]
    thumbnail_path: Optional[str]
