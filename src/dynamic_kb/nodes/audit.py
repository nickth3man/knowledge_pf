"""Audit and validation nodes."""
from __future__ import annotations

from typing import Any, Dict, Iterable, List

from pocketflow import BatchNode, Node

from ..constants import FlowAction, KnowledgeLayer, VerificationStatus
from ..utils.call_llm import call_llm
from ..utils.persist_entry import persist_entry

from .shared import (
    SharedState,
    _core_layer,
    _dynamic_layer,
    _get_verification,
    _slugify,
    extend_removal_queue,
    planned_updates,
    pop_removal_queue,
    record_change,
    replace_planned_updates,
)


class ValidationScanNode(BatchNode):
    """Run scheduled fact-checks and validations."""

    def prep(self, shared: SharedState) -> Iterable[Dict[str, Any]]:
        return list(_get_verification(shared).get("open_items", []))

    def exec(self, item: Dict[str, Any]) -> Dict[str, Any]:
        confidence = item.get("confidence", 0.0)
        if confidence < 0.2:
            status = VerificationStatus.REMOVE
        elif confidence < 0.4:
            status = VerificationStatus.NEEDS_CORRECTION
        else:
            status = VerificationStatus.CLEAN
        return {"item": item, "status": status}

    def post(
        self,
        shared: SharedState,
        prep_res: Iterable[Dict[str, Any]],
        exec_res_list: List[Dict[str, Any]],
    ) -> str:
        verification = _get_verification(shared)
        fact_log = verification.setdefault("fact_check_log", [])
        corrections: List[Dict[str, Any]] = []
        removals: List[Dict[str, Any]] = []
        remaining: List[Dict[str, Any]] = []
        for result in exec_res_list:
            item = result.get("item", {})
            raw_status = result.get("status", VerificationStatus.CLEAN)
            try:
                status = (
                    raw_status
                    if isinstance(raw_status, VerificationStatus)
                    else VerificationStatus(raw_status)
                )
            except ValueError:
                status = VerificationStatus.CLEAN
            fact_log.append({"item": item, "status": status.value})
            if status is VerificationStatus.REMOVE:
                removals.append({"topic_path": item.get("topic_path")})
            elif status is VerificationStatus.NEEDS_CORRECTION:
                corrections.append({"type": "correction", "target": item})
            else:
                remaining.append(item)
        verification["open_items"] = remaining
        replace_planned_updates(shared, corrections)
        if removals:
            extend_removal_queue(shared, removals)
        action = FlowAction.NEEDS_CORRECTION if corrections else FlowAction.CLEAN
        record_change(
            shared,
            "validation_scan",
            issues=len(corrections),
            removals=len(removals),
        )
        return action


class CorrectionPlannerNode(Node):
    """Draft corrections for outdated or incorrect facts."""

    def prep(self, shared: SharedState) -> List[Dict[str, Any]]:
        return [
            update
            for update in planned_updates(shared)
            if update.get("type") == "correction"
        ]

    def exec(self, corrections: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        planned: List[Dict[str, Any]] = []
        for correction in corrections:
            target = correction.get("target", {})
            topic_path = target.get("topic_path", "")
            prompt = f"Draft a corrected statement for {topic_path}."
            revision = call_llm(prompt)
            planned.append(
                {
                    "layer": KnowledgeLayer.CORE,
                    "topic_path": topic_path or _slugify("correction"),
                    "content": revision,
                    "citations": [target.get("source")],
                    "confidence": max(target.get("confidence", 0.3), 0.5),
                }
            )
        return planned

    def post(
        self,
        shared: SharedState,
        prep_res: List[Dict[str, Any]],
        exec_res: List[Dict[str, Any]],
    ) -> str:
        for update in exec_res:
            persist_entry(shared, update)
        replace_planned_updates(shared, [])
        record_change(shared, "corrections_applied", count=len(exec_res))
        return FlowAction.DEFAULT


class FalseInfoRemovalNode(Node):
    """Archive or remove debunked content."""

    def prep(self, shared: SharedState) -> List[Dict[str, Any]]:
        return pop_removal_queue(shared)

    def exec(self, removals: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return removals

    def post(
        self,
        shared: SharedState,
        prep_res: List[Dict[str, Any]],
        exec_res: List[Dict[str, Any]],
    ) -> str:
        core_entries = _core_layer(shared).setdefault("entries", {})
        dynamic_entries = _dynamic_layer(shared)
        for item in exec_res:
            topic_path = item.get("topic_path")
            if topic_path in core_entries:
                core_entries.pop(topic_path, None)
            dynamic_entries[:] = [
                entry for entry in dynamic_entries if entry.get("topic_path") != topic_path
            ]
            record_change(shared, "remove_entry", topic_path=topic_path)
        return FlowAction.DEFAULT


__all__ = [
    "ValidationScanNode",
    "CorrectionPlannerNode",
    "FalseInfoRemovalNode",
]
