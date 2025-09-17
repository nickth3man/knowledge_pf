"""Storage client interface and base implementations."""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, Protocol

from ...domain import EntryPayload


class StorageClient(Protocol):
    """Protocol for storage clients."""

    def store(self, key: str, data: EntryPayload) -> str:
        """Store an entry and return its identifier.

        Args:
            key: Storage key
            data: Entry payload to store

        Returns:
            Storage identifier
        """
        ...

    def retrieve(self, key: str) -> Optional[EntryPayload]:
        """Retrieve an entry by key.

        Args:
            key: Storage key

        Returns:
            Entry payload or None if not found
        """
        ...

    def list_keys(self, prefix: Optional[str] = None) -> list[str]:
        """List all keys with optional prefix filter.

        Args:
            prefix: Optional key prefix filter

        Returns:
            List of matching keys
        """
        ...


class BaseStorageClient(ABC):
    """Base class for storage clients with common functionality."""

    @abstractmethod
    def store(self, key: str, data: EntryPayload) -> str:
        """Store an entry."""
        pass

    @abstractmethod
    def retrieve(self, key: str) -> Optional[EntryPayload]:
        """Retrieve an entry."""
        pass

    @abstractmethod
    def list_keys(self, prefix: Optional[str] = None) -> list[str]:
        """List keys."""
        pass
