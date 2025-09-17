"""Reusable research pipeline helpers."""
from __future__ import annotations

from typing import List

from ..domain import SourceBundle, SourceDescriptor

from .fetch_source import fetch_source_content
from .score_source import score_source
from .search_web import search_web

ResearchResult = SourceBundle


def research_query(query: str, *, limit: int = 1) -> List[ResearchResult]:
    """Run a deterministic search→fetch→score cycle and return enriched results."""
    if not query.strip():
        return []

    descriptors: List[SourceDescriptor] = search_web(query, {"limit": str(limit)})
    results: List[ResearchResult] = []

    for descriptor in descriptors:
        document = fetch_source_content(descriptor)
        if descriptor.get("published_at"):
            document.setdefault("metadata", {})["published_at"] = descriptor["published_at"]
        score_info = score_source(document)
        results.append(
            {
                "descriptor": descriptor,
                "document": document,
                "score": score_info["score"],
                "rationale": score_info.get("rationale", ""),
            }
        )

    return results


__all__ = ["research_query", "ResearchResult"]
