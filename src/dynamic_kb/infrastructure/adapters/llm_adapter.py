"""LLM adapter for backward compatibility with existing infrastructure interfaces."""

from __future__ import annotations

from typing import Any, Dict, Optional

from ..core.llm import LLMClient, LLMService, BaseLLMService
from ..providers import create_fallback_provider, create_openai_provider
from ...domain import SharedState


class LLMAdapter:
    """Adapter that provides backward-compatible LLM client interface."""

    def __init__(self, service: LLMService):
        """Initialize adapter with LLM service.

        Args:
            service: The LLM service to adapt
        """
        self.service = service

    def call_llm(
        self,
        prompt: str,
        structured_schema: Optional[Dict[str, Any]] = None
    ) -> Any:
        """New interface method."""
        return self.service.call_llm(prompt, structured_schema)

    def call(self, prompt: str, structured_schema: Optional[Dict[str, Any]] = None) -> Any:
        """Backward-compatible call method."""
        return self.service.call_llm(prompt, structured_schema)

    def is_available(self) -> bool:
        """Check if service is available."""
        return self.service.is_available()


def create_llm_adapter() -> LLMAdapter:
    """Factory function to create LLM adapter with appropriate provider."""
    # Use live LLM if enabled, otherwise fallback
    if _should_use_live_llm():
        service = create_openai_provider()
    else:
        service = create_fallback_provider()

    return LLMAdapter(service)


def _should_use_live_llm() -> bool:
    """Determine if live LLM should be used."""
    import os
    return os.environ.get("POCKETFLOW_USE_LIVE_LLM") == "1"


# Backward compatibility - these functions maintain the old interface
def get_llm_client() -> LLMClient:
    """Get LLM client (backward compatibility)."""
    return create_llm_adapter()


def create_fallback_client() -> LLMClient:
    """Create fallback LLM client (backward compatibility)."""
    service = create_fallback_provider()
    return LLMAdapter(service)


def create_openai_client() -> LLMClient:
    """Create OpenAI LLM client (backward compatibility)."""
    service = create_openai_provider()
    return LLMAdapter(service)


__all__ = [
    "LLMAdapter",
    "create_llm_adapter",
    "get_llm_client",
    "create_fallback_client",
    "create_openai_client",
]
