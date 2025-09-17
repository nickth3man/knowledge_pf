"""Utility wrapper around LLM calls with a deterministic fallback."""
from __future__ import annotations

import os
from typing import Any, Dict, Optional


def _fallback_response(prompt: str, structured_schema: Optional[Dict[str, Any]] = None) -> str:
    """Generate a deterministic placeholder response when no API call is made."""
    cleaned = " ".join(prompt.strip().split())
    preview = cleaned[:160] if len(cleaned) > 160 else cleaned
    if structured_schema:
        keys = ", ".join(sorted(structured_schema.keys()))
        return f"[mock-llm] structured response for keys: {keys} | preview: {preview}"
    return f"[mock-llm] response: {preview}" if preview else "[mock-llm] response: (empty prompt)"


def _resolve_api_key() -> Optional[str]:
    """Return the OpenAI API key if live LLM usage is enabled."""
    if os.environ.get("POCKETFLOW_USE_LIVE_LLM") != "1":
        return None
    api_key = os.environ.get("OPENAI_API_KEY")
    return api_key or None


def call_llm(prompt: str, structured_schema: Optional[Dict[str, Any]] = None) -> Any:
    """Call the configured LLM provider or fall back to a deterministic stub.

    The real API is only used when both ``OPENAI_API_KEY`` is set and
    ``POCKETFLOW_USE_LIVE_LLM`` equals ``"1"``.
    """
    api_key = _resolve_api_key()
    if not api_key:
        return _fallback_response(prompt, structured_schema)

    try:
        from openai import OpenAI  # type: ignore

        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model=os.environ.get("OPENAI_MODEL", "gpt-4o"),
            messages=[{"role": "user", "content": prompt}],
        )
        return response.choices[0].message.content
    except Exception:
        return _fallback_response(prompt, structured_schema)


if __name__ == "__main__":
    example_prompt = "Summarize the recent developments in renewable energy policy."
    print(call_llm(example_prompt))
