"""Project-wide enums and string constants for flows and shared store schemas."""
from __future__ import annotations

from enum import StrEnum, unique


@unique
class FlowAction(StrEnum):
    """Named PocketFlow transition labels used across nodes."""

    DEFAULT = "default"
    COMPLETE = "complete"
    NEEDS_RESEARCH = "needs_research"
    UP_TO_DATE = "up_to_date"
    NEEDS_CORRECTION = "needs_correction"
    CLEAN = "clean"


@unique
class VerificationStatus(StrEnum):
    """Classification labels emitted during verification scans."""

    REMOVE = "remove"
    NEEDS_CORRECTION = "needs_correction"
    CLEAN = "clean"


@unique
class KnowledgeLayer(StrEnum):
    """Valid knowledge base layers supported by ``persist_entry``."""

    CORE = "core"
    DYNAMIC = "dynamic"


@unique
class SharedKey(StrEnum):
    """Top-level keys used inside the shared store."""

    TOPIC = "topic"
    GUIDELINES = "research_guidelines"
    CORE = "core_layer"
    DYNAMIC = "dynamic_layer"
    METADATA = "metadata_layer"
    VERIFICATION = "verification_layer"
    CYCLE_STATE = "cycle_state"
    QUERY_SESSION = "query_session"


__all__ = ["FlowAction", "VerificationStatus", "KnowledgeLayer", "SharedKey"]
