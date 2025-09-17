"""Synthetic web search utility for deterministic testing."""
from __future__ import annotations

from typing import Dict, List, Optional

from ..domain import SourceDescriptor

from .time import utc_now


def _normalize_query(query: str) -> List[str]:
    return [token for token in query.lower().split() if token]


def search_web(query: str, filters: Optional[Dict[str, str]] = None) -> List[SourceDescriptor]:
    """Return synthetic search results for the supplied query."""
    terms = _normalize_query(query)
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


if __name__ == "__main__":
    print(search_web("renewable energy policy", {"limit": "2"}))
