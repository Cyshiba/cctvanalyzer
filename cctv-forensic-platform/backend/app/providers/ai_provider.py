"""
AI Provider Interface and Implementations

This module provides a modular interface for multiple AI providers.
Business logic never depends on a specific AI provider.
"""
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List, Union
from dataclasses import dataclass
import httpx
import asyncio


@dataclass
class AIProviderConfig:
    """Configuration for AI providers"""
    api_url: str
    api_key: str
    model: str
    temperature: float = 0.3
    max_tokens: int = 4096
    timeout: int = 60
    max_retries: int = 3


@dataclass
class AIResponse:
    """Standardized AI response"""
    content: str
    model: str
    usage: Dict[str, int]
    finish_reason: str
    raw_response: Dict[str, Any]


class AIProviderError(Exception):
    """Base exception for AI provider errors"""
    pass


class AIProviderTimeout(AIProviderError):
    """Timeout error for AI provider requests"""
    pass


class AIProviderRateLimit(AIProviderError):
    """Rate limit error for AI provider requests"""
    pass


class AIProviderAuthenticationError(AIProviderError):
    """Authentication error for AI provider requests"""
    pass


class BaseAIProvider(ABC):
    """Abstract base class for all AI providers"""
    
    def __init__(self, config: AIProviderConfig):
        self.config = config
        self._client: Optional[httpx.AsyncClient] = None
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Return provider name"""
        pass
    
    @abstractmethod
    async def _prepare_request(self, messages: List[Dict[str, str]], **kwargs) -> Dict[str, Any]:
        """Prepare request payload for the specific provider"""
        pass
    
    @abstractmethod
    async def _parse_response(self, response: httpx.Response) -> AIResponse:
        """Parse response from the specific provider"""
        pass
    
    async def _get_client(self) -> httpx.AsyncClient:
        """Get or create HTTP client"""
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                timeout=httpx.Timeout(self.config.timeout),
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {self.config.api_key}",
                }
            )
        return self._client
    
    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        **kwargs
    ) -> AIResponse:
        """
        Send chat completion request with retry logic
        
        Args:
            messages: List of message dictionaries with 'role' and 'content'
            **kwargs: Additional provider-specific parameters
            
        Returns:
            AIResponse object with standardized format
        """
        retries = 0
        last_error = None
        
        while retries < self.config.max_retries:
            try:
                client = await self._get_client()
                payload = await self._prepare_request(messages, **kwargs)
                
                response = await client.post(
                    self.config.api_url,
                    json=payload
                )
                
                if response.status_code == 429:
                    raise AIProviderRateLimit("Rate limit exceeded")
                
                if response.status_code == 401:
                    raise AIProviderAuthenticationError("Invalid API key")
                
                response.raise_for_status()
                
                return await self._parse_response(response)
                
            except asyncio.TimeoutError:
                last_error = AIProviderTimeout("Request timed out")
                retries += 1
                await asyncio.sleep(2 ** retries)  # Exponential backoff
                
            except AIProviderRateLimit as e:
                last_error = e
                retries += 1
                await asyncio.sleep(2 ** retries * 2)  # Longer wait for rate limits
                
            except httpx.HTTPStatusError as e:
                if e.response.status_code >= 500:
                    last_error = AIProviderError(f"Server error: {e}")
                    retries += 1
                    await asyncio.sleep(2 ** retries)
                else:
                    raise AIProviderError(f"HTTP error: {e}")
                    
            except Exception as e:
                last_error = AIProviderError(f"Unexpected error: {e}")
                retries += 1
                await asyncio.sleep(2 ** retries)
        
        raise AIProviderError(f"Max retries exceeded. Last error: {last_error}")
    
    async def health_check(self) -> bool:
        """Check if the provider is healthy"""
        try:
            client = await self._get_client()
            # Simple test request
            test_messages = [{"role": "user", "content": "Hello"}]
            payload = await self._prepare_request(test_messages, max_tokens=5)
            
            response = await client.post(
                self.config.api_url,
                json=payload,
                timeout=httpx.Timeout(10)
            )
            
            return response.status_code in [200, 201]
        except Exception:
            return False
    
    async def close(self):
        """Close the HTTP client"""
        if self._client and not self._client.is_closed:
            await self._client.aclose()


class OpenRouterProvider(BaseAIProvider):
    """OpenRouter AI provider"""
    
    @property
    def name(self) -> str:
        return "openrouter"
    
    async def _prepare_request(self, messages: List[Dict[str, str]], **kwargs) -> Dict[str, Any]:
        return {
            "model": self.config.model,
            "messages": messages,
            "temperature": kwargs.get("temperature", self.config.temperature),
            "max_tokens": kwargs.get("max_tokens", self.config.max_tokens),
        }
    
    async def _parse_response(self, response: httpx.Response) -> AIResponse:
        data = response.json()
        return AIResponse(
            content=data["choices"][0]["message"]["content"],
            model=data.get("model", self.config.model),
            usage=data.get("usage", {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}),
            finish_reason=data["choices"][0].get("finish_reason", "stop"),
            raw_response=data
        )


class GroqProvider(BaseAIProvider):
    """Groq AI provider"""
    
    @property
    def name(self) -> str:
        return "groq"
    
    async def _prepare_request(self, messages: List[Dict[str, str]], **kwargs) -> Dict[str, Any]:
        return {
            "model": self.config.model,
            "messages": messages,
            "temperature": kwargs.get("temperature", self.config.temperature),
            "max_tokens": kwargs.get("max_tokens", self.config.max_tokens),
        }
    
    async def _parse_response(self, response: httpx.Response) -> AIResponse:
        data = response.json()
        return AIResponse(
            content=data["choices"][0]["message"]["content"],
            model=data.get("model", self.config.model),
            usage=data.get("usage", {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}),
            finish_reason=data["choices"][0].get("finish_reason", "stop"),
            raw_response=data
        )


class GeminiProvider(BaseAIProvider):
    """Google Gemini AI provider"""
    
    @property
    def name(self) -> str:
        return "gemini"
    
    async def _prepare_request(self, messages: List[Dict[str, str]], **kwargs) -> Dict[str, Any]:
        # Convert messages to Gemini format
        contents = []
        for msg in messages:
            role = msg["role"]
            if role == "assistant":
                role = "model"
            contents.append({"role": role, "parts": [{"text": msg["content"]}]})
        
        return {
            "contents": contents,
            "generationConfig": {
                "temperature": kwargs.get("temperature", self.config.temperature),
                "maxOutputTokens": kwargs.get("max_tokens", self.config.max_tokens),
            }
        }
    
    async def _parse_response(self, response: httpx.Response) -> AIResponse:
        data = response.json()
        content = ""
        if "candidates" in data and len(data["candidates"]) > 0:
            content = data["candidates"][0]["content"]["parts"][0]["text"]
        
        return AIResponse(
            content=content,
            model=self.config.model,
            usage={"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
            finish_reason="stop",
            raw_response=data
        )


class OpenAIProvider(BaseAIProvider):
    """OpenAI GPT provider"""
    
    @property
    def name(self) -> str:
        return "openai"
    
    async def _prepare_request(self, messages: List[Dict[str, str]], **kwargs) -> Dict[str, Any]:
        return {
            "model": self.config.model,
            "messages": messages,
            "temperature": kwargs.get("temperature", self.config.temperature),
            "max_tokens": kwargs.get("max_tokens", self.config.max_tokens),
        }
    
    async def _parse_response(self, response: httpx.Response) -> AIResponse:
        data = response.json()
        return AIResponse(
            content=data["choices"][0]["message"]["content"],
            model=data.get("model", self.config.model),
            usage=data.get("usage", {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}),
            finish_reason=data["choices"][0].get("finish_reason", "stop"),
            raw_response=data
        )


class OllamaProvider(BaseAIProvider):
    """Ollama local AI provider (offline mode)"""
    
    @property
    def name(self) -> str:
        return "ollama"
    
    async def _prepare_request(self, messages: List[Dict[str, str]], **kwargs) -> Dict[str, Any]:
        # Convert messages to Ollama format
        prompt = ""
        for msg in messages:
            role = msg["role"].capitalize()
            prompt += f"{role}: {msg['content']}\n"
        prompt += "Assistant:"
        
        return {
            "model": self.config.model,
            "prompt": prompt,
            "options": {
                "temperature": kwargs.get("temperature", self.config.temperature),
                "num_predict": kwargs.get("max_tokens", self.config.max_tokens),
            },
            "stream": False
        }
    
    async def _parse_response(self, response: httpx.Response) -> AIResponse:
        data = response.json()
        return AIResponse(
            content=data.get("response", ""),
            model=data.get("model", self.config.model),
            usage={
                "prompt_tokens": data.get("prompt_eval_count", 0),
                "completion_tokens": data.get("eval_count", 0),
                "total_tokens": data.get("prompt_eval_count", 0) + data.get("eval_count", 0)
            },
            finish_reason="stop" if not data.get("done", True) else "length",
            raw_response=data
        )


class AIProviderFactory:
    """Factory for creating AI provider instances"""
    
    _providers = {
        "openrouter": OpenRouterProvider,
        "groq": GroqProvider,
        "gemini": GeminiProvider,
        "openai": OpenAIProvider,
        "ollama": OllamaProvider,
    }
    
    @classmethod
    def create(cls, provider_name: str, config: AIProviderConfig) -> BaseAIProvider:
        """Create an AI provider instance"""
        provider_class = cls._providers.get(provider_name.lower())
        if not provider_class:
            raise ValueError(f"Unknown provider: {provider_name}")
        return provider_class(config)
    
    @classmethod
    def get_available_providers(cls) -> List[str]:
        """Get list of available provider names"""
        return list(cls._providers.keys())
