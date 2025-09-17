"""Unified search service protocol consolidating infrastructure and services layers."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Protocol, runtime_checkable

from ...domain import SourceDescriptor


@runtime_checkable
class SearchService(Protocol):
    """Unified search service protocol."""

    def search(
        self,
        query: str,
        filters: Optional[Dict[str, str]] = None
    ) -> List[SourceDescriptor]:
        """Search for sources matching the query.

        Args:
            query: Search query string
            filters: Optional filters to apply

        Returns:
            List of source descriptors
        """
        ...


class BaseSearchService(ABC):
    """Base implementation with common search functionality."""

    @abstractmethod
    def search(
        self,
        query: str,
        filters: Optional[Dict[str, str]] = None
    ) -> List[SourceDescriptor]:
        """Abstract method for search operations."""
        ...


# Backward compatibility aliases
SearchClient = SearchService
BaseSearchClient = BaseSearchService

__all__ = ["SearchService", "BaseSearchService", "SearchClient", "BaseSearchClient"]
