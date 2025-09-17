"""Fallback LLM provider for testing and offline use."""

from typing import Any, Dict, Optional

from .client import BaseLLMClient, LLMClient


class FallbackLLMProvider(BaseLLMClient):
    """Deterministic fallback LLM provider for testing."""

    def call(self, prompt: str, structured_schema: Optional[Dict[str, Any]] = None) -> Any:
        """Return a deterministic response based on the prompt.

        Args:
            prompt: The prompt to process
            structured_schema: Optional structured output schema

        Returns:
            A deterministic mock response
        """
        return self._create_fallback_response(prompt, structured_schema)

    def is_available(self) -> bool:
        """Fallback provider is always available."""
        return True


def create_fallback_client() -> LLMClient:
    """Factory function to create a fallback LLM client."""
    return FallbackLLMProvider()
