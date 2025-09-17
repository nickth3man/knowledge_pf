# Current Functionality Overview

This document captures the observable behaviour of the Dynamic Knowledge Base as of the latest refactor pass. It is derived from the source implementation under `src/dynamic_kb` and the automated checks in `tests/`.

## End-to-End Capabilities
- Bootstraps a multi-layer knowledge base for any topic supplied to `dynamic_kb.cli.main` or the `python -m dynamic_kb` entrypoint.
- Executes four lifecycle flows (initial research, gap fill, audit, query handling) using PocketFlow nodes wired in `dynamic_kb.flows.factories`.
- Maintains a shared store whose structure matches `docs/design.md`, ensuring deterministic test runs and repeatable behaviour without external services.
- Handles user questions through retrieval augmented generation (RAG) with optional rapid research when existing coverage is insufficient.
- Records every material change via `utils.change_log.log_change`, enabling downstream auditing.

## Flow Behaviour Contracts
| Flow factory | Expected outcome | Key actions |
| --- | --- | --- |
| `create_initial_research_flow` | Populates `core_layer.entries` and `core_layer.embeddings_index` with synthesized summaries for the topic. | `DiscoverSourcesNode` -> `SourceIngestNode` -> `SourceCredibilityNode` -> `SynthesizeCoreNode` -> `CorePersistenceNode` |
| `create_gap_fill_flow` | Adds dynamic updates when gaps exist and enqueues verification items. | `GapAnalysisNode` (`needs_research` branch) -> `TargetedResearchNode` -> `DynamicUpdateWriterNode` |
| `create_audit_flow` | Processes verification backlog, applies corrections, and removes discredited topics. | `ValidationScanNode` (`needs_correction` branch) -> `CorrectionPlannerNode` -> `FalseInfoRemovalNode` |
| `create_query_handling_flow` | Logs an answer for the current question and resets the query session. | `QueryRetrievalNode` -> `CoverageDecisionNode` (optionally via `QueryResearchNode`) -> `ResponseComposerNode` -> `AnswerLoggerNode` |
| `create_master_flow` | Runs the previous three stages sequentially before handling the active query. | Initial -> Gap -> Audit -> Query stages |

## Shared Store Expectations
- Top-level keys follow `dynamic_kb.constants.SharedKey`; helper accessors in `dynamic_kb.nodes.shared` are the only supported mutation path.
- `core_layer.entries` keeps canonical summaries with citations, confidence, and timestamps; embeddings live under `core_layer.embeddings_index`.
- `dynamic_layer` stores transient updates with citations and confidence scores; a change log entry accompanies every insertion.
- `verification_layer` maintains an `open_items` queue and an append-only `fact_check_log`.
- `cycle_state` collects transient research artefacts (`candidate_sources`, `vetted_sources`, `research_notes`, `planned_updates`, `removal_queue`).
- `query_session` holds the active question lifecycle (`question`, `retrieved_chunks`, `coverage_decision`, `answer`).

## Utility Contracts
- `utils.call_llm.call_llm` delegates to OpenAI when `POCKETFLOW_USE_LIVE_LLM=1` and `OPENAI_API_KEY` are set; otherwise returns deterministic mock strings.
- `utils.research.research_query` performs the full search -> fetch -> score pipeline, used by targeted and rapid research nodes.
- `utils.persist_entry.persist_entry` writes to the core or dynamic layer, returning `<layer>:<topic_path>` identifiers; higher-level nodes rely on this format when queueing verification.
- `utils.chunk_embed.chunk_and_embed` produces deterministic 3-dimension embeddings for stable retrieval tests.

## Verification via Automated Tests
| Test | Behaviour verified |
| --- | --- |
| `tests/test_utils.py::UtilityTests.test_call_llm_fallback_contains_prompt` | Mock LLM responses echo prompt content when live calls are disabled. |
| `tests/test_utils.py::UtilityTests.test_search_and_fetch_pipeline` | Synthetic search + fetch pipeline yields text and metadata. |
| `tests/test_utils.py::UtilityTests.test_score_source_range` | Credibility scores remain within [0, 1] and describe the heuristic. |
| `tests/test_utils.py::UtilityTests.test_chunk_and_embed_dimensions` | Embeddings have deterministic length and shape. |
| `tests/test_utils.py::UtilityTests.test_persist_entry_core_and_dynamic` | Core and dynamic persistence both succeed and update the shared store. |
| `tests/test_utils.py::UtilityTests.test_log_change_appends_history` | Change history grows monotonically. |
| `tests/test_utils.py::UtilityTests.test_queue_verification_helper` | Verification queue helper appends consistent records. |
| `tests/test_utils.py::UtilityTests.test_research_query_pipeline` | End-to-end research pipeline returns enriched results with metadata. |
| `tests/test_utils.py::UtilityTests.test_utc_now_format` | Timestamp helper formats UTC strings with trailing `Z`. |
| `tests/test_flows.py::FlowIntegrationTests.test_initial_flow_bootstraps_core_entries` | Initial flow populates the core layer. |
| `tests/test_flows.py::FlowIntegrationTests.test_query_flow_logs_answer` | Query flow logs answers and records change history. |

## Manual Run Expectations
- CLI usage: `python -m dynamic_kb "Renewable energy" --goal "overview" --flow master --question "What is renewable energy?"`
- After a run, expect populated `core_layer.entries`, optional dynamic updates, and a reset query session with the `answer` stored in change history via `answer_logged` records.
