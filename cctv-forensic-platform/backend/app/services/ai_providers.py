from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List
import httpx


class AIProvider(ABC):
    """Abstract base class for all AI providers"""
    
    def __init__(
        self,
        api_key: str,
        api_url: str,
        default_model: str,
        temperature: float = 0.3,
        max_tokens: int = 2000,
        timeout: int = 30,
        retry_count: int = 3
    ):
        self.api_key = api_key
        self.api_url = api_url
        self.default_model = default_model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.timeout = timeout
        self.retry_count = retry_count
    
    @abstractmethod
    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """Generate chat completion"""
        pass
    
    @abstractmethod
    async def vision_analysis(
        self,
        image_data: bytes,
        prompt: str,
        model: Optional[str] = None
    ) -> str:
        """Analyze image with vision model"""
        pass
    
    @abstractmethod
    async def health_check(self) -> bool:
        """Check if provider is healthy"""
        pass
    
    @abstractmethod
    async def test_connection(self) -> Dict[str, Any]:
        """Test connection to provider"""
        pass


class OpenRouterProvider(AIProvider):
    """OpenRouter AI Provider"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(
            api_key=config.get("api_key", ""),
            api_url="https://openrouter.ai/api/v1",
            default_model=config.get("default_model", "meta-llama/llama-3.1-70b-instruct"),
            temperature=config.get("temperature", 0.3),
            max_tokens=config.get("max_tokens", 2000),
            timeout=config.get("timeout", 30),
            retry_count=config.get("retry", 3)
        )
    
    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            for attempt in range(self.retry_count):
                try:
                    response = await client.post(
                        f"{self.api_url}/chat/completions",
                        headers={
                            "Authorization": f"Bearer {self.api_key}",
                            "Content-Type": "application/json"
                        },
                        json={
                            "model": model or self.default_model,
                            "messages": messages,
                            "temperature": temperature or self.temperature,
                            "max_tokens": max_tokens or self.max_tokens
                        }
                    )
                    response.raise_for_status()
                    data = response.json()
                    return data["choices"][0]["message"]["content"]
                except Exception as e:
                    if attempt == self.retry_count - 1:
                        raise
                    continue
        return ""
    
    async def vision_analysis(
        self,
        image_data: bytes,
        prompt: str,
        model: Optional[str] = None
    ) -> str:
        # OpenRouter supports vision models
        import base64
        base64_image = base64.b64encode(image_data).decode()
        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}}
                ]
            }
        ]
        return await self.chat_completion(messages, model=model)
    
    async def health_check(self) -> bool:
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(
                    "https://openrouter.ai/api/v1/models",
                    headers={"Authorization": f"Bearer {self.api_key}"}
                )
                return response.status_code == 200
        except:
            return False
    
    async def test_connection(self) -> Dict[str, Any]:
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(
                    "https://openrouter.ai/api/v1/models",
                    headers={"Authorization": f"Bearer {self.api_key}"}
                )
                return {
                    "success": response.status_code == 200,
                    "status_code": response.status_code,
                    "message": "Connection successful" if response.status_code == 200 else "Connection failed"
                }
        except Exception as e:
            return {"success": False, "message": str(e)}


class GroqProvider(AIProvider):
    """Groq AI Provider"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(
            api_key=config.get("api_key", ""),
            api_url="https://api.groq.com/openai/v1",
            default_model=config.get("default_model", "llama-3.1-70b-versatile"),
            temperature=config.get("temperature", 0.3),
            max_tokens=config.get("max_tokens", 2000),
            timeout=config.get("timeout", 30),
            retry_count=config.get("retry", 3)
        )
    
    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            for attempt in range(self.retry_count):
                try:
                    response = await client.post(
                        f"{self.api_url}/chat/completions",
                        headers={
                            "Authorization": f"Bearer {self.api_key}",
                            "Content-Type": "application/json"
                        },
                        json={
                            "model": model or self.default_model,
                            "messages": messages,
                            "temperature": temperature or self.temperature,
                            "max_tokens": max_tokens or self.max_tokens
                        }
                    )
                    response.raise_for_status()
                    data = response.json()
                    return data["choices"][0]["message"]["content"]
                except Exception as e:
                    if attempt == self.retry_count - 1:
                        raise
                    continue
        return ""
    
    async def vision_analysis(
        self,
        image_data: bytes,
        prompt: str,
        model: Optional[str] = None
    ) -> str:
        # Groq currently doesn't support vision, fallback to text analysis
        messages = [{"role": "user", "content": prompt}]
        return await self.chat_completion(messages, model=model)
    
    async def health_check(self) -> bool:
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(
                    f"{self.api_url}/models",
                    headers={"Authorization": f"Bearer {self.api_key}"}
                )
                return response.status_code == 200
        except:
            return False
    
    async def test_connection(self) -> Dict[str, Any]:
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(
                    f"{self.api_url}/models",
                    headers={"Authorization": f"Bearer {self.api_key}"}
                )
                return {
                    "success": response.status_code == 200,
                    "status_code": response.status_code,
                    "message": "Connection successful" if response.status_code == 200 else "Connection failed"
                }
        except Exception as e:
            return {"success": False, "message": str(e)}


class GeminiProvider(AIProvider):
    """Google Gemini AI Provider"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(
            api_key=config.get("api_key", ""),
            api_url="https://generativelanguage.googleapis.com/v1beta",
            default_model=config.get("default_model", "gemini-1.5-pro"),
            temperature=config.get("temperature", 0.3),
            max_tokens=config.get("max_tokens", 2000),
            timeout=config.get("timeout", 30),
            retry_count=config.get("retry", 3)
        )
    
    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            for attempt in range(self.retry_count):
                try:
                    content = "\n".join([m["content"] for m in messages if m["role"] == "user"])
                    response = await client.post(
                        f"{self.api_url}/models/{model or self.default_model}:generateContent",
                        params={"key": self.api_key},
                        json={
                            "contents": [{"parts": [{"text": content}]}],
                            "generationConfig": {
                                "temperature": temperature or self.temperature,
                                "maxOutputTokens": max_tokens or self.max_tokens
                            }
                        }
                    )
                    response.raise_for_status()
                    data = response.json()
                    return data["candidates"][0]["content"]["parts"][0]["text"]
                except Exception as e:
                    if attempt == self.retry_count - 1:
                        raise
                    continue
        return ""
    
    async def vision_analysis(
        self,
        image_data: bytes,
        prompt: str,
        model: Optional[str] = None
    ) -> str:
        import base64
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            for attempt in range(self.retry_count):
                try:
                    base64_image = base64.b64encode(image_data).decode()
                    response = await client.post(
                        f"{self.api_url}/models/{model or self.default_model}:generateContent",
                        params={"key": self.api_key},
                        json={
                            "contents": [{
                                "parts": [
                                    {"text": prompt},
                                    {"inline_data": {"mime_type": "image/jpeg", "data": base64_image}}
                                ]
                            }],
                            "generationConfig": {
                                "temperature": self.temperature,
                                "maxOutputTokens": self.max_tokens
                            }
                        }
                    )
                    response.raise_for_status()
                    data = response.json()
                    return data["candidates"][0]["content"]["parts"][0]["text"]
                except Exception as e:
                    if attempt == self.retry_count - 1:
                        raise
                    continue
        return ""
    
    async def health_check(self) -> bool:
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(
                    f"{self.api_url}/models",
                    params={"key": self.api_key}
                )
                return response.status_code == 200
        except:
            return False
    
    async def test_connection(self) -> Dict[str, Any]:
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(
                    f"{self.api_url}/models",
                    params={"key": self.api_key}
                )
                return {
                    "success": response.status_code == 200,
                    "status_code": response.status_code,
                    "message": "Connection successful" if response.status_code == 200 else "Connection failed"
                }
        except Exception as e:
            return {"success": False, "message": str(e)}


class OpenAIProvider(AIProvider):
    """OpenAI Provider"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(
            api_key=config.get("api_key", ""),
            api_url="https://api.openai.com/v1",
            default_model=config.get("default_model", "gpt-4o"),
            temperature=config.get("temperature", 0.3),
            max_tokens=config.get("max_tokens", 2000),
            timeout=config.get("timeout", 30),
            retry_count=config.get("retry", 3)
        )
    
    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            for attempt in range(self.retry_count):
                try:
                    response = await client.post(
                        f"{self.api_url}/chat/completions",
                        headers={
                            "Authorization": f"Bearer {self.api_key}",
                            "Content-Type": "application/json"
                        },
                        json={
                            "model": model or self.default_model,
                            "messages": messages,
                            "temperature": temperature or self.temperature,
                            "max_tokens": max_tokens or self.max_tokens
                        }
                    )
                    response.raise_for_status()
                    data = response.json()
                    return data["choices"][0]["message"]["content"]
                except Exception as e:
                    if attempt == self.retry_count - 1:
                        raise
                    continue
        return ""
    
    async def vision_analysis(
        self,
        image_data: bytes,
        prompt: str,
        model: Optional[str] = None
    ) -> str:
        import base64
        base64_image = base64.b64encode(image_data).decode()
        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}}
                ]
            }
        ]
        return await self.chat_completion(messages, model=model)
    
    async def health_check(self) -> bool:
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(
                    f"{self.api_url}/models",
                    headers={"Authorization": f"Bearer {self.api_key}"}
                )
                return response.status_code == 200
        except:
            return False
    
    async def test_connection(self) -> Dict[str, Any]:
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(
                    f"{self.api_url}/models",
                    headers={"Authorization": f"Bearer {self.api_key}"}
                )
                return {
                    "success": response.status_code == 200,
                    "status_code": response.status_code,
                    "message": "Connection successful" if response.status_code == 200 else "Connection failed"
                }
        except Exception as e:
            return {"success": False, "message": str(e)}


class OllamaProvider(AIProvider):
    """Ollama Local AI Provider"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(
            api_key="",  # Ollama doesn't require API key
            api_url=config.get("base_url", "http://ollama:11434"),
            default_model=config.get("default_model", "llama3.1"),
            temperature=config.get("temperature", 0.3),
            max_tokens=config.get("max_tokens", 2000),
            timeout=config.get("timeout", 60),
            retry_count=config.get("retry", 3)
        )
    
    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            for attempt in range(self.retry_count):
                try:
                    response = await client.post(
                        f"{self.api_url}/api/chat",
                        json={
                            "model": model or self.default_model,
                            "messages": messages,
                            "stream": False
                        }
                    )
                    response.raise_for_status()
                    data = response.json()
                    return data["message"]["content"]
                except Exception as e:
                    if attempt == self.retry_count - 1:
                        raise
                    continue
        return ""
    
    async def vision_analysis(
        self,
        image_data: bytes,
        prompt: str,
        model: Optional[str] = None
    ) -> str:
        import base64
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            for attempt in range(self.retry_count):
                try:
                    base64_image = base64.b64encode(image_data).decode()
                    response = await client.post(
                        f"{self.api_url}/api/generate",
                        json={
                            "model": model or self.default_model,
                            "prompt": prompt,
                            "images": [base64_image],
                            "stream": False
                        }
                    )
                    response.raise_for_status()
                    data = response.json()
                    return data["response"]
                except Exception as e:
                    if attempt == self.retry_count - 1:
                        raise
                    continue
        return ""
    
    async def health_check(self) -> bool:
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(f"{self.api_url}/api/tags")
                return response.status_code == 200
        except:
            return False
    
    async def test_connection(self) -> Dict[str, Any]:
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(f"{self.api_url}/api/tags")
                return {
                    "success": response.status_code == 200,
                    "status_code": response.status_code,
                    "message": "Connection successful" if response.status_code == 200 else "Connection failed"
                }
        except Exception as e:
            return {"success": False, "message": str(e)}


def get_provider(provider_name: str, config: Dict[str, Any]) -> AIProvider:
    """Factory function to get appropriate provider instance"""
    providers = {
        "openrouter": OpenRouterProvider,
        "groq": GroqProvider,
        "gemini": GeminiProvider,
        "openai": OpenAIProvider,
        "ollama": OllamaProvider
    }
    
    provider_class = providers.get(provider_name.lower())
    if not provider_class:
        raise ValueError(f"Unknown provider: {provider_name}")
    
    return provider_class(config)
