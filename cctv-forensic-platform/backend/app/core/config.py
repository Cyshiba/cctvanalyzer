import os
from pydantic_settings import BaseSettings
from typing import Optional, List


class Settings(BaseSettings):
    # Database
    POSTGRES_HOST: str = "postgres"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "forensic_admin"
    POSTGRES_USER: str = "forensic_user"
    POSTGRES_PASSWORD: str = "Forensic@Secure2024!"
    
    @property
    def DATABASE_URL(self) -> str:
        return f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
    
    # Redis
    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379
    
    @property
    def REDIS_URL(self) -> str:
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/0"
    
    # Security
    JWT_SECRET: str = "your-super-secret-jwt-key-change-in-production-min-32-chars"
    JWT_EXPIRY: str = "15m"
    REFRESH_TOKEN_EXPIRY: str = "7d"
    SECRET_KEY: str = "your-secret-key-for-password-hashing-min-32-characters"
    ALGORITHM: str = "HS256"
    
    # AI Providers - OpenRouter
    OPENROUTER_API_KEY: Optional[str] = None
    OPENROUTER_ENABLED: bool = True
    OPENROUTER_DEFAULT_MODEL: str = "meta-llama/llama-3.1-70b-instruct"
    OPENROUTER_TEMPERATURE: float = 0.3
    OPENROUTER_MAX_TOKENS: int = 2000
    OPENROUTER_TIMEOUT: int = 30
    OPENROUTER_RETRY: int = 3
    
    # AI Providers - Groq
    GROQ_API_KEY: Optional[str] = None
    GROQ_ENABLED: bool = True
    GROQ_DEFAULT_MODEL: str = "llama-3.1-70b-versatile"
    GROQ_TEMPERATURE: float = 0.3
    GROQ_MAX_TOKENS: int = 2000
    GROQ_TIMEOUT: int = 30
    GROQ_RETRY: int = 3
    
    # AI Providers - Gemini
    GEMINI_API_KEY: Optional[str] = None
    GEMINI_ENABLED: bool = True
    GEMINI_DEFAULT_MODEL: str = "gemini-1.5-pro"
    GEMINI_TEMPERATURE: float = 0.3
    GEMINI_MAX_TOKENS: int = 2000
    GEMINI_TIMEOUT: int = 30
    GEMINI_RETRY: int = 3
    
    # AI Providers - OpenAI
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_ENABLED: bool = True
    OPENAI_DEFAULT_MODEL: str = "gpt-4o"
    OPENAI_TEMPERATURE: float = 0.3
    OPENAI_MAX_TOKENS: int = 2000
    OPENAI_TIMEOUT: int = 30
    OPENAI_RETRY: int = 3
    
    # AI Providers - Ollama
    OLLAMA_ENABLED: bool = False
    OLLAMA_BASE_URL: str = "http://ollama:11434"
    OLLAMA_DEFAULT_MODEL: str = "llama3.1"
    OLLAMA_TEMPERATURE: float = 0.3
    OLLAMA_MAX_TOKENS: int = 2000
    OLLAMA_TIMEOUT: int = 60
    OLLAMA_RETRY: int = 3
    
    # Celery
    CELERY_BROKER_URL: str = "redis://redis:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://redis:6379/0"
    CELERY_CONCURRENCY: int = 4
    CELERY_TASK_TIME_LIMIT: int = 3600
    
    # Storage
    STORAGE_TYPE: str = "local"
    STORAGE_PATH: str = "/app/storage"
    MAX_UPLOAD_SIZE_MB: int = 5000
    
    # Logging
    LOG_LEVEL: str = "INFO"
    
    # 2FA
    TOTP_ISSUER: str = "CCTVForensicPlatform"
    TOTP_DIGITS: int = 6
    TOTP_PERIOD: int = 30
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
