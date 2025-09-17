"""Search client interface and base implementations."""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Protocol

from ...domain import SourceDescriptor


class SearchClient(Protocol):
    """Protocol for search service clients."""

    def search(self, query: str, filters: Optional[Dict[str, str]] = None) -> List[SourceDescriptor]:
        """Execute a search query.

        Args:
            query: The search query
            filters: Optional filters for the search

        Returns:
            List of source descriptors matching the query
        """
        ...


class BaseSearchClient(ABC):
    """Base class for search clients with common functionality."""

    @abstractmethod
    def search(self, query: str, filters: Optional[Dict[str, str]] = None) -> List[SourceDescriptor]:
        """Execute a search query."""
        pass
