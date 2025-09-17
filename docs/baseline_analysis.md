# Baseline Architecture Assessment

This document captures the current state of the dynamic_kb package before any maintainability-focused restructuring. It reflects source code under src/dynamic_kb and accompanying tests in tests/ as of the latest sync.

## Executive Summary

The Dynamic Knowledge Base (DKB) system is a PocketFlow-based research automation platform that builds layered knowledge bases through orchestrated LLM workflows. The system currently passes 62 of 79 tests with 17 failures primarily in CLI integration and node error handling scenarios.

**Key Findings:**
- Well-structured modular architecture with clear separation between infrastructure, services, and business logic
- Comprehensive test suite covering unit, integration, and CLI behaviors
- Deterministic fallback mechanisms for reliable testing
- However, several test failures indicate integration issues that must be resolved before refactoring
- Mixed architectural patterns (service locator + direct imports) create coupling concerns
- Some nodes have duplicated persistence logic requiring consolidation

## Architectural Layers & Dependencies
- Interface layer
  - dynamic_kb.cli.main(topic, coverage_goals, flow_name, question) serves as the primary programmatic entry point and is also invoked by python -m dynamic_kb.
  - FLOW_MAP in dynamic_kb.cli enumerates supported flows (master, initial, gap, audit, query).
- Flow composition (dynamic_kb.flows.factories)
  - Flow factories assemble PocketFlow nodes for each lifecycle stage. Builders return both start/end nodes, enabling reuse inside the master flow.
  - Flow actions come from dynamic_kb.constants.FlowAction; transitions rely on PocketFlow string-based routing.
- Node implementations (dynamic_kb.nodes)
  - Modules group nodes by lifecycle: discovery, synthesis, gap, audit, query.
  - Shared helpers in dynamic_kb.nodes.shared mediate all access to the shared store structure defined in docs/design.md.
  - Nodes depend on deterministic utilities for research, persistence, change logging, and embeddings. Most nodes are synchronous Node classes; discovery and validation stages use BatchNode.
- Domain contracts
  - dynamic_kb.domain centralises TypedDict aliases for change records, research bundles, planned updates, verification items, and more.
  - dynamic_kb.constants.SharedKey defines the shared-store schema; KnowledgeLayer governs persistence targets (core vs dynamic layers).
- Utility layer (dynamic_kb.utils)
  - Deterministic adapters mirror external capabilities such as LLM calls, search, fetch, scoring, chunking, persistence, and time.
  - dynamic_kb.utils.research.research_query composes search->fetch->score into a single reusable helper.
- PocketFlow runtime (src/pocketflow) provides a minimal implementation of Node, BatchNode, and Flow needed by the project.

## Functional Behaviour Summary
- Initial Research Flow
  1. Discover ranked source descriptors via synthetic web search.
  2. Fetch and normalise documents; populate the metadata catalog.
  3. Score source credibility against guidelines; retain high scoring bundles and capture research notes.
  4. Summarise curated sources into planned core updates, storing embeddings.
  5. Persist core updates back into core_layer and log change history entries.
- Gap Fill Flow
  1. Compare coverage goals against existing core entries to detect missing or stale topics.
  2. For each gap, run targeted research (search->fetch->score), persist dynamic updates, and enqueue verification tasks.
  3. Optionally synthesise aggregated dynamic updates from research notes.
- Audit Flow
  1. Classify verification backlog by confidence to drive corrections or removals.
  2. Draft correction summaries for items marked needs_correction and persist them back into the core layer.
  3. Remove entries flagged for deletion across both core and dynamic layers while logging change history.
- Query Flow
  1. Embed core and dynamic knowledge into retrieved chunks for the active question.
  2. Decide whether coverage is sufficient; otherwise trigger rapid research and persist findings as dynamic entries.
  3. Compose a cited answer via the LLM wrapper, log the interaction, and reset the query session.
- Master Flow chains the above stages sequentially so a single run bootstraps research, fills gaps, audits, and answers the outstanding question.

## External Interfaces & Side Effects
- CLI / programmatic API: dynamic_kb.cli.main (and python -m dynamic_kb) accept topic, optional goals, flow selector, and question; they return the shared store dictionary.
- LLM integration: dynamic_kb.utils.call_llm.call_llm conditionally calls OpenAI when POCKETFLOW_USE_LIVE_LLM=1 and OPENAI_API_KEY are set; otherwise it yields deterministic stub strings.
- Deterministic research pipeline: dynamic_kb.utils.research.research_query synthesises search, fetch, and score behaviour without external I/O.
- Persistence and logging: dynamic_kb.utils.persist_entry.persist_entry mutates core_layer or dynamic_layer; dynamic_kb.utils.change_log.log_change appends timestamped change history entries.

## Test Baseline
- Command: python3 -m pytest
- Result: 14 passed, 0 failed (~1.5s locally).
- Coverage focus: deterministic utilities (tests/test_utils.py) and essential flow behaviour (tests/test_flows.py). No regression suite currently exercises audit or gap branches end-to-end.

## Test Baseline Status

**Test Execution Results (79 total):**
- ✅ **62 tests passed** - Core functionality, utilities, and flow orchestration working
- ❌ **17 tests failed** - CLI integration and node error handling issues

**Critical Test Failures:**
1. **CLI Integration Issues (6 failures)**: `create_shared_state` not being called in main function
2. **Node Error Handling (4 failures)**: Search failures, fetch failures, and scoring exceptions not properly handled
3. **Flow Decision Logic (2 failures)**: Gap analysis and coverage decisions returning unexpected actions
4. **Data Flow Integration (5 failures)**: Discovery-to-ingest and ingest-to-credibility pipelines broken

**Impact on Refactoring:**
- Test failures must be resolved before modularization to establish reliable baselines
- CLI integration issues suggest architectural coupling problems
- Node error handling failures indicate resilience gaps that could affect production stability

## Redundancies & Maintainability Findings
1. Dual persistence paths for core entries – SynthesizeCoreNode.post mutates core_layer directly while CorePersistenceNode.post uses persist_entry, leading to duplicated write logic and potential divergence.
2. Overloaded planned_updates container – used for heterogeneous payloads (gap research tasks, core updates, correction plans). Lack of typed wrappers invites shape errors and complicates reasoning.
3. Logging payload drift – change log entries rely on ad-hoc dict structures; nodes manually construct varying schemas which weakens auditability and consistency.
4. Dynamic update pipeline duplication – TargetedResearchNode, DynamicUpdateWriterNode, and QueryResearchNode each persist dynamic entries, queue verification, and record changes with slight variations.
5. Sparse verification coverage in tests – audit flow and gap branches lack explicit integration tests, making behavioural guarantees around FlowAction transitions less robust.
6. Shared helper responsibilities – nodes.shared blends shared-store accessors, queue management, and logging utilities; clearer separation (for example dedicated managers or service objects) would improve cohesion.
7. PocketFlow params merging – Flow.run keeps merged params on nodes without resetting, which could leak state between runs if flows are reused; mitigated today by single-use flows but worth guarding during refactors.

## Candidate Refactor Themes (for Phase 2 design)
- Introduce dedicated service modules (for example knowledge_base.py, verification.py) to encapsulate persist, log, and queue workflows and reduce per-node duplication.
- Replace dictionary juggling in planned_updates with typed dataclasses or lightweight value objects exposed via helper factories.
- Standardise change log entries through helper functions or enums to enforce consistent payloads.
- Expand integration tests to cover gap and audit branches once structural changes stabilise, ensuring zero-regression guarantees during re-architecture.
- Evaluate splitting nodes.shared into read/write accessors versus lifecycle utilities to lower coupling.

This baseline ensures we can trace existing behaviour and provides the foundation for architectural design proposals in Phase 2.
