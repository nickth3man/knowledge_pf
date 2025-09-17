"""Shared store helpers for the Dynamic Knowledge Base system."""
from __future__ import annotations

from typing import List, Optional

from .constants import SharedKey
from .domain import SharedState
from .utils.time import utc_now



def create_shared_state(
    topic: str,
    coverage_goals: Optional[List[str]] = None,
    credibility_threshold: float = 0.4,
    update_interval_days: int = 14,
) -> SharedState:
    """Create the shared store structure defined in docs/design.md."""
    goals = coverage_goals or []
    now = utc_now()
    return {
        SharedKey.TOPIC.value: topic,
        SharedKey.GUIDELINES.value: {
            "coverage_goals": goals,
            "credibility_threshold": credibility_threshold,
            "update_interval_days": update_interval_days,
        },
        SharedKey.CORE.value: {
            "entries": {},
            "embeddings_index": {},
        },
        SharedKey.DYNAMIC.value: [],
        SharedKey.VERIFICATION.value: {
            "open_items": [],
            "fact_check_log": [],
        },
        SharedKey.METADATA.value: {
            "sources_catalog": {},
            "change_history": [],
        },
        SharedKey.CYCLE_STATE.value: {
            "candidate_sources": [],
            "vetted_sources": [],
            "research_notes": [],
            "planned_updates": [],
            "last_cycle_started": now,
        },
        SharedKey.QUERY_SESSION.value: {
            "question": "",
            "retrieved_chunks": [],
            "coverage_decision": "",
            "answer": "",
        },
    }
