from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any

from ..db.session import get_db
from ..models.tables import AIProvider
from ..services.ai_providers import get_provider

router = APIRouter()


@router.get("/")
async def list_providers(db: Session = Depends(get_db)):
    providers = db.query(AIProvider).all()
    return [
        {
            "id": p.id,
            "name": p.provider_name,
            "is_enabled": p.is_enabled,
            "health_status": p.health_status,
            "default_model": p.default_model
        }
        for p in providers
    ]


@router.get("/{provider_name}/test")
async def test_provider(provider_name: str, db: Session = Depends(get_db)):
    provider_config = db.query(AIProvider).filter(AIProvider.provider_name == provider_name).first()
    if not provider_config:
        raise HTTPException(status_code=404, detail="Provider not found")
    
    config = {
        "api_key": provider_config.api_key,
        "default_model": provider_config.default_model,
        "temperature": provider_config.temperature,
        "max_tokens": provider_config.max_tokens,
        "timeout": provider_config.timeout_seconds,
        "retry": provider_config.retry_count
    }
    
    if provider_name.lower() == "ollama":
        config["base_url"] = provider_config.api_url
    
    try:
        provider = get_provider(provider_name, config)
        result = await provider.test_connection()
        return result
    except Exception as e:
        return {"success": False, "message": str(e)}


@router.post("/{provider_name}/health")
async def check_provider_health(provider_name: str, db: Session = Depends(get_db)):
    provider_config = db.query(AIProvider).filter(AIProvider.provider_name == provider_name).first()
    if not provider_config:
        raise HTTPException(status_code=404, detail="Provider not found")
    
    config = {
        "api_key": provider_config.api_key,
        "default_model": provider_config.default_model,
        "timeout": provider_config.timeout_seconds
    }
    
    if provider_name.lower() == "ollama":
        config["base_url"] = provider_config.api_url
    
    try:
        provider = get_provider(provider_name, config)
        is_healthy = await provider.health_check()
        
        from datetime import datetime
        provider_config.health_status = "healthy" if is_healthy else "unhealthy"
        provider_config.last_health_check = datetime.utcnow()
        db.commit()
        
        return {"healthy": is_healthy}
    except Exception as e:
        return {"healthy": False, "error": str(e)}
