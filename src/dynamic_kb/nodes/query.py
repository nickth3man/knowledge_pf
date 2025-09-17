"""Query handling nodes."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from pocketflow import Node

from ..constants import FlowAction, KnowledgeLayer
from ..domain import RetrievedChunk
from ..utils.call_llm import call_llm
from ..utils.chunk_embed import chunk_and_embed
from ..utils.persist_entry import persist_entry
from ..utils.research import research_query

from .shared import (
    SharedState,
    _core_layer,
    _dynamic_layer,
    _slugify,
    append_retrieved_chunk,
    query_session,
    reset_query_session,
    queue_verification,
    record_change,
    set_coverage_decision,
    set_query_answer,
)


class QueryRetrievalNode(Node):
    """Gather context for a user question."""

    def prep(self, shared: SharedState) -> Dict[str, Any]:
        session = query_session(shared)
        core_entries = _core_layer(shared).get("entries", {})
        dynamic_entries = list(_dynamic_layer(shared))
        return {
            "question": session.get("question", ""),
            "core_entries": core_entries,
            "dynamic_entries": dynamic_entries,
        }

    def exec(self, prep_res: Dict[str, Any]) -> List[RetrievedChunk]:
        retrieved: List[RetrievedChunk] = []
        for topic_path, entry in prep_res.get("core_entries", {}).items():
            context = f"{topic_path}: {entry.get('summary', '')}"
            chunks = chunk_and_embed(context, {"url": topic_path})
            for chunk in chunks:
                chunk["score"] = 0.6
                retrieved.append(chunk)
        for dynamic_entry in prep_res.get("dynamic_entries", []):
            context = dynamic_entry.get("content", "")
            chunks = chunk_and_embed(
                context, {"url": dynamic_entry.get("topic_path", "dynamic")}
            )
            for chunk in chunks:
                chunk["score"] = 0.4
                retrieved.append(chunk)
        return retrieved

    def post(
        self,
        shared: SharedState,
        prep_res: Dict[str, Any],
        exec_res: List[Dict[str, Any]],
    ) -> str:
        query_session(shared)["retrieved_chunks"] = exec_res
        return FlowAction.DEFAULT


class CoverageDecisionNode(Node):
    """Decide whether additional research is necessary."""

    def prep(self, shared: SharedState) -> Dict[str, Any]:
        session = query_session(shared)
        return {
            "question": session.get("question", ""),
            "retrieved_chunks": session.get("retrieved_chunks", []),
        }

    def exec(self, prep_res: Dict[str, Any]) -> str:
        retrieved = prep_res.get("retrieved_chunks", [])
        return FlowAction.COMPLETE if retrieved else FlowAction.NEEDS_RESEARCH

    def post(
        self,
        shared: SharedState,
        prep_res: Dict[str, Any],
        exec_res: str,
    ) -> str:
        set_coverage_decision(shared, exec_res)
        return exec_res


class QueryResearchNode(Node):
    """Perform rapid research to answer under-covered queries."""

    def prep(self, shared: SharedState) -> Dict[str, Any]:
        session = query_session(shared)
        return {
            "question": session.get("question", ""),
        }

    def exec(self, prep_res: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        question = prep_res.get("question")
        if not question:
            return None
        results = research_query(question, limit=1)
        if not results:
            return None
        first = results[0]
        return {
            "descriptor": first["descriptor"],
            "document": first["document"],
            "score": first["score"],
        }

    def post(
        self,
        shared: SharedState,
        prep_res: Dict[str, Any],
        exec_res: Optional[Dict[str, Any]],
    ) -> str:
        if not exec_res:
            return FlowAction.DEFAULT
        descriptor = exec_res["descriptor"]
        document = exec_res["document"]
        content = f"Query update: {document.get('text', '')}"
        topic_path = _slugify(descriptor.get("title", descriptor.get("url", "query")))
        identifier = persist_entry(
            shared,
            {
                "layer": KnowledgeLayer.DYNAMIC,
                "topic_path": topic_path,
                "content": content,
                "citations": [descriptor.get("url")],
                "confidence": exec_res.get("score", 0.0),
            },
        )
        append_retrieved_chunk(
            shared,
            {
                "chunk_text": content,
                "embedding": [],
                "metadata": {"url": descriptor.get("url")},
                "score": exec_res.get("score", 0.0),
            },
        )
        queue_verification(
            shared,
            topic_path=topic_path,
            identifier=identifier,
            reason="query_research",
            confidence=exec_res.get("score", 0.0),
            source=descriptor.get("url"),
        )
        record_change(shared, "query_research", topic_path=topic_path)
        return FlowAction.DEFAULT


class ResponseComposerNode(Node):
    """Compose an answer with citations."""

    def prep(self, shared: SharedState) -> Dict[str, Any]:
        session = query_session(shared)
        return {
            "question": session.get("question", ""),
            "retrieved_chunks": session.get("retrieved_chunks", []),
        }

    def exec(self, prep_res: Dict[str, Any]) -> str:
        question = prep_res.get("question", "")
        context = "\n".join(
            chunk.get("chunk_text", "") for chunk in prep_res.get("retrieved_chunks", [])
        )
        prompt = (
            f"Answer the question: {question}.\n"
            f"Use the following context with citations: {context}"
        )
        return call_llm(prompt)

    def post(
        self,
        shared: SharedState,
        prep_res: Dict[str, Any],
        exec_res: str,
    ) -> str:
        set_query_answer(shared, exec_res)
        return FlowAction.DEFAULT


class AnswerLoggerNode(Node):
    """Persist query outcomes and reset session state."""

    def prep(self, shared: SharedState) -> Dict[str, Any]:
        return query_session(shared)

    def exec(self, prep_res: Dict[str, Any]) -> Dict[str, Any]:
        return dict(prep_res)

    def post(
        self,
        shared: SharedState,
        prep_res: Dict[str, Any],
        exec_res: Dict[str, Any],
    ) -> str:
        record_change(shared, "answer_logged", question=exec_res.get("question"))
        reset_query_session(shared)
        return FlowAction.DEFAULT


__all__ = [
    "QueryRetrievalNode",
    "CoverageDecisionNode",
    "QueryResearchNode",
    "ResponseComposerNode",
    "AnswerLoggerNode",
]
