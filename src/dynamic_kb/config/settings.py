"""Application-wide settings and environment configuration."""
from __future__ import annotations

import os
from typing import Optional


class Settings:
    """Application-wide configuration settings."""

    def __init__(self):
        # LLM Configuration
        self.openai_api_key: Optional[str] = os.environ.get("OPENAI_API_KEY")
        self.openai_model: str = os.environ.get("OPENAI_MODEL", "gpt-4o")
        self.use_live_llm: bool = os.environ.get("POCKETFLOW_USE_LIVE_LLM") == "1"

        # External Service Configuration
        self.search_timeout: int = int(os.environ.get("SEARCH_TIMEOUT", "30"))
        self.fetch_timeout: int = int(os.environ.get("FETCH_TIMEOUT", "15"))
        self.max_search_results: int = int(os.environ.get("MAX_SEARCH_RESULTS", "10"))

        # Application Configuration
        self.log_level: str = os.environ.get("LOG_LEVEL", "INFO")
        self.debug_mode: bool = os.environ.get("DEBUG_MODE", "false").lower() == "true"


# Global settings instance
settings = Settings()


def get_openai_api_key() -> Optional[str]:
    """Get the OpenAI API key if available."""
    return settings.openai_api_key


def should_use_live_llm() -> bool:
    """Check if live LLM calls should be used."""
    return settings.use_live_llm and bool(settings.openai_api_key)


__all__ = ["Settings", "settings", "get_openai_api_key", "should_use_live_llm"]
