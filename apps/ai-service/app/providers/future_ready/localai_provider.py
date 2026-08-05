"""
LocalAIProvider — future-ready local inference provider (Phase 6).
Same AIProvider contract as cloud providers; enables offline mode and
cloud->local automatic fallback.
"""

from app.providers.base import AIProvider, CompletionRequest, CompletionResponse, HealthCheckResult


class LocalAIProvider(AIProvider):
    async def complete(self, request: CompletionRequest) -> CompletionResponse:
        raise NotImplementedError("Implement localai local inference in Phase 6")

    async def health_check(self) -> HealthCheckResult:
        raise NotImplementedError("Implement localai health check in Phase 6")

    async def list_models(self) -> list[str]:
        raise NotImplementedError("Implement localai model listing in Phase 6")
