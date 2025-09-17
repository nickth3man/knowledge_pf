"""Configuration validation utilities."""
from __future__ import annotations

from typing import List

from .research import ResearchConfig
from .settings import Settings


def validate_config(settings: Settings, research_config: ResearchConfig) -> List[str]:
    """Validate the complete configuration and return any issues."""
    issues = []

    # Validate settings
    if settings.use_live_llm and not settings.openai_api_key:
        issues.append("Live LLM usage enabled but no OpenAI API key provided")

    if settings.max_search_results <= 0:
        issues.append("Maximum search results must be positive")

    if settings.search_timeout <= 0:
        issues.append("Search timeout must be positive")

    if settings.fetch_timeout <= 0:
        issues.append("Fetch timeout must be positive")

    # Validate research config
    if research_config.credibility_threshold < 0.0 or research_config.credibility_threshold > 1.0:
        issues.append("Credibility threshold must be between 0.0 and 1.0")

    if research_config.update_interval_days <= 0:
        issues.append("Update interval must be positive")

    if research_config.max_sources_per_search <= 0:
        issues.append("Maximum sources per search must be positive")

    if research_config.max_chunks_per_document <= 0:
        issues.append("Maximum chunks per document must be positive")

    if research_config.embedding_dimensions <= 0:
        issues.append("Embedding dimensions must be positive")

    if research_config.max_retries < 0:
        issues.append("Maximum retries cannot be negative")

    if research_config.retry_delay_seconds < 0:
        issues.append("Retry delay cannot be negative")

    return issues


def validate_and_warn(settings: Settings, research_config: ResearchConfig) -> bool:
    """Validate configuration and print warnings for any issues. Returns True if valid."""
    issues = validate_config(settings, research_config)

    if issues:
        print("Configuration validation issues found:")
        for issue in issues:
            print(f"  - {issue}")
        return False

    return True


__all__ = ["validate_config", "validate_and_warn"]

