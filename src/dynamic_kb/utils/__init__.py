"""Utility functions for the Dynamic Knowledge Base."""

# Import compatibility layer for backward compatibility
from .compatibility import (
    call_llm,
    chunk_and_embed,
    fetch_source_content,
    persist_entry,
    research_query,
    score_source,
    search_web,
    utc_now,
)

# Also import original implementations for direct access if needed
from .call_llm import call_llm as original_call_llm
from .chunk_embed import chunk_and_embed as original_chunk_embed
from .fetch_source import fetch_source_content as original_fetch_source_content
from .persist_entry import persist_entry as original_persist_entry
from .research import research_query as original_research_query
from .score_source import score_source as original_score_source
from .search_web import search_web as original_search_web
from .time import utc_now as original_utc_now

__all__ = [
    # Compatibility layer (recommended for new code)
    "call_llm",
    "chunk_and_embed",
    "fetch_source_content",
    "persist_entry",
    "research_query",
    "score_source",
    "search_web",
    "utc_now",

    # Original implementations (for maintenance/legacy code)
    "original_call_llm",
    "original_chunk_embed",
    "original_fetch_source_content",
    "original_persist_entry",
    "original_research_query",
    "original_score_source",
    "original_search_web",
    "original_utc_now",
]
