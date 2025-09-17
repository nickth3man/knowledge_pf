"""Storage adapter for backward compatibility with existing infrastructure interfaces."""

from __future__ import annotations

from typing import Any, Optional

from ..core.storage import StorageService, BaseStorageService


class StorageAdapter:
    """Adapter that provides backward-compatible storage client interface."""

    def __init__(self, service: StorageService):
        """Initialize adapter with storage service.

        Args:
            service: The storage service to adapt
        """
        self.service = service

    def store(self, key: str, value: Any) -> None:
        """Store value with backward-compatible interface."""
        self.service.store(key, value)

    def retrieve(self, key: str) -> Any:
        """Retrieve value with backward-compatible interface."""
        return self.service.retrieve(key)

    def exists(self, key: str) -> bool:
        """Check if key exists with backward-compatible interface."""
        return self.service.exists(key)

    def delete(self, key: str) -> None:
        """Delete value with backward-compatible interface."""
        self.service.delete(key)


def create_storage_adapter() -> StorageAdapter:
    """Factory function to create storage adapter with in-memory provider."""
    from ..storage.in_memory_provider import InMemoryStorageProvider
    return StorageAdapter(InMemoryStorageProvider())


# Backward compatibility - these functions maintain the old interface
def get_storage_client() -> StorageAdapter:
    """Get storage client (backward compatibility)."""
    return create_storage_adapter()


def create_in_memory_client() -> StorageAdapter:
    """Create in-memory storage client (backward compatibility)."""
    return create_storage_adapter()


__all__ = [
    "StorageAdapter",
    "create_storage_adapter",
    "get_storage_client",
    "create_in_memory_client",
]
