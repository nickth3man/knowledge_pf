"""Unified infrastructure container consolidating container.py and service_locator.py patterns."""

from __future__ import annotations

import os
from typing import Optional, Protocol

from .adapters.llm_adapter import create_llm_adapter
from .core import LLMService, SearchService, ContentService, StorageService


class InfrastructureContainer(Protocol):
    """Protocol for infrastructure dependency injection."""

    @property
    def llm_service(self) -> LLMService: ...

    @property
    def search_service(self) -> SearchService: ...

    @property
    def content_service(self) -> ContentService: ...

    @property
    def storage_service(self) -> StorageService: ...


class DefaultInfrastructureContainer:
    """Default implementation of infrastructure container with lazy initialization."""

    def __init__(self):
        self._llm_service: Optional[LLMService] = None
        self._search_service: Optional[SearchService] = None
        self._content_service: Optional[ContentService] = None
        self._storage_service: Optional[StorageService] = None

    @property
    def llm_service(self) -> LLMService:
        """Get the LLM service with lazy initialization."""
        if self._llm_service is None:
            self._llm_service = create_llm_adapter()
        return self._llm_service

    @property
    def search_service(self) -> SearchService:
        """Get the search service with lazy initialization."""
        if self._search_service is None:
            from .adapters.search_adapter import create_search_adapter
            self._search_service = create_search_adapter()
        return self._search_service

    @property
    def content_service(self) -> ContentService:
        """Get the content service with lazy initialization."""
        if self._content_service is None:
            from .adapters.content_adapter import create_content_adapter
            self._content_service = create_content_adapter()
        return self._content_service

    @property
    def storage_service(self) -> StorageService:
        """Get the storage service with lazy initialization."""
        if self._storage_service is None:
            from .adapters.storage_adapter import create_storage_adapter
            self._storage_service = create_storage_adapter()
        return self._storage_service

    def reset(self) -> None:
        """Reset all cached services (useful for testing)."""
        self._llm_service = None
        self._search_service = None
        self._content_service = None
        self._storage_service = None


# Global container instance (can be replaced for testing)
_container: Optional[InfrastructureContainer] = None


def get_infrastructure_container() -> InfrastructureContainer:
    """Get the current infrastructure container."""
    global _container
    if _container is None:
        _container = DefaultInfrastructureContainer()
    return _container


def set_infrastructure_container(container: InfrastructureContainer) -> None:
    """Set the infrastructure container (primarily for testing)."""
    global _container
    _container = container


def reset_infrastructure_container() -> None:
    """Reset the global infrastructure container."""
    global _container
    _container = None


# Convenience functions for backward compatibility
def get_llm_service() -> LLMService:
    """Get the LLM service from the current container."""
    return get_infrastructure_container().llm_service


def get_search_service() -> SearchService:
    """Get the search service from the current container."""
    return get_infrastructure_container().search_service


def get_content_service() -> ContentService:
    """Get the content service from the current container."""
    return get_infrastructure_container().content_service


def get_storage_service() -> StorageService:
    """Get the storage service from the current container."""
    return get_infrastructure_container().storage_service


__all__ = [
    "InfrastructureContainer",
    "DefaultInfrastructureContainer",
    "get_infrastructure_container",
    "set_infrastructure_container",
    "reset_infrastructure_container",
    # Convenience functions
    "get_llm_service",
    "get_search_service",
    "get_content_service",
    "get_storage_service",
]
