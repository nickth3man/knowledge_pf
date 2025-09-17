# Module Interface Contracts & Dependency Injection

## Overview

This document defines the clear interfaces and contracts for each proposed module in the refactored architecture. Each module interface follows SOLID principles with explicit pre-conditions, post-conditions, and error handling contracts.

## 1. Core Domain Module

### Responsibilities
- Define business entities and value objects
- Implement domain validation rules
- Provide type-safe domain operations

### Interface Definition

```python
# core/__init__.py
from .entities import (
    KnowledgeEntry,
    SourceDescriptor,
    VerificationItem,
    ResearchNote,
    DocumentPayload
)
from .value_objects import (
    TopicPath,
    ConfidenceScore,
    CredibilityThreshold
)
from .services import (
    DomainValidationService,
    EntityFactory
)
from .events import (
    KnowledgeEntryCreated,
    VerificationCompleted,
    ResearchCycleStarted
)

__all__ = [
    "KnowledgeEntry", "SourceDescriptor", "VerificationItem",
    "ResearchNote", "DocumentPayload", "TopicPath", "ConfidenceScore",
    "CredibilityThreshold", "DomainValidationService", "EntityFactory",
    "KnowledgeEntryCreated", "VerificationCompleted", "ResearchCycleStarted"
]
```

### Key Contracts

#### DomainValidationService
```python
class DomainValidationService(Protocol):
    """Validates domain invariants and business rules."""

    def validate_knowledge_entry(self, entry: KnowledgeEntry) -> ValidationResult:
        """Validate knowledge entry business rules.

        Pre-conditions:
        - entry is not None
        - entry.topic_path is valid TopicPath format

        Post-conditions:
        - Returns ValidationResult with is_valid flag
        - If invalid, includes specific error messages
        - No side effects on input entry
        """
        ...

    def validate_source_credibility(self, score: ConfidenceScore) -> bool:
        """Validate source credibility score.

        Pre-conditions:
        - score is ConfidenceScore instance

        Post-conditions:
        - Returns True if score meets credibility threshold
        - No side effects
        """
        ...
```

## 2. Application Services Module

### Responsibilities
- Orchestrate use cases and workflows
- Manage application state transitions
- Coordinate cross-cutting concerns

### Interface Definition

```python
# application/__init__.py
from .services import (
    FlowOrchestrator,
    StateManager,
    ResearchCoordinator
)
from .commands import (
    StartResearchCommand,
    ProcessGapCommand,
    ValidateKnowledgeCommand,
    AnswerQueryCommand
)
from .queries import (
    GetKnowledgeQuery,
    GetResearchStatusQuery,
    GetAuditReportQuery
)

__all__ = [
    "FlowOrchestrator", "StateManager", "ResearchCoordinator",
    "StartResearchCommand", "ProcessGapCommand", "ValidateKnowledgeCommand",
    "AnswerQueryCommand", "GetKnowledgeQuery", "GetResearchStatusQuery",
    "GetAuditReportQuery"
]
```

### Key Contracts

#### FlowOrchestrator
```python
class FlowOrchestrator(Protocol):
    """Orchestrates complex business workflows."""

    def execute_research_flow(
        self,
        command: StartResearchCommand
    ) -> ResearchResult:
        """Execute complete research workflow.

        Pre-conditions:
        - command.topic is non-empty string
        - command.goals is valid list of strings
        - System has required infrastructure dependencies

        Post-conditions:
        - Returns ResearchResult with success status
        - If successful, knowledge base contains new entries
        - State transitions logged appropriately
        - No partial states left in inconsistent state

        Error conditions:
        - InfrastructureFailure: When external services unavailable
        - ValidationError: When input validation fails
        - ConcurrencyError: When concurrent operations conflict
        """
        ...

    def execute_query_flow(
        self,
        command: AnswerQueryCommand
    ) -> QueryResult:
        """Execute query answering workflow.

        Pre-conditions:
        - command.question is non-empty string
        - Knowledge base accessible

        Post-conditions:
        - Returns QueryResult with answer and citations
        - Query logged in audit trail
        - No modifications to knowledge base unless research triggered
        """
        ...
```

## 3. Infrastructure Adapters Module

### Responsibilities
- Provide external service implementations
- Handle data persistence operations
- Manage configuration and environment

### Interface Definition

```python
# adapters/__init__.py
from .llm import LLMAdapter
from .search import SearchAdapter
from .storage import StorageAdapter
from .content import ContentAdapter
from .config import Configuration

__all__ = [
    "LLMAdapter", "SearchAdapter", "StorageAdapter",
    "ContentAdapter", "Configuration"
]
```

### Key Contracts

#### LLMAdapter
```python
class LLMAdapter(Protocol):
    """Adapter for Large Language Model services."""

    def generate_completion(
        self,
        prompt: str,
        options: CompletionOptions = None
    ) -> CompletionResult:
        """Generate text completion using LLM.

        Pre-conditions:
        - prompt is non-empty string
        - options meet service constraints (token limits, etc.)

        Post-conditions:
        - Returns CompletionResult with generated text
        - If successful, result.text is non-empty
        - Usage metrics included in result
        - No modifications to external state

        Error conditions:
        - ServiceUnavailable: When LLM service down
        - RateLimitExceeded: When API limits hit
        - InvalidRequest: When prompt violates constraints
        - TokenLimitExceeded: When prompt too long
        """
        ...

    def is_available(self) -> bool:
        """Check if LLM service is available.

        Post-conditions:
        - Returns True if service can handle requests
        - No side effects
        - Safe to call repeatedly
        """
        ...
```

## 4. Research Pipeline Module

### Responsibilities
- Execute research workflows
- Process and evaluate sources
- Generate synthesized knowledge

### Interface Definition

```python
# research/__init__.py
from .services import (
    DiscoveryService,
    IngestionService,
    CredibilityService,
    SynthesisService
)
from .models import (
    ResearchContext,
    SourceEvaluation,
    SynthesisResult
)

__all__ = [
    "DiscoveryService", "IngestionService", "CredibilityService",
    "SynthesisService", "ResearchContext", "SourceEvaluation",
    "SynthesisResult"
]
```

### Key Contracts

#### DiscoveryService
```python
class DiscoveryService(Protocol):
    """Discovers relevant sources for research topics."""

    def discover_sources(
        self,
        topic: str,
        goals: List[str],
        context: ResearchContext
    ) -> List[SourceDescriptor]:
        """Discover candidate sources for topic.

        Pre-conditions:
        - topic is non-empty string
        - goals is non-empty list of strings
        - context provides search parameters

        Post-conditions:
        - Returns list of SourceDescriptor instances
        - Each descriptor has valid URL and metadata
        - Sources are deduplicated
        - Search is logged for audit purposes

        Error conditions:
        - SearchFailure: When search service unavailable
        - InvalidTopic: When topic violates search constraints
        - RateLimitExceeded: When search API limits hit
        """
        ...
```

## 5. Knowledge Base Module

### Responsibilities
- Manage knowledge persistence and retrieval
- Handle entry lifecycle operations
- Coordinate verification and audit processes

### Interface Definition

```python
# knowledge_base/__init__.py
from .services import (
    KnowledgeBaseService,
    PersistenceService,
    RetrievalService,
    AuditService
)
from .repositories import (
    KnowledgeRepository,
    VerificationRepository,
    AuditRepository
)

__all__ = [
    "KnowledgeBaseService", "PersistenceService", "RetrievalService",
    "AuditService", "KnowledgeRepository", "VerificationRepository",
    "AuditRepository"
]
```

### Key Contracts

#### KnowledgeBaseService
```python
class KnowledgeBaseService(Protocol):
    """Main service for knowledge base operations."""

    def store_entry(self, entry: KnowledgeEntry) -> EntryId:
        """Store a knowledge entry.

        Pre-conditions:
        - entry passes domain validation
        - User has write permissions
        - Storage system accessible

        Post-conditions:
        - Returns unique EntryId
        - Entry retrievable via get_entry
        - Change logged in audit trail
        - No duplicate entries created

        Error conditions:
        - ValidationError: When entry invalid
        - StorageFailure: When persistence fails
        - ConcurrencyError: When concurrent writes conflict
        """
        ...

    def retrieve_relevant(
        self,
        query: str,
        limit: int = 10
    ) -> List[KnowledgeEntry]:
        """Retrieve relevant knowledge entries.

        Pre-conditions:
        - query is non-empty string
        - limit > 0 and reasonable

        Post-conditions:
        - Returns list of relevant entries (may be empty)
        - Entries ordered by relevance
        - No modifications to knowledge base
        - Retrieval operation logged

        Error conditions:
        - InvalidQuery: When query malformed
        - StorageFailure: When retrieval fails
        """
        ...
```

## 6. Shared Utilities Module

### Responsibilities
- Provide pure utility functions
- Handle cross-cutting technical concerns
- Offer common data transformations

### Interface Definition

```python
# shared/__init__.py
from .utilities import (
    TextChunker,
    EmbeddingGenerator,
    TimeProvider,
    IdGenerator
)
from .validation import (
    InputValidator,
    ResultValidator
)
from .types import (
    Result,
    Error,
    ValidationResult
)

__all__ = [
    "TextChunker", "EmbeddingGenerator", "TimeProvider", "IdGenerator",
    "InputValidator", "ResultValidator", "Result", "Error", "ValidationResult"
]
```

### Key Contracts

#### TextChunker
```python
class TextChunker(Protocol):
    """Handles text chunking operations."""

    def chunk_text(
        self,
        text: str,
        chunk_size: int,
        overlap: int = 0
    ) -> List[TextChunk]:
        """Chunk text into manageable pieces.

        Pre-conditions:
        - text is non-empty string
        - chunk_size > 0
        - overlap >= 0 and < chunk_size

        Post-conditions:
        - Returns list of TextChunk objects
        - Each chunk respects size and overlap constraints
        - Chunks cover entire input text
        - No text loss or duplication

        Error conditions:
        - InvalidInput: When parameters violate constraints
        """
        ...
```

## Dependency Injection Configuration

### Container Definition
```python
# containers.py
from dataclasses import dataclass
from typing import Protocol

@dataclass
class ServiceContainer:
    """Dependency injection container."""

    # Infrastructure
    llm_adapter: LLMAdapter
    search_adapter: SearchAdapter
    storage_adapter: StorageAdapter
    content_adapter: ContentAdapter

    # Domain services
    domain_validation: DomainValidationService

    # Application services
    flow_orchestrator: FlowOrchestrator
    state_manager: StateManager

    # Research services
    discovery_service: DiscoveryService
    ingestion_service: IngestionService
    credibility_service: CredibilityService
    synthesis_service: SynthesisService

    # Knowledge base
    knowledge_base: KnowledgeBaseService

    # Utilities
    text_chunker: TextChunker
    embedding_generator: EmbeddingGenerator
    time_provider: TimeProvider

class ContainerFactory(Protocol):
    """Factory for creating service containers."""

    def create_production_container(self) -> ServiceContainer:
        """Create container with production implementations."""
        ...

    def create_test_container(self) -> ServiceContainer:
        """Create container with test implementations."""
        ...
```

### Configuration Management
```python
# config/__init__.py
from .settings import ApplicationSettings
from .validation import validate_settings

__all__ = ["ApplicationSettings", "validate_settings"]

# Usage
settings = ApplicationSettings.from_env()
validate_settings(settings)
container = ContainerFactory.create(settings)
```

## Interface Segregation & Testing

### Test Doubles
Each interface will have corresponding test doubles:

```python
# tests/doubles/__init__.py
from .llm import FakeLLMAdapter
from .search import FakeSearchAdapter
from .storage import FakeStorageAdapter
from .knowledge_base import FakeKnowledgeBaseService

__all__ = [
    "FakeLLMAdapter", "FakeSearchAdapter", "FakeStorageAdapter",
    "FakeKnowledgeBaseService"
]
```

### Contract Tests
```python
# tests/contracts/__init__.py
from .llm_contract import test_llm_adapter_contract
from .knowledge_base_contract import test_knowledge_base_contract

__all__ = ["test_llm_adapter_contract", "test_knowledge_base_contract"]
```

## Migration Strategy

### Phase 1: Interface Definition
1. Define all module interfaces with contracts
2. Create test doubles for each interface
3. Implement contract tests

### Phase 2: Adapter Implementation
1. Implement infrastructure adapters
2. Migrate existing code to use new interfaces
3. Update service locator to use container pattern

### Phase 3: Service Refactoring
1. Extract application services
2. Implement domain services
3. Refactor nodes to use new services

### Phase 4: Integration & Testing
1. Update flow factories to use container
2. Run comprehensive integration tests
3. Validate performance and functionality

## Quality Assurance

### Interface Compliance
- **Pre-condition Validation**: All implementations validate inputs
- **Post-condition Verification**: Contract tests verify outputs
- **Error Handling**: Consistent error types and messages

### Performance Contracts
- **Latency Bounds**: Define acceptable response times
- **Resource Limits**: Specify memory and CPU constraints
- **Scalability Requirements**: Define concurrent operation limits

### Monitoring & Observability
- **Metrics Collection**: Interface usage and performance metrics
- **Health Checks**: Service availability validation
- **Error Tracking**: Centralized error logging and alerting

