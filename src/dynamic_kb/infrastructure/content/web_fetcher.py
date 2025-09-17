"""Web content fetcher implementation."""

from typing import Union

from .client import BaseContentClient, ContentClient
from ...domain import DocumentPayload, SourceDescriptor
from ...utils.time import utc_now


class WebContentFetcher(BaseContentClient):
    """Web content fetcher that returns synthetic content for testing."""

    def fetch(self, source: Union[SourceDescriptor, str]) -> DocumentPayload:
        """Fetch content from a web source and return synthetic results.

        Args:
            source: Source descriptor or URL string

        Returns:
            Normalized document payload with synthetic content
        """
        descriptor = self._ensure_descriptor(source)
        keywords = descriptor.get("keywords") or []
        base_title = descriptor.get("title", descriptor.get("url", "source"))

        body_parts = [
            f"{base_title} expands on {keyword}." for keyword in keywords
        ] or [f"{base_title} provides background context."]

        text = " ".join(body_parts)

        metadata = {
            "url": descriptor.get("url", ""),
            "title": base_title,
            "retrieved_at": utc_now(),
        }

        if descriptor.get("published_at"):
            metadata["published_at"] = descriptor["published_at"]

        return {
            "text": text,
            "metadata": metadata,
        }

    def _ensure_descriptor(self, source: Union[SourceDescriptor, str]) -> SourceDescriptor:
        """Ensure we have a proper source descriptor."""
        if isinstance(source, dict):
            return source
        return {
            "url": source,
            "title": source.split("/")[-1] or source,
            "snippet": "",
            "keywords": [],
        }


def create_web_content_client() -> ContentClient:
    """Factory function to create a web content client."""
    return WebContentFetcher()
