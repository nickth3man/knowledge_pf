"""Storage abstractions for the Dynamic Knowledge Base."""

from .client import StorageClient
from .in_memory_provider import InMemoryStorageProvider, create_in_memory_client

__all__ = [
    "StorageClient",
    "InMemoryStorageProvider",
    "create_in_memory_client",
]
