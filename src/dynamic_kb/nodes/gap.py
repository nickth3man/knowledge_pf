"""Gap assessment and targeted research nodes."""
from __future__ import annotations

from typing import Any, Dict, Iterable, List, Optional

from pocketflow import BatchNode, Node

from ..constants import FlowAction, KnowledgeLayer
from ..domain import ResearchTask
from ..utils.call_llm import call_llm
from ..utils.persist_entry import persist_entry
from ..utils.research import ResearchResult, research_query

from .shared import (
    SharedState,
    _core_layer,
    _dynamic_layer,
    _get_cycle,
    _get_topic,
    _guidelines,
    _slugify,
    planned_updates,
    queue_verification,
    record_change,
    replace_planned_updates,
)


class GapAnalysisNode(Node):
    """Identify coverage gaps or stale facts."""

    def prep(self, shared: SharedState) -> Dict[str, Any]:
        core_entries = _core_layer(shared).get("entries", {})
        dynamic_entries = list(_dynamic_layer(shared))
        return {
            "core_entries": core_entries,
            "dynamic_entries": dynamic_entries,
            "guidelines": _guidelines(shared),
        }

    def exec(self, prep_res: Dict[str, Any]) -> Dict[str, Any]:
        core_entries = prep_res.get("core_entries", {})
        guidelines = prep_res.get("guidelines", {})
        coverage_goals = guidelines.get("coverage_goals", [])
        existing_paths = set(core_entries.keys())
        missing = [goal for goal in coverage_goals if _slugify(goal) not in existing_paths]
        stale = [
            path for path, entry in core_entries.items() if entry.get("confidence", 0.0) < 0.5
        ]
        reasoning = call_llm(
            f"Assess gaps with missing={missing} and stale={stale}. Summarize next steps."
        )
        return {"missing": missing, "stale": stale, "reasoning": reasoning}

    def post(
        self,
        shared: SharedState,
        prep_res: Dict[str, Any],
        exec_res: Dict[str, Any],
    ) -> str:
        tasks: List[Dict[str, Any]] = []
        for topic in exec_res.get("missing", []):
            tasks.append({"type": "gap", "topic_path": _slugify(topic), "query": topic})
        for topic in exec_res.get("stale", []):
            tasks.append({"type": "gap", "topic_path": topic, "query": topic, "stale": True})
        replace_planned_updates(shared, tasks)
        action = FlowAction.NEEDS_RESEARCH if tasks else FlowAction.UP_TO_DATE
        record_change(shared, "gap_analysis", tasks=len(tasks))
        return action


class TargetedResearchNode(BatchNode):
    """Conduct research for identified gaps."""

    def prep(self, shared: SharedState) -> Iterable[ResearchTask]:
        return [task for task in planned_updates(shared) if task.get("type") == "gap"]

    def exec(self, task: ResearchTask) -> Optional[ResearchResult]:
        query = task.get("query")
        if not query:
            return None
        results = research_query(query, limit=1)
        if not results:
            return None
        enriched = dict(results[0])
        enriched["task"] = task
        return enriched

    def post(
        self,
        shared: SharedState,
        prep_res: Iterable[ResearchTask],
        exec_res_list: List[Optional[ResearchResult]],
    ) -> str:
        applied = 0
        for result in exec_res_list:
            if not result:
                continue
            task = result["task"]
            descriptor = result["descriptor"]
            document = result["document"]
            content = f"Update for {task.get('topic_path')}: {document.get('text', '')}"
            entry = {
                "layer": KnowledgeLayer.DYNAMIC,
                "topic_path": task.get("topic_path"),
                "content": content,
                "citations": [descriptor.get("url")],
                "confidence": result.get("score", 0.0),
                "expiry": None,
            }
            identifier = persist_entry(shared, entry)
            queue_verification(
                shared,
                topic_path=task.get("topic_path", ""),
                identifier=identifier,
                reason="post_research_verification",
                confidence=result.get("score", 0.0),
                source=descriptor.get("url"),
            )
            applied += 1
        replace_planned_updates(shared, [])
        record_change(shared, "targeted_research", applied=applied)
        return FlowAction.DEFAULT


class DynamicUpdateWriterNode(Node):
    """Synthesize and merge short-term updates."""

    def prep(self, shared: SharedState) -> Dict[str, Any]:
        cycle = _get_cycle(shared)
        return {
            "topic": _get_topic(shared),
            "notes": cycle.get("research_notes", []),
        }

    def exec(self, prep_res: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        notes = prep_res.get("notes", [])
        if not notes:
            return None
        topic = prep_res.get("topic", "")
        note_lines = [
            f"- {note.get('title', 'Source')}: score={note.get('score', 0.0)}"
            for note in notes
        ]
        prompt = (
            f"Draft a dynamic update for {topic} summarizing the following notes:\n"
            + "\n".join(note_lines)
        )
        summary = call_llm(prompt)
        return {
            "topic_path": _slugify(f"dynamic_{topic}"),
            "content": summary,
            "citations": [note.get("url") for note in notes if note.get("url")],
            "confidence": max(note.get("score", 0.0) for note in notes),
            "layer": KnowledgeLayer.DYNAMIC,
        }

    def post(
        self,
        shared: SharedState,
        prep_res: Dict[str, Any],
        exec_res: Optional[Dict[str, Any]],
    ) -> str:
        if not exec_res:
            return FlowAction.DEFAULT
        identifier = persist_entry(shared, exec_res)
        queue_verification(
            shared,
            topic_path=exec_res.get("topic_path", ""),
            identifier=identifier,
            reason="dynamic_update",
            confidence=exec_res.get("confidence", 0.0),
        )
        record_change(shared, "dynamic_update", topic_path=exec_res.get("topic_path"))
        return FlowAction.DEFAULT


__all__ = [
    "GapAnalysisNode",
    "TargetedResearchNode",
    "DynamicUpdateWriterNode",
]
