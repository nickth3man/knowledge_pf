"""Research-specific configuration and guidelines."""
from __future__ import annotations

from typing import List, Optional


class ResearchConfig:
    """Configuration for research operations."""

    def __init__(
        self,
        coverage_goals: Optional[List[str]] = None,
        credibility_threshold: float = 0.4,
        update_interval_days: int = 14,
        max_sources_per_search: int = 3,
        max_chunks_per_document: int = 100,
        embedding_dimensions: int = 3,
        max_retries: int = 3,
        retry_delay_seconds: int = 10,
    ):
        # Research Guidelines
        self.coverage_goals = coverage_goals or []
        self.credibility_threshold = credibility_threshold
        self.update_interval_days = update_interval_days

        # Flow Configuration
        self.max_sources_per_search = max_sources_per_search
        self.max_chunks_per_document = max_chunks_per_document
        self.embedding_dimensions = embedding_dimensions

        # Processing Limits
        self.max_retries = max_retries
        self.retry_delay_seconds = retry_delay_seconds

        # Validate inputs
        self._validate()

    def _validate(self) -> None:
        """Validate configuration values."""
        if not 0.0 <= self.credibility_threshold <= 1.0:
            raise ValueError("Credibility threshold must be between 0.0 and 1.0")

        if self.update_interval_days <= 0:
            raise ValueError("Update interval must be positive")

        if self.max_sources_per_search <= 0:
            raise ValueError("Maximum sources per search must be positive")

        if self.max_chunks_per_document <= 0:
            raise ValueError("Maximum chunks per document must be positive")

        if self.embedding_dimensions <= 0:
            raise ValueError("Embedding dimensions must be positive")

        if self.max_retries < 0:
            raise ValueError("Maximum retries cannot be negative")

        if self.retry_delay_seconds < 0:
            raise ValueError("Retry delay cannot be negative")

        if not all(goal.strip() for goal in self.coverage_goals):
            raise ValueError("Coverage goals cannot be empty or whitespace-only")
        self.coverage_goals = [goal.strip() for goal in self.coverage_goals]


def create_default_research_config(
    coverage_goals: Optional[List[str]] = None,
    credibility_threshold: float = 0.4,
    update_interval_days: int = 14,
) -> ResearchConfig:
    """Create a default research configuration."""
    return ResearchConfig(
        coverage_goals=coverage_goals or [],
        credibility_threshold=credibility_threshold,
        update_interval_days=update_interval_days,
    )


__all__ = ["ResearchConfig", "create_default_research_config"]
