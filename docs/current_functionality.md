# Current Functionality Documentation

## System Overview

The Dynamic Knowledge Base (DKB) is a PocketFlow-based system that automates research, knowledge synthesis, and query answering for any given topic. It maintains a layered knowledge base with credibility scoring, change tracking, and automated gap analysis.

## Core Features

### 1. Research & Discovery
- **Source Discovery**: Searches web for topic-relevant sources using diversified search intents
- **Source Ingestion**: Fetches and normalizes content from discovered sources
- **Credibility Scoring**: Evaluates source reliability based on recency, length, and content quality
- **Content Filtering**: Retains only sources meeting credibility thresholds

### 2. Knowledge Synthesis
- **Core Entry Creation**: Summarizes vetted sources into canonical knowledge entries
- **Embedding Generation**: Creates vector embeddings for semantic search capabilities
- **Citation Tracking**: Maintains source references for all synthesized content
- **Confidence Scoring**: Tracks confidence levels for each knowledge entry

### 3. Gap Analysis & Updates
- **Gap Detection**: Identifies missing or stale knowledge areas
- **Targeted Research**: Conducts focused research to fill identified gaps
- **Dynamic Updates**: Adds incremental knowledge updates with expiry dates
- **Verification Scheduling**: Queues updates for periodic validation

### 4. Audit & Validation
- **Fact Checking**: Periodically validates existing knowledge against current sources
- **Correction Planning**: Identifies and plans corrections for outdated information
- **Content Removal**: Flags and removes debunked or low-confidence content
- **Audit Logging**: Maintains comprehensive change history

### 5. Query Handling
- **Semantic Retrieval**: Finds relevant knowledge using embedding similarity
- **Coverage Assessment**: Determines if existing knowledge sufficiently answers queries
- **On-Demand Research**: Triggers additional research when coverage is insufficient
- **Cited Answers**: Provides answers with source citations and confidence scores

## Architecture Components

### Data Layers
1. **Core Layer**: Stable, canonical knowledge entries with embeddings
2. **Dynamic Layer**: Recent updates and additions with expiry dates
3. **Verification Layer**: Audit queue and fact-check history
4. **Metadata Layer**: Source catalog and change history
5. **Cycle State**: Temporary state for research cycles
6. **Query Session**: Context for user question handling

### Node Types
- **Batch Nodes**: Handle multiple items (discovery, ingestion, credibility scoring)
- **Regular Nodes**: Single-operation processing (synthesis, persistence, queries)
- **Flow Orchestration**: Coordinates node execution with conditional branching

### Utility Functions
- `call_llm`: LLM interaction with fallback support
- `search_web`: Web search with result filtering
- `fetch_source_content`: Source content retrieval and normalization
- `score_source`: Credibility evaluation
- `chunk_and_embed`: Text chunking and embedding generation
- `persist_entry`: Knowledge base persistence
- `log_change`: Audit trail maintenance

## CLI Interface

### Command Structure
```bash
python -m src.dynamic_kb [TOPIC] [OPTIONS]
```

### Available Flows
- `master`: Complete research → gap analysis → audit → query cycle
- `initial`: Discovery → ingestion → credibility → synthesis → persistence
- `gap`: Gap analysis → targeted research → dynamic updates
- `audit`: Validation → correction planning → content removal
- `query`: Retrieval → coverage check → optional research → answer

### Options
- `--goal`: Coverage goals (can be repeated)
- `--flow`: Flow selection (default: master)
- `--question`: Query for question-answering flows
- `--help`: Display help information

## Current Test Coverage

### Unit Tests (`tests/test_utils.py`)
- LLM fallback behavior
- Search and fetch pipeline
- Source scoring validation
- Chunking and embedding
- Persistence operations
- Change logging
- Query session management
- Research query pipeline
- Time utilities

### Integration Tests (`tests/test_flows.py`)
- Initial research flow bootstrap
- Query flow answer logging

### CLI Tests (`tests/test_cli_behavior.py`)
- Help output consistency
- Flow execution without errors
- Error handling for invalid flows
- Topic requirement validation
- Multiple goals handling

## Dependencies

### Core Dependencies
- `pocketflow`: Flow orchestration framework
- `python`: ^3.8 (inferred from imports)

### Optional Dependencies
- `openai`: Live LLM integration (when `OPENAI_API_KEY` set)
- External services for web search and content fetching

## Configuration

### Environment Variables
- `OPENAI_API_KEY`: Enables live LLM calls
- `POCKETFLOW_USE_LIVE_LLM`: Must be "1" to use live LLM
- `OPENAI_MODEL`: Model selection (default: gpt-4o)

### Default Parameters
- Credibility threshold: 0.4
- Update interval: 14 days
- Search result limit: 3 per intent

## Data Flow Patterns

### Initial Research Flow
1. Topic + goals → diversified search intents
2. Search intents → candidate sources
3. Candidate sources → vetted documents
4. Documents → credibility scores
5. High-score documents → core entries
6. Core entries → persistence with embeddings

### Query Flow
1. Question → semantic retrieval
2. Retrieved chunks → coverage assessment
3. Coverage decision → optional research
4. Enhanced context → answer generation
5. Answer + citations → response

### Maintenance Flows
- Gap analysis → targeted updates
- Validation scans → correction planning
- Audit cycles → content removal

## Error Handling & Resilience

### Node-Level Resilience
- LLM call retries with configurable limits
- Fallback responses for API failures
- Source fetch error tolerance
- Embedding generation fallbacks

### Flow-Level Resilience
- Graceful degradation when components fail
- Partial result handling
- State preservation across failures
- Change logging for debugging

## Extensibility Points

### Adding New Flows
- Create flow factory in `flows/factories.py`
- Register in `FLOW_MAP` in `cli.py`

### Adding New Nodes
- Implement node class in appropriate module
- Add to `__init__.py` exports
- Update flow factories

### Adding New Utilities
- Create utility module in `utils/`
- Add tests in `tests/test_utils.py`
- Document in design.md

## Known Limitations

1. **Live Dependencies**: Requires internet for web search and content fetching
2. **API Costs**: Live LLM usage incurs costs (fallback mode available)
3. **Memory Usage**: Large knowledge bases may require persistence layer
4. **Rate Limits**: External APIs may have rate limiting constraints
5. **Content Freshness**: No automatic content refresh mechanism
6. **Multi-language**: Currently optimized for English content
