"""
OllamaProvider — future-ready local inference provider (Phase 6).
Same AIProvider contract as cloud providers; enables offline mode and
cloud->local automatic fallback.
"""

from app.providers.base import AIProvider, CompletionRequest, CompletionResponse, HealthCheckResult


class OllamaProvider(AIProvider):
    async def complete(self, request: CompletionRequest) -> CompletionResponse:
        raise NotImplementedError("Implement ollama local inference in Phase 6")

    async def health_check(self) -> HealthCheckResult:
        raise NotImplementedError("Implement ollama health check in Phase 6")

    async def list_models(self) -> list[str]:
        raise NotImplementedError("Implement ollama model listing in Phase 6")
