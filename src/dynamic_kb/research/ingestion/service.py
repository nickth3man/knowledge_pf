"""Content ingestion service implementation."""

from typing import Dict, List

from ...domain import DocumentPayload, SourceBundle, SourceDescriptor
from ...infrastructure import ContentClient


class IngestionService:
    """Service for ingesting and normalizing content from sources."""

    def __init__(self, content_client: ContentClient):
        """Initialize the ingestion service.

        Args:
            content_client: Content client for fetching documents
        """
        self.content_client = content_client

    def ingest_sources(self, sources: List[SourceDescriptor]) -> List[SourceBundle]:
        """Ingest content from multiple sources.

        Args:
            sources: List of source descriptors to process

        Returns:
            List of source bundles with fetched content
        """
        bundles = []

        for source in sources:
            try:
                # Fetch content for this source
                document = self.content_client.fetch(source)

                # Only include sources with actual content
                if document.get("text", "").strip():
                    bundle = {
                        "descriptor": source,
                        "document": document,
                    }
                    bundles.append(bundle)

            except Exception:
                # Skip sources that fail to fetch
                # In production, you might want to log this
                continue

        return bundles

    def validate_bundle(self, bundle: SourceBundle) -> bool:
        """Validate that a source bundle has required content.

        Args:
            bundle: Source bundle to validate

        Returns:
            True if bundle is valid, False otherwise
        """
        descriptor = bundle.get("descriptor", {})
        document = bundle.get("document", {})

        # Check for required fields
        if not descriptor.get("url"):
            return False

        if not document.get("text", "").strip():
            return False

        if not document.get("metadata", {}).get("url"):
            return False

        return True
