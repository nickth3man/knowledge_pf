# Modular Architecture Design

## Overview

The Dynamic Knowledge Base will be refactored into a clean, modular architecture with clear separation of concerns, well-defined interfaces, and minimal coupling between modules. Each module will have a single responsibility and expose a clear API contract.

## Module Structure

### 1. Core Domain (`src/dynamic_kb/domain/`)
**Responsibility**: Define data models, types, and core business entities

**Components**:
- `models.py`: Core data structures (SharedState, Entry, Source, etc.)
- `types.py`: Type definitions and protocols
- `constants.py`: Domain constants and enums
- `exceptions.py`: Domain-specific exceptions

**Dependencies**: None (pure domain logic)

**Interface**:
```python
from dynamic_kb.domain import (
    SharedState, EntryPayload, SourceDescriptor,
    KnowledgeLayer, FlowAction, VerificationStatus
)
```

### 2. Infrastructure Layer (`src/dynamic_kb/infrastructure/`)
**Responsibility**: Handle external service integrations and I/O operations

**Components**:
- `llm/` - LLM service abstractions
  - `client.py`: LLM client interface
  - `openai_provider.py`: OpenAI implementation
  - `fallback_provider.py`: Deterministic fallback
- `search/` - Search service abstractions
  - `client.py`: Search client interface
  - `web_search_provider.py`: Web search implementation
- `storage/` - Persistence abstractions
  - `client.py`: Storage client interface
  - `in_memory_provider.py`: In-memory implementation
- `content/` - Content fetching abstractions
  - `client.py`: Content client interface
  - `web_fetcher.py`: Web content fetching

**Dependencies**: Only external libraries (openai, requests, etc.)

**Interface**:
```python
from dynamic_kb.infrastructure import (
    LLMClient, SearchClient, StorageClient, ContentClient
)
```

### 3. Research Engine (`src/dynamic_kb/research/`)
**Responsibility**: Source discovery, content ingestion, and credibility assessment

**Components**:
- `discovery/` - Source discovery logic
  - `service.py`: Discovery orchestration
  - `strategies.py`: Search intent generation
- `ingestion/` - Content ingestion logic
  - `service.py`: Ingestion orchestration
  - `normalizer.py`: Content normalization
- `credibility/` - Credibility assessment
  - `service.py`: Credibility orchestration
  - `scorer.py`: Scoring algorithms

**Dependencies**: Infrastructure layer, Core domain

**Interface**:
```python
from dynamic_kb.research import (
    DiscoveryService, IngestionService, CredibilityService
)
```

### 4. Knowledge Synthesis (`src/dynamic_kb/synthesis/`)
**Responsibility**: Content processing, summarization, and knowledge extraction

**Components**:
- `processing/` - Text processing utilities
  - `chunker.py`: Text chunking
  - `embedder.py`: Embedding generation
- `summarization/` - Content summarization
  - `service.py`: Summarization orchestration
  - `strategies.py`: Different summarization approaches
- `indexing/` - Knowledge indexing
  - `service.py`: Index management
  - `vector_store.py`: Vector storage operations

**Dependencies**: Infrastructure layer, Core domain

**Interface**:
```python
from dynamic_kb.synthesis import (
    ProcessingService, SummarizationService, IndexingService
)
```

### 5. Query Processing (`src/dynamic_kb/query/`)
**Responsibility**: Query understanding, retrieval, and answer generation

**Components**:
- `retrieval/` - Knowledge retrieval
  - `service.py`: Retrieval orchestration
  - `ranking.py`: Result ranking algorithms
- `assessment/` - Coverage assessment
  - `service.py`: Coverage evaluation
  - `strategies.py`: Assessment approaches
- `generation/` - Answer generation
  - `service.py`: Answer orchestration
  - `formatter.py`: Response formatting

**Dependencies**: Infrastructure layer, Synthesis layer, Core domain

**Interface**:
```python
from dynamic_kb.query import (
    RetrievalService, AssessmentService, GenerationService
)
```

### 6. Audit & Validation (`src/dynamic_kb/audit/`)
**Responsibility**: Content validation, fact-checking, and quality assurance

**Components**:
- `validation/` - Content validation
  - `service.py`: Validation orchestration
  - `checkers.py`: Validation algorithms
- `correction/` - Correction planning
  - `service.py`: Correction orchestration
  - `planner.py`: Correction strategies
- `removal/` - Content removal
  - `service.py`: Removal orchestration
  - `archiver.py`: Content archiving

**Dependencies**: Infrastructure layer, Core domain

**Interface**:
```python
from dynamic_kb.audit import (
    ValidationService, CorrectionService, RemovalService
)
```

### 7. Flow Orchestration (`src/dynamic_kb/flows/`)
**Responsibility**: Workflow coordination and business process orchestration

**Components**:
- `nodes/` - Individual workflow nodes
  - `research_nodes.py`: Research-related nodes
  - `synthesis_nodes.py`: Synthesis-related nodes
  - `query_nodes.py`: Query-related nodes
  - `audit_nodes.py`: Audit-related nodes
- `orchestrators/` - Flow orchestration
  - `master_orchestrator.py`: Main flow coordinator
  - `research_orchestrator.py`: Research flow
  - `query_orchestrator.py`: Query flow
- `builders/` - Flow construction
  - `flow_builder.py`: Flow construction utilities
  - `node_factory.py`: Node factory

**Dependencies**: All service layers, Core domain

**Interface**:
```python
from dynamic_kb.flows import (
    create_master_flow, create_research_flow,
    create_query_flow, create_audit_flow
)
```

### 8. CLI Interface (`src/dynamic_kb/cli/`)
**Responsibility**: Command-line interface and user interaction

**Components**:
- `commands/` - CLI commands
  - `research_command.py`: Research command
  - `query_command.py`: Query command
  - `audit_command.py`: Audit command
- `parsers/` - Argument parsing
  - `argument_parser.py`: CLI argument parsing
- `formatters/` - Output formatting
  - `output_formatter.py`: Result formatting
- `main.py`: CLI entry point

**Dependencies**: Flow orchestration, Core domain

**Interface**:
```python
from dynamic_kb.cli import main
```

## Module Interaction Diagram

```
┌─────────────────┐    ┌──────────────────┐
│   CLI Layer     │────│ Flow Orchestration│
└─────────────────┘    └──────────────────┘
                              │
                    ┌─────────┼─────────┐
                    │         │         │
            ┌───────▼───┐ ┌───▼───┐ ┌───▼────┐
            │ Research  │ │Synthesis│ │ Query  │
            │  Engine   │ │ Service │ │Processing│
            └───────────┘ └────────┘ └────────┘
                    │         │         │
            ┌───────▼─────────▼─────────▼────┐
            │        Infrastructure Layer     │
            │   (LLM, Search, Storage, etc.) │
            └─────────────────────────────────┘
                              │
                    ┌─────────┴─────────┐
                    │   Core Domain     │
                    │  (Models, Types)  │
                    └───────────────────┘
```

## Interface Contracts

### Service Interfaces
Each service module defines clear interfaces:

```python
class ServiceInterface(Protocol):
    """Base protocol for all services."""

    def process(self, request: RequestType) -> ResponseType:
        """Process a request and return response."""
        ...

    def validate(self, data: Any) -> bool:
        """Validate input data."""
        ...
```

### Data Contracts
All inter-module communication uses well-defined data contracts:

```python
@dataclass(frozen=True)
class ResearchRequest:
    """Request for research operations."""
    topic: str
    goals: List[str]
    filters: Dict[str, Any]

@dataclass(frozen=True)
class ResearchResponse:
    """Response from research operations."""
    sources: List[SourceDescriptor]
    metadata: Dict[str, Any]
```

## Dependency Injection

Services use dependency injection for testability:

```python
@dataclass
class ServiceDependencies:
    """Dependencies for service initialization."""
    llm_client: LLMClient
    search_client: SearchClient
    storage_client: StorageClient
    config: ServiceConfig

class ResearchService:
    def __init__(self, deps: ServiceDependencies):
        self.llm = deps.llm_client
        self.search = deps.search_client
        # ...
```

## Configuration Management

Centralized configuration with environment-specific overrides:

```python
class Config:
    """Application configuration."""
    llm_provider: str = "openai"
    search_provider: str = "web"
    credibility_threshold: float = 0.4

    @classmethod
    def from_env(cls) -> 'Config':
        """Create config from environment variables."""
        return cls(
            llm_provider=os.getenv("DKB_LLM_PROVIDER", "openai"),
            # ...
        )
```

## Error Handling Strategy

Layered error handling with service-specific exceptions:

```python
class ServiceError(Exception):
    """Base service error."""
    pass

class ResearchError(ServiceError):
    """Research-specific errors."""
    pass

class InfrastructureError(ServiceError):
    """Infrastructure-specific errors."""
    pass
```

## Testing Strategy

### Unit Testing
- Each module has isolated unit tests
- Mock external dependencies
- Test service interfaces

### Integration Testing
- Test inter-module interactions
- Use test-specific implementations
- Validate data contracts

### End-to-End Testing
- Full workflow testing
- CLI interface testing
- Performance and reliability testing

## Migration Strategy

### Phase 1: Infrastructure Setup
1. Create module directory structure
2. Define interfaces and contracts
3. Implement infrastructure abstractions

### Phase 2: Core Domain Migration
1. Move domain models to domain module
2. Update imports across codebase
3. Create compatibility layer

### Phase 3: Service Extraction
1. Extract research services
2. Extract synthesis services
3. Extract query services
4. Extract audit services

### Phase 4: Flow Refactoring
1. Update nodes to use service interfaces
2. Refactor flow orchestration
3. Update CLI integration

### Phase 5: Cleanup
1. Remove compatibility layers
2. Update documentation
3. Final testing and validation

## Benefits

1. **Maintainability**: Clear module boundaries and responsibilities
2. **Testability**: Isolated testing of individual components
3. **Extensibility**: Easy addition of new providers and services
4. **Reusability**: Services can be reused across different contexts
5. **Reliability**: Better error isolation and recovery
6. **Performance**: Optimized dependencies and lazy loading

## Implementation Priority

1. **High Priority**: Infrastructure abstractions (immediate testing benefits)
2. **High Priority**: Core domain models (foundation for everything)
3. **Medium Priority**: Research services (core functionality)
4. **Medium Priority**: Synthesis services (content processing)
5. **Low Priority**: Query services (user-facing features)
6. **Low Priority**: Audit services (maintenance features)
