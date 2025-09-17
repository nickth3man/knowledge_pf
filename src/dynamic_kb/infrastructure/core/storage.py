"""Unified storage service protocol consolidating infrastructure and services layers."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Optional, Protocol, runtime_checkable


@runtime_checkable
class StorageService(Protocol):
    """Unified storage service protocol."""

    def store(self, key: str, value: Any) -> None:
        """Store a value with the given key.

        Args:
            key: Storage key
            value: Value to store
        """
        ...

    def retrieve(self, key: str) -> Any:
        """Retrieve a value by key.

        Args:
            key: Storage key

        Returns:
            Stored value or None if not found
        """
        ...

    def exists(self, key: str) -> bool:
        """Check if a key exists in storage.

        Args:
            key: Storage key

        Returns:
            True if key exists, False otherwise
        """
        ...

    def delete(self, key: str) -> None:
        """Delete a value by key.

        Args:
            key: Storage key
        """
        ...


class BaseStorageService(ABC):
    """Base implementation with common storage functionality."""

    @abstractmethod
    def store(self, key: str, value: Any) -> None:
        """Abstract method for storing values."""
        ...

    @abstractmethod
    def retrieve(self, key: str) -> Any:
        """Abstract method for retrieving values."""
        ...

    def exists(self, key: str) -> bool:
        """Default implementation - check if retrieve returns non-None."""
        return self.retrieve(key) is not None

    def delete(self, key: str) -> None:
        """Default implementation - store None to delete."""
        self.store(key, None)


# Backward compatibility aliases
StorageClient = StorageService
BaseStorageClient = BaseStorageService

__all__ = ["StorageService", "BaseStorageService", "StorageClient", "BaseStorageClient"]
