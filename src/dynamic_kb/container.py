"""Dependency injection container for the Dynamic Knowledge Base system."""
from __future__ import annotations

import os
from typing import Optional

# Import protocols from infrastructure (avoid circular imports)
from .infrastructure.llm.client import LLMClient
from .infrastructure.search.client import SearchClient
from .infrastructure.content.client import ContentClient
from .infrastructure.storage.client import StorageClient

# Import factory functions
from .infrastructure.llm import create_fallback_client, create_openai_client
from .infrastructure.search import create_web_search_client
from .infrastructure.content import create_web_content_client
from .infrastructure.storage import create_in_memory_client

# Import container protocol
from .interfaces.container import ServiceContainer


class DefaultServiceContainer:
    """Default implementation of service container with lazy initialization."""

    def __init__(self):
        self._llm_client: Optional[LLMClient] = None
        self._search_client: Optional[SearchClient] = None
        self._content_client: Optional[ContentClient] = None
        self._storage_client: Optional[StorageClient] = None

    @property
    def llm_client(self) -> LLMClient:
        """Get the LLM client with lazy initialization."""
        if self._llm_client is None:
            self._llm_client = self._create_llm_client()
        return self._llm_client

    @property
    def search_client(self) -> SearchClient:
        """Get the search client with lazy initialization."""
        if self._search_client is None:
            self._search_client = create_web_search_client()
        return self._search_client

    @property
    def content_client(self) -> ContentClient:
        """Get the content client with lazy initialization."""
        if self._content_client is None:
            self._content_client = create_web_content_client()
        return self._content_client

    @property
    def storage_client(self) -> StorageClient:
        """Get the storage client with lazy initialization."""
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
        """Reset all cached clients (useful for testing)."""
        self._llm_client = None
        self._search_client = None
        self._content_client = None
        self._storage_client = None


# Global container instance (can be replaced for testing)
_container: Optional[ServiceContainer] = None


def get_container() -> ServiceContainer:
    """Get the current service container."""
    global _container
    if _container is None:
        _container = DefaultServiceContainer()
    return _container


def set_container(container: ServiceContainer) -> None:
    """Set the service container (primarily for testing)."""
    global _container
    _container = container


def reset_container() -> None:
    """Reset the global container."""
    global _container
    _container = None


# Convenience functions for backward compatibility
def get_llm_client() -> LLMClient:
    """Get the LLM client from the current container."""
    return get_container().llm_client


def get_search_client() -> SearchClient:
    """Get the search client from the current container."""
    return get_container().search_client


def get_content_client() -> ContentClient:
    """Get the content client from the current container."""
    return get_container().content_client


def get_storage_client() -> StorageClient:
    """Get the storage client from the current container."""
    return get_container().storage_client
