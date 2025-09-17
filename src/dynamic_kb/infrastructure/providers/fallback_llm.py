"""Unified fallback LLM provider consolidating infrastructure and services implementations."""

from __future__ import annotations

from typing import Any, Dict, Optional

from ..core.llm import BaseLLMService, LLMService


class UnifiedFallbackLLMProvider(BaseLLMService):
    """Unified fallback LLM provider implementing both old and new interfaces."""

    def call_llm(
        self,
        prompt: str,
        structured_schema: Optional[Dict[str, Any]] = None
    ) -> Any:
        """Return a deterministic fallback response (new interface)."""
        return self._create_fallback_response(prompt, structured_schema)

    def call(self, prompt: str, structured_schema: Optional[Dict[str, Any]] = None) -> Any:
        """Return a deterministic fallback response (old interface for backward compatibility)."""
        return self.call_llm(prompt, structured_schema)

    def _create_fallback_response(
        self,
        prompt: str,
        structured_schema: Optional[Dict[str, Any]] = None
    ) -> Any:
        """Create deterministic fallback response."""
        cleaned = " ".join(prompt.strip().split())
        preview = cleaned[:160] if len(cleaned) > 160 else cleaned

        if structured_schema:
            keys = ", ".join(sorted(structured_schema.keys()))
            return f"[mock-llm] structured response for keys: {keys} | preview: {preview}"

        return f"[mock-llm] response: {preview}" if preview else "[mock-llm] response: (empty prompt)"


def create_fallback_provider() -> LLMService:
    """Factory function to create unified fallback LLM provider."""
    return UnifiedFallbackLLMProvider()


# Backward compatibility aliases
FallbackLLMProvider = UnifiedFallbackLLMProvider
FallbackLLMService = UnifiedFallbackLLMProvider
create_fallback_client = create_fallback_provider

__all__ = [
    "UnifiedFallbackLLMProvider",
    "create_fallback_provider",
    # Backward compatibility
    "FallbackLLMProvider",
    "FallbackLLMService",
    "create_fallback_client",
]
