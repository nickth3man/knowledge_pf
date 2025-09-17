"""Search adapter for backward compatibility with existing infrastructure interfaces."""

from __future__ import annotations

from typing import Dict, List, Optional

from ..core.search import SearchService, BaseSearchService
from ...domain import SourceDescriptor


class SearchAdapter:
    """Adapter that provides backward-compatible search client interface."""

    def __init__(self, service: SearchService):
        """Initialize adapter with search service.

        Args:
            service: The search service to adapt
        """
        self.service = service

    def search(self, query: str, filters: Optional[Dict[str, str]] = None) -> List[SourceDescriptor]:
        """Execute search with backward-compatible interface."""
        return self.service.search(query, filters)


def create_search_adapter() -> SearchAdapter:
    """Factory function to create search adapter with web provider."""
    from ..search.web_provider import WebSearchProvider
    return SearchAdapter(WebSearchProvider())


# Backward compatibility - these functions maintain the old interface
def get_search_client() -> SearchAdapter:
    """Get search client (backward compatibility)."""
    return create_search_adapter()


def create_web_search_client() -> SearchAdapter:
    """Create web search client (backward compatibility)."""
    return create_search_adapter()


__all__ = [
    "SearchAdapter",
    "create_search_adapter",
    "get_search_client",
    "create_web_search_client",
]
