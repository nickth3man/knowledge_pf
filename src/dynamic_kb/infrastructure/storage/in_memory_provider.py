"""In-memory storage provider implementation."""

from typing import Any, Dict, Optional

from .client import BaseStorageClient, StorageClient
from ...domain import EntryPayload


class InMemoryStorageProvider(BaseStorageClient):
    """In-memory storage provider for testing and development."""

    def __init__(self):
        """Initialize the storage provider."""
        self._storage: Dict[str, EntryPayload] = {}

    def store(self, key: str, data: EntryPayload) -> str:
        """Store an entry in memory.

        Args:
            key: Storage key
            data: Entry payload to store

        Returns:
            Storage identifier
        """
        self._storage[key] = data
        return key

    def retrieve(self, key: str) -> Optional[EntryPayload]:
        """Retrieve an entry from memory.

        Args:
            key: Storage key

        Returns:
            Entry payload or None if not found
        """
        return self._storage.get(key)

    def list_keys(self, prefix: Optional[str] = None) -> list[str]:
        """List all keys with optional prefix filter.

        Args:
            prefix: Optional key prefix filter

        Returns:
            List of matching keys
        """
        keys = list(self._storage.keys())
        if prefix:
            keys = [key for key in keys if key.startswith(prefix)]
        return keys

    def clear(self) -> None:
        """Clear all stored data."""
        self._storage.clear()

    def get_all_data(self) -> Dict[str, EntryPayload]:
        """Get all stored data (for testing/debugging)."""
        return self._storage.copy()


def create_in_memory_client() -> StorageClient:
    """Factory function to create an in-memory storage client."""
    return InMemoryStorageProvider()
