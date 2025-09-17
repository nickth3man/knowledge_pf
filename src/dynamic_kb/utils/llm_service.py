"""LLM service wrapper for backward compatibility."""
from __future__ import annotations

from typing import Any, Dict, Optional

from ..services import get_llm_service


def call_llm(prompt: str, structured_schema: Optional[Dict[str, Any]] = None) -> Any:
    """Call the LLM with a prompt and optional structured schema.

    This function maintains backward compatibility with the existing API
    while using the new service architecture internally.

    Args:
        prompt: The prompt to send to the LLM
        structured_schema: Optional schema for structured output

    Returns:
        The LLM response
    """
    service = get_llm_service()
    return service.call_llm(prompt, structured_schema)


if __name__ == "__main__":
    example_prompt = "What is the meaning of life?"
    print(call_llm(example_prompt))

