"""Compatibility layer for existing utilities using new infrastructure."""

from typing import Dict, List, Optional, Union

from ..domain import DocumentPayload, SourceDescriptor
from ..infrastructure import (
    get_content_client,
    get_llm_client,
    get_search_client,
)


def call_llm(prompt: str, structured_schema: Optional[Dict] = None) -> str:
    """Backward-compatible LLM call function.

    Args:
        prompt: The prompt to send
        structured_schema: Optional structured output schema

    Returns:
        LLM response
    """
    client = get_llm_client()
    return client.call(prompt, structured_schema)


def search_web(query: str, filters: Optional[Dict[str, str]] = None) -> List[SourceDescriptor]:
    """Backward-compatible web search function.

    Args:
        query: Search query
        filters: Optional search filters

    Returns:
        List of source descriptors
    """
    client = get_search_client()
    return client.search(query, filters)


def fetch_source_content(source: Union[SourceDescriptor, str]) -> DocumentPayload:
    """Backward-compatible content fetching function.

    Args:
        source: Source descriptor or URL

    Returns:
        Document payload
    """
    client = get_content_client()
    return client.fetch(source)


def score_source(document: DocumentPayload) -> Dict[str, any]:
    """Backward-compatible source scoring function.

    Args:
        document: Document to score

    Returns:
        Score information
    """
    # Simple heuristic scoring for backward compatibility
    text = document.get("text", "")
    metadata = document.get("metadata", {})

    score = 0.0
    rationale_parts = []

    # Length check
    text_length = len(text)
    if text_length > 1000:
        score += 0.3
        rationale_parts.append(f"length={text_length}")
    elif text_length > 500:
        score += 0.2
        rationale_parts.append(f"length={text_length}")
    else:
        score += 0.1
        rationale_parts.append(f"length={text_length}")

    # Publication date check
    if metadata.get("published_at"):
        score += 0.2
        rationale_parts.append("has_publication_date")
    else:
        rationale_parts.append("no_publication_date")

    # Title check
    if metadata.get("title", "") and len(metadata["title"]) > 10:
        score += 0.2
        rationale_parts.append("has_detailed_title")
    else:
        rationale_parts.append("minimal_title")

    # Content quality check
    if len(text.split()) > 50:
        score += 0.3
        rationale_parts.append("substantial_content")

    # Ensure score is within bounds
    score = max(0.0, min(1.0, score))

    return {
        "score": score,
        "rationale": ", ".join(rationale_parts)
    }


# Re-export existing utilities to maintain compatibility
from .call_llm import call_llm as _original_call_llm
from .chunk_embed import chunk_and_embed
from .fetch_source import fetch_source_content as _original_fetch_source
from .persist_entry import persist_entry
from .research import research_query
from .score_source import score_source as _original_score_source
from .search_web import search_web as _original_search_web
from .time import utc_now

# For now, keep the original implementations available
# This allows gradual migration
__all__ = [
    "call_llm",
    "search_web",
    "fetch_source_content",
    "score_source",
    "chunk_and_embed",
    "persist_entry",
    "research_query",
    "utc_now",
]
