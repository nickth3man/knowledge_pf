"""Unified LLM service protocol consolidating infrastructure and services layers."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, Protocol, runtime_checkable


@runtime_checkable
class LLMService(Protocol):
    """Unified LLM service protocol."""

    def call_llm(
        self,
        prompt: str,
        structured_schema: Optional[Dict[str, Any]] = None
    ) -> Any:
        """Call LLM with prompt and optional structured schema.

        Args:
            prompt: The prompt to send to the LLM
            structured_schema: Optional schema for structured output

        Returns:
            LLM response
        """
        ...

    def is_available(self) -> bool:
        """Check if the LLM service is available.

        Returns:
            True if service is available, False otherwise
        """
        ...


class BaseLLMService(ABC):
    """Base implementation with common LLM functionality."""

    @abstractmethod
    def call_llm(
        self,
        prompt: str,
        structured_schema: Optional[Dict[str, Any]] = None
    ) -> Any:
        """Abstract method for LLM calls."""
        ...

    def is_available(self) -> bool:
        """Default implementation - services are available by default."""
        return True


# Backward compatibility aliases
LLMClient = LLMService
BaseLLMClient = BaseLLMService

__all__ = ["LLMService", "BaseLLMService", "LLMClient", "BaseLLMClient"]
