# System Overview: Dynamic Knowledge Base

## Current Capabilities
- Bootstraps a deterministic multi-layer knowledge base for any requested topic, including coverage goals and verification queues.
- Orchestrates staged research, gap filling, auditing, and query answering through dedicated PocketFlow flows.
- Logs every state transition and content mutation through the change log for downstream auditing.
- Supports on-demand user questions with coverage checks, optional rapid research, and answer logging.

## Runtime Behaviour
- Builds a multi-layer shared store (`core_layer`, `dynamic_layer`, `verification_layer`, `metadata_layer`, `cycle_state`, `query_session`) via `shared_state.create_shared_state`.
- Executes PocketFlow flows made of synchronous and batch nodes; transitions are controlled entirely by action strings.
- All LLM interactions funnel through `utils.call_llm`, which uses deterministic fallbacks unless live credentials are enabled.
- External data is mocked deterministically (`utils.search_web`, `utils.fetch_source`) so tests run without network access.

## Data Contracts & Invariants
- **Shared store skeleton** – matches `docs/design.md` exactly; every node reads/writes through helper accessors in `nodes.shared` to avoid ad-hoc keys (see type contracts in `domain.py`).
- **Core layer** – dictionaries keyed by `topic_path`; each entry contains `summary`, `citations`, `last_reviewed`, and `confidence`.
- **Dynamic layer** – list of transient updates; each record keeps `topic_path`, `content`, `citations`, `confidence`, and optional `expiry`.
- **Verification layer** – `open_items` stores dictionaries with `topic_path`, `identifier`, `reason`, and `confidence`. `fact_check_log` is append-only.
- **Metadata layer** – `sources_catalog` indexes descriptors by URL; `change_history` is append-only, chronological, and timestamped via `utils.time.utc_now`.
- **Cycle state** – ephemeral workspace keyed with `candidate_sources`, `vetted_sources`, `research_notes`, `planned_updates`, and `removal_queue`.
- **Query session** – temp storage with `question`, `retrieved_chunks`, `coverage_decision`, and `answer`; reset after `AnswerLoggerNode.post`.

## Flow Lifecycle Summary
1. **Initial Research** – discover → ingest → credibility → synthesize → persist.
2. **Gap Fill** – gap analysis dispatches either directly to dynamic writer or through targeted research which feeds verification.
3. **Audit** – validation classifies verification backlog, plans corrections, and removes debunked content.
4. **Query Handling** – retrieve context, decide coverage, optionally research, compose a response, and log/clear the session.
5. **Master Flow** – linearises the four stages so a single run produces a complete cycle for a new topic.

Each stage relies on deterministic helpers (search, fetch, score, chunk, persist) so replaying flows yields stable results suitable for regression testing.

## Flow Actions & Branch Semantics
- `default` – linear progression when no branching is required (most nodes fall through on this path).
- `needs_research` – emitted by `GapAnalysisNode` and `CoverageDecisionNode` to trigger targeted or rapid follow-up research.
- `up_to_date` – signals that no gap work is required for the current cycle, allowing the flow to proceed directly to synthesis or response.
- `needs_correction` – raised by `ValidationScanNode` when verification reveals issues that must be addressed before removal or completion.
- `clean` – indicates successful validation; downstream nodes simply tidy state (e.g., clear removal queues) and continue.

The implementation now centralises these values in `constants.FlowAction`; nodes import the enum to avoid typos while keeping transition wiring unchanged.

## Flow Composition
| Flow factory | Entry node | Purpose |
| --- | --- | --- |
| `create_initial_research_flow` | `DiscoverSourcesNode` | Gather synthetic sources, score credibility, synthesize core entries, and persist them. |
| `create_gap_fill_flow` | `GapAnalysisNode` | Detect missing or stale coverage, run targeted research, and log dynamic updates. |
| `create_audit_flow` | `ValidationScanNode` | Review outstanding verification items, plan corrections, and remove debunked content. |
| `create_query_handling_flow` | `QueryRetrievalNode` | Retrieve knowledge for a question, decide coverage, optionally research, compose the answer, and log the interaction. |
| `create_master_flow` | `DiscoverSourcesNode` | Chain the initial research, gap fill, audit, and query flows sequentially. |

## Node Responsibilities
- **DiscoverSourcesNode** (Batch): Build intent queries from topic + goals, fetch deterministic search descriptors, deduplicate URLs, and record change logs.
- **SourceIngestNode** (Batch): Fetch normalized documents for candidate sources, update the metadata catalog, and stage vetted bundles.
- **SourceCredibilityNode** (Batch): Score vetted bundles, retain those meeting guideline thresholds, and refresh the catalog/notes.
- **SynthesizeCoreNode**: Chunk curated documents, summarize via `call_llm`, calculate average embeddings, and stage core updates.
- **CorePersistenceNode**: Persist staged core updates into the shared store via `persist_entry` and clear consumed plans.
- **GapAnalysisNode**: Compare coverage goals to core entries, label missing/stale topics, and plan research tasks.
- **TargetedResearchNode** (Batch): Execute focused search/fetch cycles for planned gaps, persist dynamic updates, and queue verification.
- **DynamicUpdateWriterNode**: Merge research notes into a single dynamic entry, persist it, and flag verification follow-ups.
- **ValidationScanNode** (Batch): Classify verification items by confidence, queue corrections/removals, and log fact-check outcomes.
- **CorrectionPlannerNode**: Draft corrected statements via `call_llm`, persist them, and reset planned updates.
- **FalseInfoRemovalNode**: Remove entries flagged for deletion from both core and dynamic layers and log the change.
- **QueryRetrievalNode**: Build embeddings for core/dynamic content, assemble retrieved chunks, and store them in the query session.
- **CoverageDecisionNode**: Decide whether existing context answers the question; writes the decision for downstream branching.
- **QueryResearchNode**: Run rapid research when coverage is lacking, persist a dynamic update, and append to retrieved chunks/verification.
- **ResponseComposerNode**: Compose an answer with citations using `call_llm` and store it in the query session.
- **AnswerLoggerNode**: Log the answered question and reset transient query state.

## Utility Contracts
| Utility | Input | Output | Notes |
| --- | --- | --- | --- |
| `call_llm` | prompt (str), optional schema dict | response str (or stub) | Uses OpenAI chat when enabled; otherwise deterministic mock. |
| `search_web` | query str, optional filters | list of result dicts | Generates synthetic search results with timestamps. |
| `fetch_source_content` | descriptor dict or URL | `{text, metadata}` dict | Constructs synthetic document text using keywords. |
| `score_source` | document dict | `{score, rationale}` | Combines text length, recency, and URL pattern heuristics. |
| `chunk_and_embed` | text str, metadata dict, chunk size | list of chunk dicts | Deterministic SHA1 hash embedding of size 3 per chunk. |
| `persist_entry` | shared store, entry payload | identifier str | Validates layer, writes to core/dynamic layer, and returns `layer:topic_path`. |
| `log_change` | shared store, change dict | None | Appends timestamped change record under `metadata_layer`. |

## Testing
- `tests/test_utils.py` validates deterministic utilities (LLM fallback, search/fetch pipeline, scoring, chunking, persistence, change logging).
- `tests/test_flows.py` executes representative flow paths to confirm core entries are created and query logging occurs.
- Tests are deterministic: they depend only on in-repo utilities; no network or live API keys needed.

## Entry Point
- `main.main(topic, coverage_goals, flow_name, question)` constructs the shared state, seeds optional question, runs the specified flow factory, and returns the shared store.
- CLI wrapper in `main.__main__` provides argument parsing for manual runs.

## Maintainability Opportunities
- **Test harness resilience** – ensure both `pytest` and `python3 -m pytest` pay heed to the project root so collection never fails on fresh environments.
- **Shared data typing** – replace raw dictionaries with typed helpers or dataclasses for `SourceDescriptor`, `SourceBundle`, `VerificationItem`, and planned updates.
- **Research orchestration** – house the search→fetch→score pipeline in a single utility so nodes simply request intent execution.
- **Change logging helpers** – introduce thin wrappers that normalise log payloads and reduce per-node boilerplate.
- **Verification updates** – unify queueing/removal of verification items to keep behaviour consistent across dynamic updates and audits.
- **Flow construction** – centralise stage assembly helpers (builder functions already exist) and add module-level docstrings describing transitions for quick onboarding.
