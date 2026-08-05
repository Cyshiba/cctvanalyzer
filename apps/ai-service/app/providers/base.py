"""
AIProvider — abstract interface for all AI backends.

Business logic (frame_analysis, chat, ocr, reports, etc.) must depend ONLY
on this interface, never on a concrete provider. The concrete provider used
at runtime is resolved by ProviderRegistry from Admin Panel > API Providers
configuration (DB-backed), with .env values as bootstrap defaults only.

Concrete implementations to add in Phase 1 build-out:
    OpenRouterProvider, GroqProvider, GeminiProvider, OpenAIProvider
Future-ready (Phase 6):
    OllamaProvider, VLLMProvider, LocalAIProvider, LMStudioProvider
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Optional


@dataclass
class ProviderConfig:
    name: str
    api_url: str
    api_key: str
    default_model: str
    temperature: float = 0.2
    max_tokens: int = 2048
    timeout_seconds: int = 30
    max_retries: int = 2
    enabled: bool = True


@dataclass
class CompletionRequest:
    prompt: str
    system_prompt: Optional[str] = None
    model: Optional[str] = None          # overrides config.default_model
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None
    images: Optional[list[bytes]] = None  # for vision-capable calls
    metadata: Optional[dict[str, Any]] = None  # case_id, frame_id, etc. for audit


@dataclass
class CompletionResponse:
    text: str
    model_used: str
    provider_name: str
    input_tokens: Optional[int] = None
    output_tokens: Optional[int] = None
    latency_ms: Optional[int] = None
    raw: Optional[dict[str, Any]] = None


class ProviderHealthStatus:
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    DOWN = "down"


@dataclass
class HealthCheckResult:
    status: str  # ProviderHealthStatus
    latency_ms: Optional[int] = None
    message: Optional[str] = None


class AIProvider(ABC):
    """Every provider (cloud or local) implements this contract."""

    def __init__(self, config: ProviderConfig):
        self.config = config

    @abstractmethod
    async def complete(self, request: CompletionRequest) -> CompletionResponse:
        """Run a text/vision completion. Must raise ProviderError on failure
        (never silently fabricate output)."""
        raise NotImplementedError

    @abstractmethod
    async def health_check(self) -> HealthCheckResult:
        """Cheap connectivity/auth check used by admin 'Test Connection' and
        background health monitoring."""
        raise NotImplementedError

    @abstractmethod
    async def list_models(self) -> list[str]:
        """Return models available from this provider, for admin model picker."""
        raise NotImplementedError


class ProviderError(Exception):
    """Raised on any provider failure. Callers must handle this explicitly —
    never fall back to inventing a response."""

    def __init__(self, provider_name: str, message: str, retriable: bool = True):
        self.provider_name = provider_name
        self.retriable = retriable
        super().__init__(f"[{provider_name}] {message}")


class ProviderRegistry:
    """
    Resolves the active provider(s) at call time from admin configuration.
    Concrete wiring (DB-backed config load, per-task provider selection,
    Ollama fallback chain) implemented in Phase 1/Phase 6 build-out.
    """

    def __init__(self):
        self._providers: dict[str, AIProvider] = {}

    def register(self, name: str, provider: AIProvider) -> None:
        self._providers[name] = provider

    def get(self, name: str) -> AIProvider:
        if name not in self._providers:
            raise ProviderError(name, "provider not registered or disabled", retriable=False)
        return self._providers[name]

    def list_enabled(self) -> list[str]:
        return [name for name, p in self._providers.items() if p.config.enabled]
