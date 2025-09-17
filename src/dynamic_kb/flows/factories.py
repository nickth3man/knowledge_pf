"""Flow factories for the Dynamic Knowledge Base system."""
from __future__ import annotations

from pocketflow import Flow

from ..constants import FlowAction
from ..nodes import (
    AnswerLoggerNode,
    CorrectionPlannerNode,
    CoverageDecisionNode,
    CorePersistenceNode,
    DiscoverSourcesNode,
    DynamicUpdateWriterNode,
    FalseInfoRemovalNode,
    GapAnalysisNode,
    QueryResearchNode,
    QueryRetrievalNode,
    ResponseComposerNode,
    SourceCredibilityNode,
    SourceIngestNode,
    SynthesizeCoreNode,
    TargetedResearchNode,
    ValidationScanNode,
)


def _build_initial_research_stage():
    """Assemble discovery → ingestion → credibility → synthesis → persistence chain."""
    discover = DiscoverSourcesNode()
    ingest = SourceIngestNode()
    credibility = SourceCredibilityNode()
    synthesize = SynthesizeCoreNode()
    persist = CorePersistenceNode()

    discover >> ingest >> credibility >> synthesize >> persist
    return discover, persist


def _build_gap_stage():
    """Assemble gap analysis with optional targeted research and dynamic writer."""
    gap = GapAnalysisNode()
    targeted = TargetedResearchNode()
    dynamic = DynamicUpdateWriterNode()

    gap - FlowAction.NEEDS_RESEARCH >> targeted >> dynamic
    gap - FlowAction.UP_TO_DATE >> dynamic
    return gap, dynamic


def _build_audit_stage():
    """Chain validation scan, correction planning, and removal handling."""
    validation = ValidationScanNode()
    correction = CorrectionPlannerNode()
    removal = FalseInfoRemovalNode()

    validation - FlowAction.NEEDS_CORRECTION >> correction >> removal
    validation - FlowAction.CLEAN >> removal
    return validation, removal


def _build_query_stage():
    """Connect retrieval, coverage decision, optional research, response, and logging."""
    retrieval = QueryRetrievalNode()
    decision = CoverageDecisionNode()
    research = QueryResearchNode()
    response = ResponseComposerNode()
    logger = AnswerLoggerNode()

    retrieval >> decision
    decision - FlowAction.COMPLETE >> response
    decision - FlowAction.NEEDS_RESEARCH >> research
    research >> response
    response >> logger

    return retrieval, logger


def create_initial_research_flow() -> Flow:
    start, _ = _build_initial_research_stage()
    return Flow(start=start)


def create_gap_fill_flow() -> Flow:
    start, _ = _build_gap_stage()
    return Flow(start=start)


def create_audit_flow() -> Flow:
    start, _ = _build_audit_stage()
    return Flow(start=start)


def create_query_handling_flow() -> Flow:
    start, _ = _build_query_stage()
    return Flow(start=start)


def create_master_flow() -> Flow:
    init_start, init_end = _build_initial_research_stage()
    gap_start, gap_end = _build_gap_stage()
    audit_start, audit_end = _build_audit_stage()
    query_start, _ = _build_query_stage()

    init_end >> gap_start
    gap_end >> audit_start
    audit_end >> query_start

    return Flow(start=init_start)
