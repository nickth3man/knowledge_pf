"""Persistence helper for shared store updates."""
from __future__ import annotations

from uuid import uuid4

from ..constants import KnowledgeLayer, SharedKey
from ..domain import EntryPayload, SharedState

from .time import utc_now


def persist_entry(shared: SharedState, entry: EntryPayload) -> str:
    """Persist an entry payload into the appropriate knowledge layer."""
    try:
        layer = KnowledgeLayer(entry.get("layer"))
    except ValueError as exc:  # pragma: no cover - defensive programming
        raise ValueError("Unsupported layer for persistence") from exc

    topic_path = entry.get("topic_path") or entry.get("title") or str(uuid4())
    content = entry.get("content", "")
    citations = entry.get("citations", [])
    confidence = entry.get("confidence", 0.0)
    timestamp = entry.get("last_reviewed") or utc_now()

    if layer is KnowledgeLayer.CORE:
        core_layer = shared.setdefault(SharedKey.CORE.value, {})
        entries = core_layer.setdefault("entries", {})
        embeddings_index = core_layer.setdefault("embeddings_index", {})
        entries[topic_path] = {
            "summary": content,
            "citations": citations,
            "last_reviewed": timestamp,
            "confidence": confidence,
        }
        if entry.get("embedding") is not None:
            embeddings_index[topic_path] = entry["embedding"]
    else:
        dynamic_layer = shared.setdefault(SharedKey.DYNAMIC.value, [])
        dynamic_layer.append(
            {
                "topic_path": topic_path,
                "content": content,
                "citations": citations,
                "confidence": confidence,
                "expiry": entry.get("expiry"),
            }
        )

    return f"{layer.value}:{topic_path}"


if __name__ == "__main__":
    from shared_state import create_shared_state

    store = create_shared_state("renewable energy")
    identifier = persist_entry(
        store,
        {
            "layer": KnowledgeLayer.CORE,
            "topic_path": "overview",
            "content": "Synthetic core summary",
            "citations": ["https://example.org/overview"],
            "confidence": 0.8,
            "embedding": [0.1, 0.2, 0.3],
        },
    )
    print(identifier)
