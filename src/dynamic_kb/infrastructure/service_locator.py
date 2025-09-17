"""Service locator for infrastructure dependencies."""

import os
from typing import Optional

from .content import ContentClient, create_web_content_client
from .llm import LLMClient, create_fallback_client, create_openai_client
from .search import SearchClient, create_web_search_client
from .storage import StorageClient, create_in_memory_client


class ServiceLocator:
    """Service locator for infrastructure dependencies."""

    def __init__(self):
        """Initialize the service locator."""
        self._llm_client: Optional[LLMClient] = None
        self._search_client: Optional[SearchClient] = None
        self._content_client: Optional[ContentClient] = None
        self._storage_client: Optional[StorageClient] = None

    @property
    def llm_client(self) -> LLMClient:
        """Get the LLM client."""
        if self._llm_client is None:
            self._llm_client = self._create_llm_client()
        return self._llm_client

    @property
    def search_client(self) -> SearchClient:
        """Get the search client."""
        if self._search_client is None:
            self._search_client = create_web_search_client()
        return self._search_client

    @property
    def content_client(self) -> ContentClient:
        """Get the content client."""
        if self._content_client is None:
            self._content_client = create_web_content_client()
        return self._content_client

    @property
    def storage_client(self) -> StorageClient:
        """Get the storage client."""
        if self._storage_client is None:
            self._storage_client = create_in_memory_client()
        return self._storage_client

    def _create_llm_client(self) -> LLMClient:
        """Create the appropriate LLM client based on configuration."""
        # Check if live LLM is enabled
        if os.environ.get("POCKETFLOW_USE_LIVE_LLM") == "1":
            client = create_openai_client()
            # Check if OpenAI client is actually available
            if hasattr(client, 'is_available') and client.is_available():
                return client

        # Fall back to synthetic client
        return create_fallback_client()

    def reset(self) -> None:
        """Reset all cached clients."""
        self._llm_client = None
        self._search_client = None
        self._content_client = None
        self._storage_client = None


# Global service locator instance
_service_locator = ServiceLocator()


def _get_service_locator() -> ServiceLocator:
    """Get the current service locator instance (for testing)."""
    return _service_locator


def _set_service_locator(locator: ServiceLocator) -> None:
    """Set the service locator instance (for testing)."""
    global _service_locator
    _service_locator = locator


def get_llm_client() -> LLMClient:
    """Get the configured LLM client."""
    return _get_service_locator().llm_client


def get_search_client() -> SearchClient:
    """Get the configured search client."""
    return _get_service_locator().search_client


def get_content_client() -> ContentClient:
    """Get the configured content client."""
    return _get_service_locator().content_client


def get_storage_client() -> StorageClient:
    """Get the configured storage client."""
    return _get_service_locator().storage_client


def reset_services() -> None:
    """Reset all service instances."""
    _get_service_locator().reset()
