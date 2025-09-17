"""LLM service interface definition."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, Protocol


class LLMService(Protocol):
    """Protocol for LLM service implementations."""

    @abstractmethod
    def call_llm(
        self,
        prompt: str,
        structured_schema: Optional[Dict[str, Any]] = None
    ) -> Any:
        """Call the LLM with a prompt and optional structured schema.

        Args:
            prompt: The prompt to send to the LLM
            structured_schema: Optional schema for structured output

        Returns:
            The LLM response
        """
        ...


class LLMConfig:
    """Configuration for LLM services."""

    def __init__(
        self,
        model: str = "gpt-4o",
        temperature: float = 0.0,
        max_tokens: Optional[int] = None,
        timeout: int = 30,
    ):
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.timeout = timeout


__all__ = ["LLMService", "LLMConfig"]

