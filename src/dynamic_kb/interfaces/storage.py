"""Storage service interface definition."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Protocol

from ..domain import EntryPayload


class StorageService(Protocol):
    """Protocol for storage service implementations."""

    @abstractmethod
    def persist_entry(self, payload: EntryPayload) -> str:
        """Persist an entry to storage.

        Args:
            payload: The entry payload to persist

        Returns:
            The identifier of the persisted entry
        """
        ...

    @abstractmethod
    def retrieve_entries(self, layer: str, topic_path: Optional[str] = None) -> List[Dict[str, Any]]:
        """Retrieve entries from storage.

        Args:
            layer: The layer to retrieve from
            topic_path: Optional topic path filter

        Returns:
            List of entries
        """
        ...

    @abstractmethod
    def log_change(self, change_record: Dict[str, Any]) -> None:
        """Log a change record.

        Args:
            change_record: The change record to log
        """
        ...


class StorageConfig:
    """Configuration for storage services."""

    def __init__(
        self,
        connection_string: Optional[str] = None,
        timeout: int = 30,
        max_connections: int = 10,
    ):
        self.connection_string = connection_string
        self.timeout = timeout
        self.max_connections = max_connections


__all__ = ["StorageService", "StorageConfig"]

