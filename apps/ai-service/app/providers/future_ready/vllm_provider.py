"""
VLLMProvider — future-ready local inference provider (Phase 6).
Same AIProvider contract as cloud providers; enables offline mode and
cloud->local automatic fallback.
"""

from app.providers.base import AIProvider, CompletionRequest, CompletionResponse, HealthCheckResult


class VLLMProvider(AIProvider):
    async def complete(self, request: CompletionRequest) -> CompletionResponse:
        raise NotImplementedError("Implement vllm local inference in Phase 6")

    async def health_check(self) -> HealthCheckResult:
        raise NotImplementedError("Implement vllm health check in Phase 6")

    async def list_models(self) -> list[str]:
        raise NotImplementedError("Implement vllm model listing in Phase 6")
