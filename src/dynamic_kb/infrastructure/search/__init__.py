"""Search service abstractions for the Dynamic Knowledge Base."""

from .client import SearchClient
from .web_provider import WebSearchProvider, create_web_search_client

__all__ = [
    "SearchClient",
    "WebSearchProvider",
    "create_web_search_client",
]
