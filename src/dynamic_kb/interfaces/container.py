"""Container interfaces for dependency injection."""
from __future__ import annotations

from typing import Protocol

# Import the actual client protocols from infrastructure
from ..infrastructure.llm.client import LLMClient
from ..infrastructure.search.client import SearchClient
from ..infrastructure.content.client import ContentClient
from ..infrastructure.storage.client import StorageClient


class ServiceContainer(Protocol):
    """Protocol for service dependency injection."""

    @property
    def llm_client(self) -> LLMClient:
        """Get the LLM client."""
        ...

    @property
    def search_client(self) -> SearchClient:
        """Get the search client."""
        ...

    @property
    def content_client(self) -> ContentClient:
        """Get the content client."""
        ...

    @property
    def storage_client(self) -> StorageClient:
        """Get the storage client."""
        ...
