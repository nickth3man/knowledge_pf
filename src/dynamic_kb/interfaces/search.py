"""Search service interface definition."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Protocol

from ..domain import SourceDescriptor


class SearchService(Protocol):
    """Protocol for search service implementations."""

    @abstractmethod
    def search(self, query: str, options: Optional[Dict[str, Any]] = None) -> List[SourceDescriptor]:
        """Search for sources matching the query.

        Args:
            query: The search query
            options: Optional search options (limit, filters, etc.)

        Returns:
            List of source descriptors
        """
        ...


class SearchConfig:
    """Configuration for search services."""

    def __init__(
        self,
        default_limit: int = 10,
        timeout: int = 30,
        max_results: int = 100,
    ):
        self.default_limit = default_limit
        self.timeout = timeout
        self.max_results = max_results


__all__ = ["SearchService", "SearchConfig"]

