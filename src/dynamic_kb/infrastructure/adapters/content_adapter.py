"""Content adapter for backward compatibility with existing infrastructure interfaces."""

from __future__ import annotations

from typing import Union

from ..core.content import ContentService, BaseContentService
from ...domain import DocumentPayload, SourceDescriptor


class ContentAdapter:
    """Adapter that provides backward-compatible content client interface."""

    def __init__(self, service: ContentService):
        """Initialize adapter with content service.

        Args:
            service: The content service to adapt
        """
        self.service = service

    def fetch_content(self, source: Union[SourceDescriptor, str]) -> DocumentPayload:
        """Fetch content with new interface."""
        return self.service.fetch_content(source)

    def fetch(self, source: Union[SourceDescriptor, str]) -> DocumentPayload:
        """Fetch content with backward-compatible interface."""
        return self.service.fetch_content(source)


def create_content_adapter() -> ContentAdapter:
    """Factory function to create content adapter with web fetcher."""
    from ..content.web_fetcher import WebContentFetcher
    return ContentAdapter(WebContentFetcher())


# Backward compatibility - these functions maintain the old interface
def get_content_client() -> ContentAdapter:
    """Get content client (backward compatibility)."""
    return create_content_adapter()


def create_web_content_client() -> ContentAdapter:
    """Create web content client (backward compatibility)."""
    return create_content_adapter()


__all__ = [
    "ContentAdapter",
    "create_content_adapter",
    "get_content_client",
    "create_web_content_client",
]
