"""Dynamic Knowledge Base package.

Modules are grouped by responsibility:
- flows: PocketFlow factories wiring together lifecycle stages
- nodes: individual stage implementations that operate on the shared store
- utils: deterministic helpers and adapters shared across nodes
"""

from .cli import FLOW_MAP, FlowFactory, get_flow_factory, main

__all__ = ["FLOW_MAP", "FlowFactory", "get_flow_factory", "main"]
