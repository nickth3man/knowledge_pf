"""Minimal PocketFlow implementation for deterministic flows."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Optional

DEFAULT_ACTION = "default"


class Node:
    """Base synchronous node that supports simple prep/exec/post hooks."""

    def __init__(self) -> None:
        self.params: Dict[str, Any] = {}
        self._routes: Dict[str, Node] = {}

    # Construction helpers -------------------------------------------------
    def set_params(self, params: Dict[str, Any]) -> Node:
        self.params = dict(params)
        return self

    def add_route(self, action: str, node: Node) -> Node:
        self._routes[action] = node
        return node

    def __rshift__(self, other: Node) -> Node:
        return self.add_route(DEFAULT_ACTION, other)

    def __sub__(self, action: str) -> "RouteBuilder":
        return RouteBuilder(self, action)

    # Execution lifecycle --------------------------------------------------
    def prep(self, shared: Dict[str, Any]) -> Any:  # pragma: no cover - default hook
        return None

    def exec(self, prep_res: Any) -> Any:  # pragma: no cover - default hook
        return prep_res

    def post(self, shared: Dict[str, Any], prep_res: Any, exec_res: Any) -> Optional[str]:  # pragma: no cover - default hook
        return DEFAULT_ACTION

    def run(self, shared: Dict[str, Any]) -> str:
        prep_res = self.prep(shared)
        exec_res = self.exec(prep_res)
        action = self.post(shared, prep_res, exec_res)
        return action or DEFAULT_ACTION


class BatchNode(Node):
    """Node that processes an iterable of items sequentially."""

    def prep(self, shared: Dict[str, Any]) -> Iterable[Any]:  # pragma: no cover - default hook
        return []

    def exec(self, item: Any) -> Any:  # pragma: no cover - default hook
        return item

    def post(
        self,
        shared: Dict[str, Any],
        prep_res: Iterable[Any],
        exec_res_list: List[Any],
    ) -> Optional[str]:  # pragma: no cover - default hook
        return DEFAULT_ACTION

    def run(self, shared: Dict[str, Any]) -> str:
        iterable = list(self.prep(shared))
        exec_results: List[Any] = []
        for item in iterable:
            exec_results.append(self.exec(item))
        action = self.post(shared, iterable, exec_results)
        return action or DEFAULT_ACTION


class Flow:
    """Directed acyclic execution graph rooted at a start node."""

    def __init__(self, start: Node) -> None:
        self.start = start
        self.params: Dict[str, Any] = {}

    def set_params(self, params: Dict[str, Any]) -> Flow:
        self.params = dict(params)
        return self

    def run(self, shared: Dict[str, Any]) -> None:
        current: Optional[Node] = self.start
        while current is not None:
            if self.params:
                merged = dict(current.params)
                merged.update(self.params)
                current.params = merged
            action = current.run(shared)
            next_node = current._routes.get(action)
            if next_node is None and action != DEFAULT_ACTION:
                next_node = current._routes.get(DEFAULT_ACTION)
            current = next_node


@dataclass
class RouteBuilder:
    """Helper that enables node - "action" >> other syntax."""

    node: Node
    action: str

    def __rshift__(self, other: Node) -> Node:
        return self.node.add_route(self.action, other)


__all__ = ["Node", "BatchNode", "Flow", "DEFAULT_ACTION"]
