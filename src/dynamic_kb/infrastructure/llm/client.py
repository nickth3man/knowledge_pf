"""LLM client interface and base implementations."""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, Protocol


class LLMClient(Protocol):
    """Protocol for LLM service clients."""

    def call(self, prompt: str, structured_schema: Optional[Dict[str, Any]] = None) -> Any:
        """Execute an LLM call with the given prompt.

        Args:
            prompt: The prompt to send to the LLM
            structured_schema: Optional schema for structured output

        Returns:
            The LLM response
        """
        ...


class BaseLLMClient(ABC):
    """Base class for LLM clients with common functionality."""

    @abstractmethod
    def call(self, prompt: str, structured_schema: Optional[Dict[str, Any]] = None) -> Any:
        """Execute an LLM call."""
        pass

    def _create_fallback_response(
        self, prompt: str, structured_schema: Optional[Dict[str, Any]] = None
    ) -> str:
        """Generate a deterministic fallback response."""
        cleaned = " ".join(prompt.strip().split())
        preview = cleaned[:160] if len(cleaned) > 160 else cleaned
        if structured_schema:
            keys = ", ".join(sorted(structured_schema.keys()))
            return f"[mock-llm] structured response for keys: {keys} | preview: {preview}"
        return f"[mock-llm] response: {preview}" if preview else "[mock-llm] response: (empty prompt)"
