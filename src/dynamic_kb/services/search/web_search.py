"""Web search service implementation."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from ...domain import SourceDescriptor
from ...interfaces.search import SearchService
from ...utils.search_web import search_web


class WebSearchService(SearchService):
    """Web search service implementation using deterministic search."""

    def search(self, query: str, options: Optional[Dict[str, Any]] = None) -> List[SourceDescriptor]:
        """Search for sources matching the query."""
        filters = {}
        if options:
            if "limit" in options:
                filters["limit"] = str(options["limit"])
        return search_web(query, filters if filters else None)


__all__ = ["WebSearchService"]

