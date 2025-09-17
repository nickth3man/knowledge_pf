"""Shared helpers for Dynamic Knowledge Base nodes."""
from __future__ import annotations

from typing import Any, Dict, Iterable, List, Optional

from ..constants import SharedKey
from ..domain import ChangeRecord, RetrievedChunk, SharedState, VerificationItem
from ..utils.change_log import log_change


def _slugify(value: str) -> str:
    clean = "".join(ch if ch.isalnum() else "_" for ch in value.lower())
    parts = [part for part in clean.split("_") if part]
    return "_".join(parts) or "entry"


def _average_embedding(embeddings: List[List[float]]) -> List[float]:
    if not embeddings:
        return []
    dims = len(embeddings[0])
    return [
        round(sum(vector[i] for vector in embeddings) / len(embeddings), 6)
        for i in range(dims)
    ]


def _get_cycle(shared: SharedState) -> Dict[str, Any]:
    return shared.setdefault(SharedKey.CYCLE_STATE.value, {})


def _get_metadata(shared: SharedState) -> Dict[str, Any]:
    return shared.setdefault(
        SharedKey.METADATA.value,
        {"sources_catalog": {}, "change_history": []},
    )


def _get_verification(shared: SharedState) -> Dict[str, Any]:
    return shared.setdefault(
        SharedKey.VERIFICATION.value,
        {"open_items": [], "fact_check_log": []},
    )


def _guidelines(shared: SharedState) -> Dict[str, Any]:
    return shared.setdefault(SharedKey.GUIDELINES.value, {})


def _get_topic(shared: SharedState) -> str:
    return str(shared.get(SharedKey.TOPIC.value, ""))


def _core_layer(shared: SharedState) -> Dict[str, Any]:
    return shared.setdefault(
        SharedKey.CORE.value, {"entries": {}, "embeddings_index": {}}
    )


def _dynamic_layer(shared: SharedState) -> List[Dict[str, Any]]:
    return shared.setdefault(SharedKey.DYNAMIC.value, [])


def _get_query_session(shared: SharedState) -> Dict[str, Any]:
    session = shared.setdefault(SharedKey.QUERY_SESSION.value, {})
    session.setdefault("question", "")
    session.setdefault("retrieved_chunks", [])
    session.setdefault("coverage_decision", "")
    session.setdefault("answer", "")
    return session


def record_change(shared: SharedState, action: str, **payload: Any) -> None:
    """Write a timestamped change record with a consistent schema."""
    change: ChangeRecord = {"action": action}
    if payload:
        change.update(payload)
    log_change(shared, change)


def reset_query_session(shared: SharedState) -> Dict[str, Any]:
    """Reset query session keys to their default empty values."""
    session = {
        "question": "",
        "retrieved_chunks": [],
        "coverage_decision": "",
        "answer": "",
    }
    shared[SharedKey.QUERY_SESSION.value] = session
    return session


def query_session(shared: SharedState) -> Dict[str, Any]:
    """Return the active query session, ensuring default keys are present."""
    return _get_query_session(shared)


def append_retrieved_chunk(shared: SharedState, chunk: RetrievedChunk) -> None:
    """Append a retrieved chunk to the current query session."""
    _get_query_session(shared).setdefault("retrieved_chunks", []).append(chunk)


def set_query_answer(shared: SharedState, answer: str) -> None:
    """Store the composed answer in the query session."""
    _get_query_session(shared)["answer"] = answer


def set_coverage_decision(shared: SharedState, decision: str) -> None:
    """Persist the coverage decision emitted by CoverageDecisionNode."""
    _get_query_session(shared)["coverage_decision"] = decision


def planned_updates(shared: SharedState) -> List[Dict[str, Any]]:
    """Return the current list of planned updates in the cycle state."""
    return _get_cycle(shared).setdefault("planned_updates", [])


def replace_planned_updates(shared: SharedState, updates: Iterable[Dict[str, Any]]) -> None:
    """Overwrite planned updates in the cycle state with ``updates``."""
    _get_cycle(shared)["planned_updates"] = list(updates)


def extend_removal_queue(shared: SharedState, removals: Iterable[Dict[str, Any]]) -> None:
    """Extend the removal queue with additional entries."""
    queue = _get_cycle(shared).setdefault("removal_queue", [])
    queue.extend(removals)


def pop_removal_queue(shared: SharedState) -> List[Dict[str, Any]]:
    """Return and clear the pending removal queue."""
    cycle = _get_cycle(shared)
    removals = list(cycle.get("removal_queue", []))
    cycle["removal_queue"] = []
    return removals


def queue_verification(
    shared: SharedState,
    *,
    topic_path: str,
    identifier: str,
    reason: str,
    confidence: float,
    source: Optional[str] = None,
) -> VerificationItem:
    """Append a verification item and return the stored record."""
    item: VerificationItem = {
        "topic_path": topic_path,
        "identifier": identifier,
        "reason": reason,
        "confidence": confidence,
    }
    if source:
        item["source"] = source

    _get_verification(shared).setdefault("open_items", []).append(item)
    return item


__all__ = [
    "SharedState",
    "_slugify",
    "_average_embedding",
    "_get_cycle",
    "_get_metadata",
    "_get_verification",
    "_guidelines",
    "_get_topic",
    "_core_layer",
    "_dynamic_layer",
    "query_session",
    "append_retrieved_chunk",
    "set_query_answer",
    "set_coverage_decision",
    "planned_updates",
    "replace_planned_updates",
    "extend_removal_queue",
    "pop_removal_queue",
    "record_change",
    "reset_query_session",
    "queue_verification",
]
