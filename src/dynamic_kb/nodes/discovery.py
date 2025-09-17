"""Discovery stage nodes."""
from __future__ import annotations

from typing import Any, Dict, Iterable, List

from pocketflow import BatchNode

from ..constants import FlowAction
from ..domain import ResearchNote, SourceBundle, SourceDescriptor
from ..utils.fetch_source import fetch_source_content
from ..utils.score_source import score_source
from ..utils.search_web import search_web

from .shared import (
    SharedState,
    _get_cycle,
    _get_metadata,
    _guidelines,
    _get_topic,
    record_change,
)


class DiscoverSourcesNode(BatchNode):
    """Generate and rank candidate sources for the target topic."""

    def prep(self, shared: SharedState) -> Iterable[str]:
        topic = _get_topic(shared).strip() or "general research"
        goals = _guidelines(shared).get("coverage_goals", [])
        intents: List[str] = [topic]
        intents.extend(f"{topic} {goal}".strip() for goal in goals)
        unique: List[str] = []
        seen = set()
        for intent in intents:
            normalized = " ".join(intent.split())
            if normalized and normalized not in seen:
                unique.append(normalized)
                seen.add(normalized)
        return unique

    def exec(self, intent: str) -> List[SourceDescriptor]:
        return search_web(intent, {"limit": "3"})

    def post(
        self,
        shared: SharedState,
        prep_res: Iterable[str],
        exec_res_list: List[List[SourceDescriptor]],
    ) -> str:
        cycle = _get_cycle(shared)
        candidates: List[SourceDescriptor] = []
        seen_urls = set()
        for result_set in exec_res_list:
            for descriptor in result_set:
                url = descriptor.get("url")
                if url and url not in seen_urls:
                    candidates.append(descriptor)
                    seen_urls.add(url)
        cycle["candidate_sources"] = candidates
        record_change(shared, "discover_sources", count=len(candidates))
        return FlowAction.DEFAULT


class SourceIngestNode(BatchNode):
    """Fetch and normalize documents for shortlisted sources."""

    def prep(self, shared: SharedState) -> Iterable[SourceDescriptor]:
        return list(_get_cycle(shared).get("candidate_sources", []))

    def exec(self, descriptor: SourceDescriptor) -> SourceBundle:
        document = fetch_source_content(descriptor)
        return {"descriptor": descriptor, "document": document}

    def post(
        self,
        shared: SharedState,
        prep_res: Iterable[SourceDescriptor],
        exec_res_list: List[SourceBundle],
    ) -> str:
        cycle = _get_cycle(shared)
        metadata_layer = _get_metadata(shared)
        catalog = metadata_layer.setdefault("sources_catalog", {})
        vetted: List[SourceBundle] = []
        for result in exec_res_list:
            descriptor = result.get("descriptor", {})
            document = result.get("document", {})
            url = descriptor.get("url")
            if not url or not document.get("text"):
                continue
            catalog[url] = {
                "title": descriptor.get("title"),
                "score": None,
                "retrieved_at": document.get("metadata", {}).get("retrieved_at"),
            }
            vetted.append(
                {
                    "descriptor": descriptor,
                    "document": document,
                }
            )
        cycle["vetted_sources"] = vetted
        record_change(shared, "ingest_sources", count=len(vetted))
        return FlowAction.DEFAULT


class SourceCredibilityNode(BatchNode):
    """Score source reliability and retain high-quality material."""

    def prep(self, shared: SharedState) -> Iterable[SourceBundle]:
        return list(_get_cycle(shared).get("vetted_sources", []))

    def exec(self, bundle: SourceBundle) -> dict:
        return score_source(bundle.get("document", {}))

    def post(
        self,
        shared: SharedState,
        prep_res: Iterable[Dict[str, Any]],
        exec_res_list: List[Dict[str, Any]],
    ) -> str:
        cycle = _get_cycle(shared)
        metadata_layer = _get_metadata(shared)
        catalog = metadata_layer.setdefault("sources_catalog", {})
        threshold = _guidelines(shared).get("credibility_threshold", 0.0)

        bundles = list(prep_res)
        curated: List[SourceBundle] = []
        notes: List[ResearchNote] = []
        for bundle, score_info in zip(bundles, exec_res_list):
            descriptor = bundle.get("descriptor", {})
            document = bundle.get("document", {})
            note = {
                "url": descriptor.get("url"),
                "title": descriptor.get("title"),
                "score": score_info.get("score", 0.0),
                "rationale": score_info.get("rationale", ""),
            }
            notes.append(note)
            if score_info.get("score", 0.0) >= threshold:
                enriched = dict(bundle)
                enriched["score"] = score_info.get("score", 0.0)
                enriched["rationale"] = score_info.get("rationale", "")
                curated.append(enriched)
                url = descriptor.get("url")
                if url:
                    catalog.setdefault(url, {})
                    catalog[url]["score"] = score_info.get("score", 0.0)
                    catalog[url]["title"] = descriptor.get("title")
                    catalog[url]["retrieved_at"] = document.get("metadata", {}).get(
                        "retrieved_at"
                    )
        cycle["vetted_sources"] = curated
        cycle["research_notes"] = notes
        record_change(shared, "score_sources", kept=len(curated), reviewed=len(bundles))
        return FlowAction.DEFAULT


__all__ = [
    "DiscoverSourcesNode",
    "SourceIngestNode",
    "SourceCredibilityNode",
]
