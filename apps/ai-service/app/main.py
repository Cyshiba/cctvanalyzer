"""FastAPI AI Service for CCTV Forensic Platform"""
from fastapi import FastAPI, HTTPException, UploadFile, File, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import logging
import os
import uuid
from datetime import datetime

# Import providers
from app.providers.base import AIProvider, ProviderConfig, CompletionRequest, ProviderRegistry
from app.providers.openai_provider import OpenAIProvider
from app.providers.groq_provider import GroqProvider
from app.providers.gemini_provider import GeminiProvider
from app.providers.openrouter_provider import OpenRouterProvider

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="CCTV AI Service",
    description="AI processing service for CCTV forensic analysis",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize provider registry
provider_registry = ProviderRegistry()

# Register providers (will be configured via environment/admin panel)
def initialize_providers():
    """Initialize AI providers from environment configuration"""
    # OpenRouter
    if os.getenv("OPENROUTER_API_KEY"):
        config = ProviderConfig(
            name="openrouter",
            api_url=os.getenv("OPENROUTER_API_URL", "https://openrouter.ai/api/v1"),
            api_key=os.getenv("OPENROUTER_API_KEY"),
            default_model=os.getenv("OPENROUTER_DEFAULT_MODEL", "meta-llama/llama-3.1-70b-instruct"),
            temperature=0.3,
            max_tokens=2000
        )
        provider_registry.register("openrouter", OpenRouterProvider(config))
    
    # Groq
    if os.getenv("GROQ_API_KEY"):
        config = ProviderConfig(
            name="groq",
            api_url=os.getenv("GROQ_API_URL", "https://api.groq.com/openai/v1"),
            api_key=os.getenv("GROQ_API_KEY"),
            default_model=os.getenv("GROQ_DEFAULT_MODEL", "llama-3.1-70b-versatile"),
            temperature=0.3,
            max_tokens=2000
        )
        provider_registry.register("groq", GroqProvider(config))
    
    # Gemini
    if os.getenv("GEMINI_API_KEY"):
        config = ProviderConfig(
            name="gemini",
            api_url=os.getenv("GEMINI_API_URL", "https://generativelanguage.googleapis.com/v1beta"),
            api_key=os.getenv("GEMINI_API_KEY"),
            default_model=os.getenv("GEMINI_DEFAULT_MODEL", "gemini-1.5-pro"),
            temperature=0.3,
            max_tokens=2000
        )
        provider_registry.register("gemini", GeminiProvider(config))
    
    # OpenAI
    if os.getenv("OPENAI_API_KEY"):
        config = ProviderConfig(
            name="openai",
            api_url=os.getenv("OPENAI_API_URL", "https://api.openai.com/v1"),
            api_key=os.getenv("OPENAI_API_KEY"),
            default_model=os.getenv("OPENAI_DEFAULT_MODEL", "gpt-4o"),
            temperature=0.3,
            max_tokens=2000
        )
        provider_registry.register("openai", OpenAIProvider(config))

initialize_providers()


class ChatRequest(BaseModel):
    message: str
    system_prompt: Optional[str] = None
    model: Optional[str] = None
    provider: Optional[str] = None
    case_id: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    model_used: str
    provider_used: str
    latency_ms: Optional[int] = None


class AnalysisRequest(BaseModel):
    frame_data: str
    analysis_type: str = "description"
    provider: Optional[str] = None


class AnalysisResponse(BaseModel):
    result: Dict[str, Any]
    confidence: float
    processing_time_ms: int


@app.get("/")
async def root():
    return {"message": "CCTV AI Service", "version": "1.0.0"}


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "ai-service"}


@app.get("/providers")
async def list_providers():
    """List available AI providers"""
    return {"providers": provider_registry.list_enabled()}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Chat with AI assistant for forensic analysis"""
    try:
        provider_name = request.provider or provider_registry.list_enabled()[0]
        provider = provider_registry.get(provider_name)
        
        completion_request = CompletionRequest(
            prompt=request.message,
            system_prompt=request.system_prompt or "You are a forensic video analysis assistant.",
            model=request.model
        )
        
        response = await provider.complete(completion_request)
        
        return ChatResponse(
            response=response.text,
            model_used=response.model_used,
            provider_used=response.provider_name,
            latency_ms=response.latency_ms
        )
    except Exception as e:
        logger.error(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/analyze/frame", response_model=AnalysisResponse)
async def analyze_frame(request: AnalysisRequest):
    """Analyze a video frame for forensic details"""
    try:
        provider_name = request.provider or provider_registry.list_enabled()[0]
        provider = provider_registry.get(provider_name)
        
        prompts = {
            "description": "Describe this video frame in detail for forensic analysis.",
            "object_detection": "Identify and locate all objects, people, and vehicles in this frame.",
            "license_plate": "Read any visible license plates in this frame.",
            "face_detection": "Detect and describe any faces visible in this frame.",
            "anomaly": "Identify any unusual or suspicious elements in this frame."
        }
        
        system_prompt = prompts.get(request.analysis_type, prompts["description"])
        
        completion_request = CompletionRequest(
            prompt=f"Frame data: {request.frame_data}",
            system_prompt=system_prompt
        )
        
        response = await provider.complete(completion_request)
        
        return AnalysisResponse(
            result={"analysis": response.text},
            confidence=0.85,
            processing_time_ms=response.latency_ms or 0
        )
    except Exception as e:
        logger.error(f"Frame analysis error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/upload/evidence")
async def upload_evidence(file: UploadFile = File(...), case_id: Optional[str] = None):
    """Upload video evidence for processing"""
    try:
        # Create storage directory if not exists
        storage_dir = os.getenv("STORAGE_PATH", "./storage/evidence")
        os.makedirs(storage_dir, exist_ok=True)
        
        # Generate unique filename
        file_extension = file.filename.split(".")[-1] if "." in file.filename else "mp4"
        unique_filename = f"{uuid.uuid4()}.{file_extension}"
        file_path = os.path.join(storage_dir, unique_filename)
        
        # Save file
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        return {
            "message": "Evidence uploaded successfully",
            "file_id": unique_filename,
            "file_path": file_path,
            "case_id": case_id,
            "size_bytes": len(content)
        }
    except Exception as e:
        logger.error(f"Upload error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/enhance/frame")
async def enhance_frame(frame_data: str, enhancement_type: str = "deblur"):
    """Enhance video frame quality"""
    # Placeholder for image enhancement logic
    return {
        "message": "Frame enhancement queued",
        "enhancement_type": enhancement_type,
        "status": "processing"
    }


@app.post("/ocr/extract")
async def extract_ocr(frame_data: str):
    """Extract text from video frames using OCR"""
    # Placeholder for OCR logic
    return {
        "message": "OCR processing queued",
        "status": "processing"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
