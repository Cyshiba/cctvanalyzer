"""
OpenRouterProvider — concrete AIProvider implementation.
Stub for Phase 1 build-out. Implements: complete(), health_check(), list_models().
"""

from app.providers.base import AIProvider, CompletionRequest, CompletionResponse, HealthCheckResult


class OpenRouterProvider(AIProvider):
    async def complete(self, request: CompletionRequest) -> CompletionResponse:
        raise NotImplementedError("Implement openrouter API call in Phase 1 build-out")

    async def health_check(self) -> HealthCheckResult:
        raise NotImplementedError("Implement openrouter health check in Phase 1 build-out")

    async def list_models(self) -> list[str]:
        raise NotImplementedError("Implement openrouter model listing in Phase 1 build-out")
