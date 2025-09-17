# Architecture Dependency Graph

## Current Architecture (As-Is)

```mermaid
graph TB
    subgraph "Presentation Layer"
        CLI[CLI Interface<br/>cli.py, __main__.py]
        FlowMap[FLOW_MAP<br/>Flow Selection]
    end

    subgraph "Application Layer"
        Flows[Flow Orchestration<br/>flows/factories.py]
        StateMgr[State Management<br/>shared_state.py]
    end

    subgraph "Business Logic Layer"
        Nodes[Node Implementations<br/>nodes/]
        Research[Research Services<br/>research/]
    end

    subgraph "Infrastructure Layer"
        Infra[Infrastructure Adapters<br/>infrastructure/]
        ServiceLoc[Service Locator<br/>service_locator.py]
    end

    subgraph "Data Layer"
        Domain[Domain Models<br/>domain.py]
        Constants[Constants<br/>constants.py]
    end

    subgraph "Utilities Layer"
        Utils[Utility Functions<br/>utils/]
        Services[Service Implementations<br/>services/]
    end

    CLI --> FlowMap
    FlowMap --> Flows
    Flows --> Nodes
    Flows --> StateMgr
    Nodes --> Research
    Nodes --> Infra
    Nodes --> Utils
    Nodes --> Domain
    Nodes --> Constants
    Research --> Infra
    Research --> Domain
    Infra --> ServiceLoc
    StateMgr --> Domain
    StateMgr --> Constants
    StateMgr --> Utils

    classDef presentation fill:#e1f5fe
    classDef application fill:#f3e5f5
    classDef business fill:#e8f5e8
    classDef infrastructure fill:#fff3e0
    classDef data fill:#fce4ec
    classDef utilities fill:#f1f8e9

    class CLI,FlowMap presentation
    class Flows,StateMgr application
    class Nodes,Research business
    class Infra,ServiceLoc infrastructure
    class Domain,Constants data
    class Utils,Services utilities
```

## Proposed Architecture (To-Be)

```mermaid
graph TB
    subgraph "Presentation Layer"
        CLI[CLI Interface<br/>cli/]
        Config[Configuration<br/>config/]
    end

    subgraph "Application Layer"
        AppSvc[Application Services<br/>application/]
        UseCases[Use Cases<br/>use_cases/]
        Commands[Commands & Queries<br/>commands/]
    end

    subgraph "Domain Layer"
        Core[Core Domain<br/>core/]
        Entities[Entities<br/>core/entities/]
        ValueObj[Value Objects<br/>core/value_objects/]
        DomainSvc[Domain Services<br/>core/services/]
    end

    subgraph "Infrastructure Layer"
        Adapters[Adapters<br/>adapters/]
        Repositories[Repositories<br/>adapters/repositories/]
        External[External Services<br/>adapters/external/]
    end

    subgraph "Research Pipeline"
        ResearchSvc[Research Services<br/>research/]
        Discovery[Discovery<br/>research/discovery/]
        Ingestion[Ingestion<br/>research/ingestion/]
        Credibility[Credibility<br/>research/credibility/]
    end

    subgraph "Knowledge Base"
        KBSvc[KB Services<br/>knowledge_base/]
        Persistence[Persistence<br/>knowledge_base/persistence/]
        Retrieval[Retrieval<br/>knowledge_base/retrieval/]
        Audit[Audit<br/>knowledge_base/audit/]
    end

    subgraph "Shared Utilities"
        SharedUtils[Shared Utils<br/>shared/]
        CommonTypes[Common Types<br/>shared/types/]
        Validators[Validators<br/>shared/validation/]
    end

    %% Dependencies (inward pointing)
    CLI --> Config
    CLI --> AppSvc

    AppSvc --> UseCases
    AppSvc --> Commands
    AppSvc --> Core

    UseCases --> ResearchSvc
    UseCases --> KBSvc
    UseCases --> Adapters

    Commands --> Core

    ResearchSvc --> Discovery
    ResearchSvc --> Ingestion
    ResearchSvc --> Credibility
    ResearchSvc --> Core

    KBSvc --> Persistence
    KBSvc --> Retrieval
    KBSvc --> Audit
    KBSvc --> Core

    Discovery --> Adapters
    Ingestion --> Adapters
    Credibility --> Adapters

    Persistence --> Adapters
    Retrieval --> Adapters
    Audit --> Adapters

    Adapters --> Repositories
    Adapters --> External
    Adapters --> SharedUtils

    Core --> Entities
    Core --> ValueObj
    Core --> DomainSvc

    Entities --> SharedUtils
    ValueObj --> SharedUtils
    DomainSvc --> SharedUtils

    classDef presentation fill:#e1f5fe,stroke:#01579b
    classDef application fill:#f3e5f5,stroke:#4a148c
    classDef domain fill:#e8f5e8,stroke:#1b5e20
    classDef infrastructure fill:#fff3e0,stroke:#e65100
    classDef research fill:#fce4ec,stroke:#880e4f
    classDef knowledge fill:#f1f8e9,stroke:#33691e
    classDef shared fill:#e0f2f1,stroke:#00695c

    class CLI,Config presentation
    class AppSvc,UseCases,Commands application
    class Core,Entities,ValueObj,DomainSvc domain
    class Adapters,Repositories,External infrastructure
    class ResearchSvc,Discovery,Ingestion,Credibility research
    class KBSvc,Persistence,Retrieval,Audit knowledge
    class SharedUtils,CommonTypes,Validators shared
```

## Module Coupling Analysis

### Current Architecture Coupling Metrics

| Module | Afferent Coupling | Efferent Coupling | Instability | Abstractness |
|--------|------------------|------------------|-------------|--------------|
| cli | 0 | 3 | 1.0 | 0.0 |
| flows | 2 | 2 | 0.5 | 0.0 |
| nodes | 3 | 5 | 0.63 | 0.0 |
| infrastructure | 4 | 1 | 0.2 | 0.8 |
| domain | 6 | 1 | 0.14 | 1.0 |
| utils | 8 | 2 | 0.2 | 0.9 |
| research | 1 | 3 | 0.75 | 0.0 |

### Proposed Architecture Coupling Goals

| Module | Target Instability | Target Abstractness | Coupling Strategy |
|--------|-------------------|-------------------|-------------------|
| core | < 0.2 | > 0.8 | High abstraction, low coupling |
| application | 0.3-0.7 | 0.2-0.5 | Balanced for orchestration |
| adapters | > 0.8 | < 0.2 | High instability, concrete implementations |
| research | 0.4-0.6 | 0.3-0.6 | Moderate coupling for workflow |
| knowledge_base | 0.4-0.6 | 0.3-0.6 | Moderate coupling for data operations |
| shared | < 0.3 | > 0.7 | Utility abstractions |

## Dependency Inversion Points

### Primary DIP Interfaces

```python
# adapters/ports.py
class LLMService(Protocol):
    """Port for LLM operations."""

class SearchService(Protocol):
    """Port for search operations."""

class StorageService(Protocol):
    """Port for persistence operations."""

# application/ports.py
class ResearchOrchestrator(Protocol):
    """Port for research workflow orchestration."""

class KnowledgeBasePort(Protocol):
    """Port for knowledge base operations."""

# core/ports.py
class DomainEventPublisher(Protocol):
    """Port for publishing domain events."""

class ValidationService(Protocol):
    """Port for domain validation."""
```

### Adapter Implementations

```python
# adapters/llm_adapter.py
class OpenAILLMAdapter(LLMService):
    """OpenAI implementation of LLMService."""

# adapters/search_adapter.py
class BraveSearchAdapter(SearchService):
    """Brave Search implementation of SearchService."""

# adapters/storage_adapter.py
class PostgreSQLAdapter(StorageService):
    """PostgreSQL implementation of StorageService."""
```

## Data Flow Architecture

### Request Flow (Outside-In)

```mermaid
sequenceDiagram
    participant CLI
    participant AppSvc as Application Service
    participant UseCase as Use Case
    participant ResearchSvc as Research Service
    participant Adapter as Infrastructure Adapter
    participant External as External Service

    CLI->>AppSvc: Execute Flow
    AppSvc->>UseCase: Orchestrate Use Case
    UseCase->>ResearchSvc: Execute Research
    ResearchSvc->>Adapter: Call Infrastructure
    Adapter->>External: External Operation
    External-->>Adapter: Response
    Adapter-->>ResearchSvc: Processed Result
    ResearchSvc-->>UseCase: Research Complete
    UseCase-->>AppSvc: Use Case Result
    AppSvc-->>CLI: Final Response
```

### Query Flow (Read Path)

```mermaid
sequenceDiagram
    participant CLI
    participant QuerySvc as Query Service
    participant KB as Knowledge Base
    participant Repo as Repository
    participant Cache as Cache Layer

    CLI->>QuerySvc: Execute Query
    QuerySvc->>KB: Retrieve Knowledge
    KB->>Repo: Query Data
    Repo->>Cache: Check Cache
    Cache-->>Repo: Cache Hit/Miss
    Repo->>Cache: Update Cache
    Repo-->>KB: Retrieved Data
    KB-->>QuerySvc: Formatted Results
    QuerySvc-->>CLI: Query Response
```

## Module Interaction Patterns

### Command-Query Separation

```python
# Commands (Write Operations)
class CreateKnowledgeEntry(Command):
    """Command to create new knowledge entry."""

class UpdateVerificationStatus(Command):
    """Command to update verification status."""

# Queries (Read Operations)
class GetKnowledgeByTopic(Query):
    """Query to retrieve knowledge by topic."""

class GetAuditReport(Query):
    """Query to generate audit reports."""
```

### Event-Driven Communication

```python
# Domain Events
class KnowledgeEntryCreated(Event):
    """Published when new knowledge entry created."""

class VerificationCompleted(Event):
    """Published when verification cycle completes."""

# Event Handlers
class AuditTrailUpdater:
    """Updates audit trail when knowledge changes."""

class NotificationService:
    """Sends notifications for important events."""
```

## Testing Architecture

### Test Module Organization

```
tests/
├── unit/                    # Unit tests per module
│   ├── test_core/
│   ├── test_application/
│   ├── test_adapters/
│   └── test_research/
├── integration/            # Cross-module integration tests
│   ├── test_flows/
│   └── test_end_to_end/
├── contracts/              # Interface contract tests
│   ├── test_ports/
│   └── test_adapters/
└── doubles/                # Test doubles and fakes
    ├── fake_adapters/
    └── stub_services/
```

### Test Pyramid Alignment

```mermaid
graph TD
    A[End-to-End Tests<br/>5%] --> B[Integration Tests<br/>20%]
    B --> C[Contract Tests<br/>25%]
    C --> D[Unit Tests<br/>50%]

    style A fill:#ffcccc
    style B fill:#ffddcc
    style C fill:#ffffcc
    style D fill:#ccffcc
```

## Migration Roadmap

### Phase 1: Foundation (Weeks 1-2)
- [ ] Define all module interfaces
- [ ] Create test doubles and contracts
- [ ] Implement configuration management
- [ ] Set up dependency injection container

### Phase 2: Infrastructure (Weeks 3-4)
- [ ] Implement infrastructure adapters
- [ ] Migrate external service integrations
- [ ] Update service locator to container pattern
- [ ] Validate adapter contracts

### Phase 3: Core & Application (Weeks 5-6)
- [ ] Extract core domain models
- [ ] Implement application services
- [ ] Refactor flow orchestration
- [ ] Update node implementations

### Phase 4: Business Logic (Weeks 7-8)
- [ ] Extract research pipeline services
- [ ] Implement knowledge base services
- [ ] Refactor remaining business logic
- [ ] Update flow factories

### Phase 5: Integration & Validation (Weeks 9-10)
- [ ] Comprehensive integration testing
- [ ] Performance validation
- [ ] Documentation updates
- [ ] Production deployment preparation

## Quality Gates

### Pre-Migration Requirements
- [ ] All 79 tests passing
- [ ] Performance baseline established
- [ ] Interface contracts defined
- [ ] Rollback strategy documented

### Post-Migration Validation
- [ ] Zero functional regressions
- [ ] Performance meets or exceeds baseline
- [ ] All interface contracts validated
- [ ] Documentation updated and accurate

### Success Metrics
- **Code Quality**: 30% reduction in cyclomatic complexity
- **Maintainability**: Module cohesion > 0.8
- **Testability**: 95%+ test coverage maintained
- **Performance**: < 5% degradation in execution time

