"""Unified OpenAI LLM provider consolidating infrastructure and services implementations."""

from __future__ import annotations

import os
from typing import Any, Dict, Optional

from ..core.llm import BaseLLMService, LLMService


class UnifiedOpenAILLMProvider(BaseLLMService):
    """Unified OpenAI LLM provider implementing both old and new interfaces."""

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        """Initialize the OpenAI provider.

        Args:
            api_key: OpenAI API key. If None, uses environment variable.
            model: Model to use. If None, uses environment variable or default.
        """
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self.model = model or os.environ.get("OPENAI_MODEL", "gpt-4o")

    def call_llm(
        self,
        prompt: str,
        structured_schema: Optional[Dict[str, Any]] = None
    ) -> Any:
        """Execute an OpenAI LLM call (new interface)."""
        return self._execute_openai_call(prompt, structured_schema)

    def call(self, prompt: str, structured_schema: Optional[Dict[str, Any]] = None) -> Any:
        """Execute an OpenAI LLM call (old interface for backward compatibility)."""
        return self.call_llm(prompt, structured_schema)

    def is_available(self) -> bool:
        """Check if OpenAI service is available."""
        return bool(self.api_key)

    def _execute_openai_call(
        self,
        prompt: str,
        structured_schema: Optional[Dict[str, Any]] = None
    ) -> Any:
        """Execute the actual OpenAI API call."""
        if not self.api_key:
            raise ValueError("OpenAI API key not provided")

        try:
            from openai import OpenAI

            client = OpenAI(api_key=self.api_key)
            response = client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}]
            )
            return response.choices[0].message.content

        except ImportError:
            raise RuntimeError("OpenAI package not installed")
        except Exception as e:
            # Return fallback response on error
            return f"[openai-error] {str(e)}"


def create_openai_provider(
    api_key: Optional[str] = None,
    model: Optional[str] = None
) -> LLMService:
    """Factory function to create unified OpenAI LLM provider."""
    return UnifiedOpenAILLMProvider(api_key=api_key, model=model)


# Backward compatibility aliases
OpenAILLMProvider = UnifiedOpenAILLMProvider
OpenAILLMService = UnifiedOpenAILLMProvider
create_openai_client = create_openai_provider

__all__ = [
    "UnifiedOpenAILLMProvider",
    "create_openai_provider",
    # Backward compatibility
    "OpenAILLMProvider",
    "OpenAILLMService",
    "create_openai_client",
]
