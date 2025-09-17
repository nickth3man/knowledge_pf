# Design Doc: Dynamic Knowledge Base System

> Please DON''T remove notes for AI

## Requirements

> Notes for AI: Keep it simple and clear.
> If the requirements are abstract, write concrete user stories

- Provide an automated way to bootstrap a dynamic knowledge base for `[USER_TOPIC]` using authoritative, multi-source research with citations and timestamps.
- Maintain layered context separation (Core, Dynamic, Verification, Metadata) so stable facts, new findings, and audit records stay traceable.
- Automate gap analysis, continuous updates, and validation cycles so maintainers can sustain accuracy with minimal manual effort.
- Support user queries with up-to-date answers, retrieving from the knowledge base first and triggering on-demand research when coverage is missing.
- Enforce credibility scoring, change logging, and confidence tracking so compliance teams can trace every fact back to its sources.
- User stories:
  - As a research lead, I want to generate the initial knowledge base for a new topic in under an hour so the team can start from a vetted baseline.
  - As a knowledge steward, I want scheduled gap scans and fact-checks so the system surfaces items that need enrichment or correction.
  - As a reviewer, I want to see every change logged with source credibility and confidence ratings so I can approve updates quickly.
  - As an analyst, I want to ask questions and get cited answers that incorporate the newest information if the base is stale.

## Flow Design

> Notes for AI:
> 1. Consider the design patterns of agent, map-reduce, rag, and workflow. Apply them if they fit.
> 2. Present a concise, high-level description of the workflow.

### Applicable Design Pattern:

1. `Workflow`: orchestrates research, gap filling, validation, and query-answering cycles in a predictable sequence.
2. `RAG`: powers query handling by retrieving embedded context from the core and dynamic layers before composing answers.
3. `Map-Reduce`: used inside synthesis nodes to chunk large source documents, summarize chunks, and merge them into canonical entries.
4. `Agent`: decision nodes (e.g., coverage checks, removal planners) branch based on LLM judgments to trigger follow-up actions.

### Flow high-level Design:

1. **Initial Research Flow**: Discover sources -> evaluate credibility -> synthesize core summaries -> persist core layer entries and metadata.
2. **Gap Fill Flow**: Scan the existing base for missing or stale coverage -> conduct targeted research -> write dynamic updates with citations -> schedule verification.
3. **Audit & Removal Flow**: Periodically validate facts, plan corrections, and flag misinformation -> update records and log changes.
4. **Query Handling Flow**: Retrieve relevant knowledge, decide if additional research is required, optionally fetch fresh data, then answer with citations and log updates.

```mermaid
flowchart TD
    kickoff[Receive Topic] --> discover[Discover & Rank Sources]
    discover --> synthesize[Synthesize Core Knowledge]
    synthesize --> logCore[Persist Core Layer]
    logCore --> gapScan[Scan for Knowledge Gaps]
    gapScan --> targeted[Targeted Gap Research]
    targeted --> deltaWrite[Write Dynamic Updates]
    deltaWrite --> audit[Schedule Audit Cycle]
    audit --> validate[Validate & Fact-Check]
    validate --> rectify[Plan Corrections]
    rectify --> purge[Flag / Remove False Info]
    purge --> auditLog[Log Verification Results]
    auditLog --> query[Handle User Query]
    query --> coverage[Coverage Check]
    coverage -->|complete| respond[Compose Response]
    coverage -->|needs update| quickResearch[Rapid Query Research]
    quickResearch --> updateKB[Add Query Findings]
    updateKB --> respond
    respond --> gapScan
```

## Utility Functions

> Notes for AI:
> 1. Understand the utility function definition thoroughly by reviewing the doc.
> 2. Include only the necessary utility functions, based on nodes in the flow.

1. **call_llm** (`utils/call_llm.py`)
   - *Input*: prompt (str), optional structured schema hints
   - *Output*: model response (str or dict)
   - *Necessity*: Core summarization, gap analysis, validation reasoning, and answer composition across flows.
2. **search_web** (`utils/search_web.py`)
   - *Input*: query (str), filters (dict)
   - *Output*: list of source descriptors `{url, title, snippet, published_at}`
   - *Necessity*: Surface diverse, recent sources for initial research, gap filling, and ad-hoc query investigations.
3. **fetch_source_content** (`utils/fetch_source.py`)
   - *Input*: source descriptor or URL (dict/str)
   - *Output*: normalized document payload `{text, metadata}`
   - *Necessity*: Downloads and cleans source material before summarization or fact-checking.
4. **score_source** (`utils/score_source.py`)
   - *Input*: document metadata and content excerpts (dict)
   - *Output*: credibility score (float) plus rationale
   - *Necessity*: Implements credibility scoring guidelines and filters low-quality sources before they enter the knowledge base.
5. **chunk_and_embed** (`utils/chunk_embed.py`)
   - *Input*: document text (str), metadata (dict)
   - *Output*: list of `{chunk_text, embedding}`
   - *Necessity*: Supports Map-Reduce summarization and RAG retrieval over core and dynamic layers.
6. **persist_entry** (`utils/persist_entry.py`)
   - *Input*: entry payload `{layer, topic_path, content, citations, confidence}`
   - *Output*: boolean success or stored identifier
   - *Necessity*: Writes updates into the shared store or backing database while enforcing schema.
7. **log_change** (`utils/change_log.py`)
   - *Input*: change record `{timestamp, actor, action, references}`
   - *Output*: None (side-effect: append to change history store)
   - *Necessity*: Maintains audit trail for verification, removal, and query-driven updates.

## Node Design

### Shared Store

> Notes for AI: Try to minimize data redundancy

```python
shared = {
    "topic": "",
    "research_guidelines": {
        "coverage_goals": [],
        "credibility_threshold": 0.0,
        "update_interval_days": 0
    },
    "core_layer": {
        "entries": {},            # topic_path -> {summary, citations, last_reviewed, confidence}
        "embeddings_index": {}    # topic_path -> embedding vectors
    },
    "dynamic_layer": [],          # list of delta entries with metadata and expiry cues
    "verification_layer": {
        "open_items": [],         # pending validations or corrections
        "fact_check_log": []      # chronological records of checks
    },
    "metadata_layer": {
        "sources_catalog": {},    # source_id -> {url, score, retrieved_at}
        "change_history": []      # ordered change log for audits
    },
    "cycle_state": {
        "candidate_sources": [],
        "vetted_sources": [],
        "research_notes": [],
        "planned_updates": []
    },
    "query_session": {
        "question": "",
        "retrieved_chunks": [],
        "coverage_decision": "",
        "answer": ""
    }
}
```

### Node Steps

> Notes for AI: Carefully decide whether to use Batch/Async Node/Flow.

1. **DiscoverSourcesNode**
   - *Purpose*: Generate and rank candidate sources for `[USER_TOPIC]`.
   - *Type*: BatchNode
   - *prep*: Read `topic` and coverage goals, emit diversified search intents.
   - *exec*: Call `search_web` per intent, collect top results with metadata.
   - *post*: Merge unique candidates into `cycle_state["candidate_sources"]`, route `"default"`.

2. **SourceIngestNode**
   - *Purpose*: Fetch and normalize documents for shortlisted sources.
   - *Type*: BatchNode
   - *prep*: Iterate through `candidate_sources`.
   - *exec*: Use `fetch_source_content` to retrieve text and metadata.
   - *post*: Store successful payloads in `cycle_state["vetted_sources"]`, enrich `metadata_layer["sources_catalog"]`, return `"default"`.

3. **SourceCredibilityNode**
   - *Purpose*: Score source reliability and filter out low-confidence material.
   - *Type*: BatchNode
   - *prep*: Yield each entry in `vetted_sources`.
   - *exec*: Run `score_source`, retain score and rationale.
   - *post*: Keep sources meeting `credibility_threshold`, annotate catalog, update `cycle_state["research_notes"]`, transition `"default"`.

4. **CoreSynthesisNode**
   - *Purpose*: Summarize authoritative insights into core entries.
   - *Type*: Regular Node
   - *prep*: Gather curated sources and existing core entries for context.
   - *exec*: Perform Map-Reduce summarization via `call_llm` and `chunk_and_embed`.
   - *post*: Update `core_layer["entries"]` and `embeddings_index`, append change record via `log_change`, return `"default"`.

5. **CorePersistenceNode**
   - *Purpose*: Persist new or revised core entries to durable storage.
   - *Type*: Regular Node
   - *prep*: Read pending core updates from `cycle_state["planned_updates"]`.
   - *exec*: Call `persist_entry` for each update.
   - *post*: Clear applied updates, stamp `last_reviewed`, push audit entry, return `"default"`.

6. **GapAnalysisNode**
   - *Purpose*: Identify coverage gaps or stale facts.
   - *Type*: Regular Node
   - *prep*: Inspect `core_layer` summaries, dynamic deltas, and verification log.
   - *exec*: Use `call_llm` to compare against coverage goals and note missing subtopics or outdated timestamps.
   - *post*: Record findings in `cycle_state["planned_updates"]`, emit `"needs_research"` if gaps exist else `"up_to_date"`.

7. **TargetedResearchNode**
   - *Purpose*: Fill known gaps with new sources.
   - *Type*: BatchNode
   - *prep*: If previous node returned `"needs_research"`, iterate over gap descriptors.
   - *exec*: Use `search_web` and `fetch_source_content` scoped to the gap; score via `score_source`.
   - *post*: Write new deltas into `dynamic_layer`, enqueue verification tasks, log change, return `"default"`.

8. **DynamicUpdateWriterNode**
   - *Purpose*: Synthesize and merge short-term updates.
   - *Type*: Regular Node
   - *prep*: Collect fresh research notes and impacted core entries.
   - *exec*: Summarize findings with `call_llm`, attach citations, confidence, and recommended expiry.
   - *post*: Append to `dynamic_layer`, schedule follow-up validation in `verification_layer["open_items"]`, log change, return `"default"`.

9. **ValidationScanNode**
   - *Purpose*: Periodically trigger fact-check cycles.
   - *Type*: BatchNode
   - *prep*: Enumerate items in `verification_layer["open_items"]` or entries older than SLA.
   - *exec*: For each item, run `call_llm` with verification prompt and, if needed, `search_web` for current data.
   - *post*: Record verification outcomes, branch `"needs_correction"` when discrepancies detected else `"clean"`.

10. **CorrectionPlannerNode**
    - *Purpose*: Draft corrections for outdated or incorrect facts.
    - *Type*: Regular Node
    - *prep*: Consume items flagged `"needs_correction"`.
    - *exec*: Assemble corrected statements with citations via `call_llm`.
    - *post*: Update relevant core/dynamic entries through `persist_entry`, push log via `log_change`, return `"default"`.

11. **FalseInfoRemovalNode**
    - *Purpose*: Archive or retract debunked content.
    - *Type*: Regular Node
    - *prep*: Identify entries tagged for removal by validation or reviewers.
    - *exec*: Move offending content to a removal archive, annotate rationale and sources.
    - *post*: Update `metadata_layer["change_history"]` and `verification_layer["fact_check_log"]`, return `"default"`.

12. **QueryRetrievalNode**
    - *Purpose*: Gather context for a user question.
    - *Type*: Regular Node
    - *prep*: Read `query_session["question"]`, retrieve embedded chunks via `chunk_and_embed` index.
    - *exec*: Rank relevant passages, assemble context bundle.
    - *post*: Store in `query_session["retrieved_chunks"]`, transition `"default"`.

13. **CoverageDecisionNode**
    - *Purpose*: Decide if existing knowledge satisfies the query.
    - *Type*: Regular Node
    - *prep*: Use retrieved chunks and dynamic updates.
    - *exec*: Ask `call_llm` to judge coverage and detect freshness gaps.
    - *post*: Write decision to `query_session["coverage_decision"]`, return `"complete"` or `"needs_research"`.

14. **QueryResearchNode**
    - *Purpose*: Run rapid research when coverage is insufficient.
    - *Type*: Regular Node
    - *prep*: Triggered only on `"needs_research"`, read question and known gaps.
    - *exec*: Execute `search_web`, `fetch_source_content`, and `score_source` for the query context.
    - *post*: Add interim update to `dynamic_layer` (flagged for verification) and extend retrieved chunks, return `"default"`.

15. **ResponseComposerNode**
    - *Purpose*: Draft cited answer for the user.
    - *Type*: Regular Node
    - *prep*: Combine retrieved chunks, dynamic additions, and metadata.
    - *exec*: Call `call_llm` with structured prompt to produce answer plus citation markers.
    - *post*: Save response in `query_session["answer"]`, call `log_change` if new knowledge added, return `"default"`.

16. **AnswerLoggerNode**
    - *Purpose*: Persist query interaction outcomes.
    - *Type*: Regular Node
    - *prep*: Gather `query_session` details and any updates written during the interaction.
    - *exec*: Use `persist_entry` or analytics sink to store Q/A pair, note whether base was updated.
    - *post*: Reset transient query state while keeping change history entry, return `"default"`.

## Refactor Strategy (Maintainability)

> Notes for AI: Execute refinements incrementally; each commit should keep the existing behavioural contracts intact.

- **Shared accessors**: extend `nodes/shared.py` with helpers for query sessions, cycle queues, and shared store mutations so individual nodes stop reimplementing `setdefault` logic.
- **Constant hygiene**: replace ad-hoc string literals (`"core"`, `"dynamic"`, interim statuses) with values from `constants` or local enums to prevent drift during future edits.
- **Persistence pipeline**: route all write paths (synthesis, dynamic updates, verification queues) through thin helpers atop `utils.persist_entry` to avoid duplicating schema knowledge.
- **Verification clarity**: formalise audit statuses and removal queue handling to make branching semantics self-documenting and easier to extend.
- **Regression confidence**: expand unit tests to cover the new helper functions while keeping existing flow tests untouched, ensuring parity before and after each refactor step.
