"""
OpenAIProvider — concrete AIProvider implementation.
Implements: complete(), health_check(), list_models().
"""

import httpx
import time
from typing import List, Optional
from app.providers.base import (
    AIProvider, 
    CompletionRequest, 
    CompletionResponse, 
    HealthCheckResult,
    ProviderError
)


class OpenAIProvider(AIProvider):
    async def complete(self, request: CompletionRequest) -> CompletionResponse:
        """Call OpenAI API for completion"""
        start_time = time.time()
        
        headers = {
            "Authorization": f"Bearer {self.config.api_key}",
            "Content-Type": "application/json"
        }
        
        messages = []
        if request.system_prompt:
            messages.append({"role": "system", "content": request.system_prompt})
        messages.append({"role": "user", "content": request.prompt})
        
        payload = {
            "model": request.model or self.config.default_model,
            "messages": messages,
            "temperature": request.temperature or self.config.temperature,
            "max_tokens": request.max_tokens or self.config.max_tokens
        }
        
        try:
            async with httpx.AsyncClient(timeout=self.config.timeout_seconds) as client:
                response = await client.post(
                    f"{self.config.api_url}/chat/completions",
                    headers=headers,
                    json=payload
                )
                response.raise_for_status()
                data = response.json()
                
                latency_ms = int((time.time() - start_time) * 1000)
                
                return CompletionResponse(
                    text=data["choices"][0]["message"]["content"],
                    model_used=data["model"],
                    provider_name=self.config.name,
                    input_tokens=data.get("usage", {}).get("prompt_tokens"),
                    output_tokens=data.get("usage", {}).get("completion_tokens"),
                    latency_ms=latency_ms,
                    raw=data
                )
        except httpx.HTTPError as e:
            raise ProviderError(self.config.name, f"API request failed: {str(e)}", retriable=True)
        except Exception as e:
            raise ProviderError(self.config.name, f"Unexpected error: {str(e)}", retriable=False)

    async def health_check(self) -> HealthCheckResult:
        """Check OpenAI API connectivity"""
        try:
            start_time = time.time()
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(
                    f"{self.config.api_url}/models",
                    headers={"Authorization": f"Bearer {self.config.api_key}"}
                )
                latency_ms = int((time.time() - start_time) * 1000)
                
                if response.status_code == 200:
                    return HealthCheckResult(
                        status="healthy",
                        latency_ms=latency_ms,
                        message="API connection successful"
                    )
                else:
                    return HealthCheckResult(
                        status="degraded",
                        latency_ms=latency_ms,
                        message=f"API returned status {response.status_code}"
                    )
        except Exception as e:
            return HealthCheckResult(
                status="down",
                message=f"Health check failed: {str(e)}"
            )

    async def list_models(self) -> List[str]:
        """List available OpenAI models"""
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(
                    f"{self.config.api_url}/models",
                    headers={"Authorization": f"Bearer {self.config.api_key}"}
                )
                response.raise_for_status()
                data = response.json()
                return [model["id"] for model in data.get("data", [])]
        except Exception as e:
            raise ProviderError(self.config.name, f"Failed to list models: {str(e)}", retriable=True)
