"""Synthesis stage nodes."""
from __future__ import annotations

from typing import Any, Dict, List

from pocketflow import Node

from ..constants import FlowAction, KnowledgeLayer
from ..domain import Embedding, PlannedUpdate
from ..utils.call_llm import call_llm
from ..utils.chunk_embed import chunk_and_embed
from ..utils.persist_entry import persist_entry

from .shared import (
    SharedState,
    _average_embedding,
    _core_layer,
    _get_cycle,
    _get_topic,
    _slugify,
    planned_updates,
    record_change,
    replace_planned_updates,
)


class SynthesizeCoreNode(Node):
    """Summarize curated sources into core knowledge entries."""

    def prep(self, shared: SharedState) -> Dict[str, Any]:
        cycle = _get_cycle(shared)
        return {
            "topic": _get_topic(shared),
            "sources": cycle.get("vetted_sources", []),
        }

    def exec(self, prep_res: Dict[str, Any]) -> List[PlannedUpdate]:
        topic = prep_res.get("topic", "")
        sources = prep_res.get("sources", [])
        updates: List[PlannedUpdate] = []
        for bundle in sources:
            descriptor = bundle.get("descriptor", {})
            document = bundle.get("document", {})
            title = descriptor.get("title") or descriptor.get("url", "Source")
            topic_path = _slugify(title)
            chunks = chunk_and_embed(
                document.get("text", ""), document.get("metadata", {})
            )
            embedding: Embedding = _average_embedding(
                [chunk["embedding"] for chunk in chunks]
            )
            prompt = (
                f"Create a concise canonical summary for '{topic}' using the source titled "
                f"'{title}'. Source content: {document.get('text', '')}"
            )
            summary = call_llm(prompt)
            updates.append(
                {
                    "topic_path": topic_path,
                    "content": summary,
                    "citations": [descriptor.get("url")],
                    "confidence": bundle.get("score", 0.0),
                    "embedding": embedding,
                    "last_reviewed": document.get("metadata", {}).get("retrieved_at"),
                    "layer": KnowledgeLayer.CORE,
                }
            )
        return updates

    def post(
        self,
        shared: SharedState,
        prep_res: Dict[str, Any],
        exec_res: List[Dict[str, Any]],
    ) -> str:
        core_layer = _core_layer(shared)
        entries = core_layer.setdefault("entries", {})
        embeddings_index = core_layer.setdefault("embeddings_index", {})
        replace_planned_updates(shared, exec_res)

        for update in exec_res:
            topic_path = update["topic_path"]
            entries[topic_path] = {
                "summary": update["content"],
                "citations": update.get("citations", []),
                "last_reviewed": update.get("last_reviewed"),
                "confidence": update.get("confidence", 0.0),
            }
            if update.get("embedding"):
                embeddings_index[topic_path] = update["embedding"]
        record_change(shared, "synthesize_core", count=len(exec_res))
        return FlowAction.DEFAULT


class CorePersistenceNode(Node):
    """Persist new or revised core entries."""

    def prep(self, shared: SharedState) -> List[Dict[str, Any]]:
        return [
            update
            for update in planned_updates(shared)
            if update.get("layer") == KnowledgeLayer.CORE
        ]

    def exec(self, updates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return updates

    def post(
        self,
        shared: SharedState,
        prep_res: List[Dict[str, Any]],
        exec_res: List[Dict[str, Any]],
    ) -> str:
        identifiers: List[str] = []
        for update in exec_res:
            identifiers.append(persist_entry(shared, update))
        remaining = [
            update
            for update in planned_updates(shared)
            if update.get("layer") != KnowledgeLayer.CORE
        ]
        replace_planned_updates(shared, remaining)
        record_change(shared, "persist_core", count=len(identifiers))
        return FlowAction.DEFAULT


__all__ = ["SynthesizeCoreNode", "CorePersistenceNode"]
