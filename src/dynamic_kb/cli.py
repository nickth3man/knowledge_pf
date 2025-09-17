"""Entry point for the Dynamic Knowledge Base system."""
from __future__ import annotations

from typing import Any, Callable, Dict, List

from pocketflow import Flow

from .constants import SharedKey
from .flows import (
    create_audit_flow,
    create_gap_fill_flow,
    create_initial_research_flow,
    create_master_flow,
    create_query_handling_flow,
)
from .shared_state import create_shared_state
from .nodes.shared import query_session

FlowFactory = Callable[[], Flow]

FLOW_MAP: Dict[str, FlowFactory] = {
    "master": create_master_flow,
    "initial": create_initial_research_flow,
    "gap": create_gap_fill_flow,
    "audit": create_audit_flow,
    "query": create_query_handling_flow,
}


def get_flow_factory(flow_name: str) -> FlowFactory:
    """Return the flow factory associated with ``flow_name``.

    Raises ``ValueError`` for unknown flow identifiers to preserve the CLI contract.
    """
    try:
        return FLOW_MAP[flow_name]
    except KeyError as exc:  # pragma: no cover - defensive guard
        options = ", ".join(sorted(FLOW_MAP))
        raise ValueError(f"Unknown flow '{flow_name}'. Expected one of: {options}") from exc


def main(
    topic: str,
    coverage_goals: List[str] | None = None,
    flow_name: str = "master",
    question: str | None = None,
) -> Dict[str, Any]:
    """Run the selected flow for the provided topic and return the shared store."""
    shared = create_shared_state(topic, coverage_goals or [])
    if question:
        query_session(shared)["question"] = question

    flow_factory = get_flow_factory(flow_name)
    flow = flow_factory()
    flow.run(shared)
    return shared


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Dynamic Knowledge Base bootstrapper")
    parser.add_argument("topic", help="Topic to research")
    parser.add_argument(
        "--goal",
        dest="goals",
        action="append",
        default=[],
        help="Optional coverage goal (can be repeated)",
    )
    parser.add_argument(
        "--flow",
        choices=sorted(FLOW_MAP.keys()),
        default="master",
        help="Which flow to run",
    )
    parser.add_argument(
        "--question",
        default="",
        help="Optional user question for the query flow",
    )
    args = parser.parse_args()

    shared_state = main(args.topic, args.goals, args.flow, args.question or None)

    print("Run completed for flow:", args.flow)
    core_layer = shared_state[SharedKey.CORE.value]
    dynamic_layer = shared_state[SharedKey.DYNAMIC.value]
    query_session = shared_state.get(SharedKey.QUERY_SESSION.value, {})

    print("Core entries:", list(core_layer["entries"].keys()))
    print("Dynamic entries:", len(dynamic_layer))
    if query_session.get("answer"):
        print("Answer:", query_session["answer"])



