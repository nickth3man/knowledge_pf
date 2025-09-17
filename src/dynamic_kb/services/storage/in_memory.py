"""In-memory storage service implementation."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from ...domain import EntryPayload, SharedState
from ...interfaces.storage import StorageService
from ...utils.change_log import log_change
from ...utils.persist_entry import persist_entry


class InMemoryStorageService(StorageService):
    """In-memory storage service implementation using shared state."""

    def __init__(self, shared_state: SharedState):
        self.shared_state = shared_state

    def persist_entry(self, payload: EntryPayload) -> str:
        """Persist an entry payload."""
        return persist_entry(self.shared_state, payload)

    def retrieve_entries(self, layer: str, topic_path: Optional[str] = None) -> List[Dict[str, Any]]:
        """Retrieve entries from storage."""
        # This is a simplified implementation - in a real system this would be more complex
        if layer == "core":
            core_layer = self.shared_state.get("core_layer", {})
            entries = core_layer.get("entries", {})
            if topic_path:
                entry = entries.get(topic_path)
                return [entry] if entry else []
            return list(entries.values())
        elif layer == "dynamic":
            dynamic_layer = self.shared_state.get("dynamic_layer", [])
            if topic_path:
                return [entry for entry in dynamic_layer if entry.get("topic_path") == topic_path]
            return dynamic_layer
        return []

    def log_change(self, change_record: Dict[str, Any]) -> None:
        """Log a change record."""
        log_change(self.shared_state, change_record)


__all__ = ["InMemoryStorageService"]

