"""Content fetching abstractions for the Dynamic Knowledge Base."""

from .client import ContentClient
from .web_fetcher import WebContentFetcher, create_web_content_client

__all__ = [
    "ContentClient",
    "WebContentFetcher",
    "create_web_content_client",
]
