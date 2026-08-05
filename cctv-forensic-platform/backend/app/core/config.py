"""
Core configuration for the CCTV Forensic Platform
"""
from pydantic_settings import BaseSettings
from typing import Optional, List
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Application
    APP_NAME: str = "CCTV Forensic Investigation Platform"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "production"
    
    # Database
    POSTGRES_USER: str = "cctv_admin"
    POSTGRES_PASSWORD: str = "secure_password"
    POSTGRES_DB: str = "cctv_forensic"
    POSTGRES_HOST: str = "postgres"
    POSTGRES_PORT: int = 5432
    
    @property
    def DATABASE_URL(self) -> str:
        return f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
    
    # Redis
    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: str = "redis_password"
    
    @property
    def REDIS_URL(self) -> str:
        return f"redis://:{self.REDIS_PASSWORD}@{self.REDIS_HOST}:{self.REDIS_PORT}/0"
    
    # Celery
    @property
    def CELERY_BROKER_URL(self) -> str:
        return f"redis://:{self.REDIS_PASSWORD}@{self.REDIS_HOST}:{self.REDIS_PORT}/1"
    
    @property
    def CELERY_RESULT_BACKEND(self) -> str:
        return f"redis://:{self.REDIS_PASSWORD}@{self.REDIS_HOST}:{self.REDIS_PORT}/2"
    
    # JWT
    JWT_SECRET: str = "change_this_secret_key_minimum_32_characters"
    JWT_REFRESH_SECRET: str = "change_this_refresh_secret"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_MINUTES: int = 15
    JWT_REFRESH_EXPIRATION_DAYS: int = 7
    
    # AI Providers
    OPENROUTER_API_KEY: Optional[str] = None
    GROQ_API_KEY: Optional[str] = None
    GEMINI_API_KEY: Optional[str] = None
    OPENAI_API_KEY: Optional[str] = None
    OLLAMA_BASE_URL: str = "http://ollama:11434"
    
    # AI Settings
    DEFAULT_AI_PROVIDER: str = "openrouter"
    DEFAULT_MODEL: str = "mistralai/mistral-large"
    TEMPERATURE: float = 0.3
    MAX_TOKENS: int = 4096
    AI_TIMEOUT: int = 60
    AI_MAX_RETRIES: int = 3
    
    # Storage
    STORAGE_TYPE: str = "local"  # local or s3
    STORAGE_PATH: str = "/app/storage"
    
    # S3
    S3_BUCKET: Optional[str] = None
    S3_REGION: Optional[str] = None
    S3_ACCESS_KEY: Optional[str] = None
    S3_SECRET_KEY: Optional[str] = None
    S3_ENDPOINT_URL: Optional[str] = None
    
    # File Upload Limits
    MAX_VIDEO_LENGTH_SECONDS: int = 3600  # 1 hour
    MAX_FILE_SIZE_BYTES: int = 524288000  # 500MB
    ALLOWED_VIDEO_FORMATS: List[str] = ["mp4", "avi", "mov", "mkv", "webm"]
    ALLOWED_IMAGE_FORMATS: List[str] = ["jpg", "jpeg", "png", "bmp", "tiff"]
    
    # Security
    ENABLE_2FA: bool = True
    PASSWORD_MIN_LENGTH: int = 12
    SESSION_TIMEOUT_SECONDS: int = 3600
    MAX_LOGIN_ATTEMPTS: int = 5
    LOCKOUT_DURATION_SECONDS: int = 900
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    RATE_LIMIT_PER_HOUR: int = 1000
    RATE_LIMIT_PER_DAY: int = 10000
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"
    ENABLE_AUDIT_LOGS: bool = True
    
    # Feature Flags
    ENABLE_VIDEO_ANALYSIS: bool = True
    ENABLE_IMAGE_ENHANCEMENT: bool = True
    ENABLE_OCR: bool = True
    ENABLE_AI_CHAT: bool = True
    ENABLE_COMPOSITE_GENERATION: bool = True
    ENABLE_OFFLINE_MODE: bool = False
    
    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:8000",
        "http://127.0.0.1:3000",
    ]
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
