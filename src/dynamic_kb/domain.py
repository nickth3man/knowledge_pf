"""Domain-level type declarations used across the Dynamic Knowledge Base."""
from __future__ import annotations

from typing import Any, Dict, List, Literal, TypedDict

from .constants import KnowledgeLayer


SharedState = Dict[str, Any]
Embedding = List[float]

LayerName = Literal[
    KnowledgeLayer.CORE.value,
    KnowledgeLayer.DYNAMIC.value,
]


class ChangeRecord(TypedDict, total=False):
    timestamp: str
    action: str
    actor: str
    count: int
    question: str
    kept: int
    reviewed: int
    issues: int
    removals: int
    topic_path: str


class SourceDescriptor(TypedDict, total=False):
    url: str
    title: str
    snippet: str
    keywords: List[str]
    published_at: str


class DocumentMetadata(TypedDict, total=False):
    url: str
    title: str
    retrieved_at: str
    published_at: str


class DocumentPayload(TypedDict, total=False):
    text: str
    metadata: DocumentMetadata


class SourceBundle(TypedDict, total=False):
    descriptor: SourceDescriptor
    document: DocumentPayload
    score: float
    rationale: str


class ResearchNote(TypedDict, total=False):
    url: str
    title: str
    score: float
    rationale: str


class PlannedUpdate(TypedDict, total=False):
    layer: LayerName
    topic_path: str
    content: str
    citations: List[str]
    confidence: float
    embedding: Embedding
    last_reviewed: str
    expiry: str
    score: float
    rationale: str


class ResearchTask(TypedDict, total=False):
    type: str
    topic_path: str
    query: str
    stale: bool


class VerificationItem(TypedDict, total=False):
    topic_path: str
    identifier: str
    reason: str
    confidence: float
    source: str


class RetrievedChunk(TypedDict, total=False):
    chunk_text: str
    embedding: Embedding
    metadata: Dict[str, Any]
    score: float


class EntryPayload(TypedDict, total=False):
    layer: LayerName
    topic_path: str
    title: str
    content: str
    citations: List[str]
    confidence: float
    embedding: Embedding
    expiry: str
    last_reviewed: str


__all__ = [
    "ChangeRecord",
    "DocumentMetadata",
    "DocumentPayload",
    "Embedding",
    "EntryPayload",
    "LayerName",
    "PlannedUpdate",
    "ResearchNote",
    "ResearchTask",
    "RetrievedChunk",
    "SharedState",
    "SourceBundle",
    "SourceDescriptor",
    "VerificationItem",
]
