"""OpenAI LLM provider implementation."""

import os
from typing import Any, Dict, Optional

from .client import BaseLLMClient, LLMClient


class OpenAILLMProvider(BaseLLMClient):
    """OpenAI LLM provider using the official client."""

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        """Initialize the OpenAI provider.

        Args:
            api_key: OpenAI API key. If None, uses environment variable.
            model: Model to use. If None, uses environment variable or default.
        """
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self.model = model or os.environ.get("OPENAI_MODEL", "gpt-4o")

    def call(self, prompt: str, structured_schema: Optional[Dict[str, Any]] = None) -> Any:
        """Execute an OpenAI LLM call.

        Args:
            prompt: The prompt to send
            structured_schema: Optional structured output schema

        Returns:
            The LLM response or fallback on error
        """
        if not self.api_key:
            return self._create_fallback_response(prompt, structured_schema)

        try:
            from openai import OpenAI

            client = OpenAI(api_key=self.api_key)
            response = client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
            )
            return response.choices[0].message.content
        except Exception:
            return self._create_fallback_response(prompt, structured_schema)

    def is_available(self) -> bool:
        """Check if the OpenAI service is available."""
        return bool(self.api_key)


def create_openai_client() -> LLMClient:
    """Factory function to create an OpenAI LLM client."""
    return OpenAILLMProvider()
