"""Web search provider implementation."""

from typing import Dict, List, Optional

from .client import BaseSearchClient, SearchClient
from ...domain import SourceDescriptor
from ...utils.time import utc_now


class WebSearchProvider(BaseSearchClient):
    """Web search provider that returns synthetic results for testing."""

    def search(self, query: str, filters: Optional[Dict[str, str]] = None) -> List[SourceDescriptor]:
        """Execute a web search and return synthetic results.

        Args:
            query: The search query
            filters: Optional filters including 'limit'

        Returns:
            List of synthetic source descriptors
        """
        terms = self._normalize_query(query)
        if not terms:
            return []

        timestamp = utc_now()
        limit = int(filters.get("limit", 3)) if filters else 3
        results: List[SourceDescriptor] = []
        slug = "-".join(terms[:4])

        for idx, term in enumerate(terms[:limit], start=1):
            results.append(
                {
                    "url": f"https://example.org/{slug or 'topic'}/{idx}",
                    "title": f"{term.title()} insights on {' '.join(terms)}",
                    "snippet": f"An overview discussing {term} within the context of {' '.join(terms)}.",
                    "published_at": timestamp,
                    "keywords": terms,
                }
            )

        return results

    def _normalize_query(self, query: str) -> List[str]:
        """Normalize query into searchable terms."""
        return [token for token in query.lower().split() if token]


def create_web_search_client() -> SearchClient:
    """Factory function to create a web search client."""
    return WebSearchProvider()
