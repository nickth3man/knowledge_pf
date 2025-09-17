"""OpenAI LLM service implementation."""
from __future__ import annotations

import os
from typing import Any, Dict, Optional

from ...interfaces.llm import LLMService


class OpenAILLMService(LLMService):
    """OpenAI LLM service implementation."""

    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4o"):
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self.model = model

    def call_llm(
        self,
        prompt: str,
        structured_schema: Optional[Dict[str, Any]] = None
    ) -> Any:
        """Call OpenAI LLM API."""
        if not self.api_key:
            raise ValueError("OpenAI API key not provided")

        try:
            from openai import OpenAI

            client = OpenAI(api_key=self.api_key)
            response = client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
            )
            return response.choices[0].message.content
        except Exception as e:
            raise RuntimeError(f"OpenAI API call failed: {e}") from e


__all__ = ["OpenAILLMService"]

