"""Fallback LLM service implementation for testing and development."""
from __future__ import annotations

from typing import Any, Dict, Optional

from ...interfaces.llm import LLMService


class FallbackLLMService(LLMService):
    """Fallback LLM service that returns deterministic responses for testing."""

    def call_llm(
        self,
        prompt: str,
        structured_schema: Optional[Dict[str, Any]] = None
    ) -> Any:
        """Return a deterministic fallback response."""
        cleaned = " ".join(prompt.strip().split())
        preview = cleaned[:160] if len(cleaned) > 160 else cleaned

        if structured_schema:
            keys = ", ".join(sorted(structured_schema.keys()))
            return f"[mock-llm] structured response for keys: {keys} | preview: {preview}"

        return f"[mock-llm] response: {preview}" if preview else "[mock-llm] response: (empty prompt)"


__all__ = ["FallbackLLMService"]

