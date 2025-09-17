# Current Architecture Documentation

## System Flow Architecture

```mermaid
graph TD
    CLI[CLI Entry Point] --> FlowMgr[Flow Manager]
    FlowMgr --> InitialFlow[Initial Research Flow]
    FlowMgr --> GapFlow[Gap Fill Flow]
    FlowMgr --> AuditFlow[Audit Flow]
    FlowMgr --> QueryFlow[Query Handling Flow]

    InitialFlow --> Discovery[Discover Sources]
    InitialFlow --> Ingest[Ingest Content]
    InitialFlow --> Credibility[Assess Credibility]
    InitialFlow --> Synthesize[Synthesize Core]
    InitialFlow --> Persist[Persist Entries]

    GapFlow --> GapAnalysis[Gap Analysis]
    GapFlow --> TargetedResearch[Targeted Research]
    GapFlow --> UpdateWriter[Dynamic Update Writer]

    AuditFlow --> ValidationScan[Validation Scan]
    AuditFlow --> CorrectionPlanner[Correction Planner]
    AuditFlow --> RemovalHandler[False Info Removal]

    QueryFlow --> Retrieval[Query Retrieval]
    QueryFlow --> CoverageDecision[Coverage Decision]
    QueryFlow --> ResponseComposer[Response Composer]
    QueryFlow --> Logger[Answer Logger]
```

## Current Module Dependencies

```mermaid
graph TD
    subgraph "Entry Points"
        CLI[cli.py]
        Main[__main__.py]
    end

    subgraph "Core Logic"
        Flows[flows/factories.py]
        Nodes[nodes/]
        Constants[constants.py]
        Domain[domain.py]
    end

    subgraph "State Management"
        SharedState[shared_state.py]
        Container[container.py]
        ServiceLocator[infrastructure/service_locator.py]
    end

    subgraph "Infrastructure (Duplicated)"
        InfraLLM[infrastructure/llm/]
        InfraSearch[infrastructure/search/]
        InfraStorage[infrastructure/storage/]
        InfraContent[infrastructure/content/]
    end

    subgraph "Services (Duplicated)"
        SvcLLM[services/llm/]
        SvcSearch[services/search/]
        SvcStorage[services/storage/]
        SvcEmbedding[services/embedding/]
    end

    subgraph "Business Logic"
        ResearchSvc[research/]
        Utils[utils/]
    end

    CLI --> Flows
    CLI --> SharedState
    Main --> CLI

    Flows --> Nodes
    Flows --> Constants

    Nodes --> Utils
    Nodes --> Domain
    Nodes --> Constants
    Nodes --> SharedState

    SharedState --> Domain
    Container --> InfraLLM
    Container --> InfraSearch
    Container --> InfraStorage
    Container --> InfraContent

    ServiceLocator --> InfraLLM
    ServiceLocator --> InfraSearch
    ServiceLocator --> InfraStorage
    ServiceLocator --> InfraContent

    Utils --> InfraLLM
    Utils --> InfraSearch
    Utils --> InfraContent
    Utils --> InfraStorage
    Utils --> SvcLLM
    Utils --> SvcSearch
    Utils --> SvcStorage
    Utils --> Domain

    ResearchSvc --> Domain
    ResearchSvc --> Utils
```

## Data Flow Architecture

```mermaid
graph TD
    subgraph "Shared Store Layers"
        Topic["topic (str)"]
        Guidelines["guidelines (dict)"]
        CoreLayer["core_layer (dict)"]
        DynamicLayer["dynamic_layer (list)"]
        VerificationLayer["verification_layer (dict)"]
        MetadataLayer["metadata_layer (dict)"]
        CycleState["cycle_state (dict)"]
        QuerySession["query_session (dict)"]
    end

    subgraph "Core Layer Structure"
        CoreEntries["entries (dict)"]
        EmbeddingsIndex["embeddings_index (dict)"]
    end

    subgraph "Dynamic Layer Structure"
        DynamicUpdates["updates (list of dicts)"]
    end

    subgraph "Verification Layer Structure"
        OpenItems["open_items (list)"]
        FactCheckLog["fact_check_log (list)"]
    end

    subgraph "Metadata Layer Structure"
        SourcesCatalog["sources_catalog (dict)"]
        ChangeHistory["change_history (list)"]
    end

    CoreLayer --> CoreEntries
    CoreLayer --> EmbeddingsIndex

    DynamicLayer --> DynamicUpdates

    VerificationLayer --> OpenItems
    VerificationLayer --> FactCheckLog

    MetadataLayer --> SourcesCatalog
    MetadataLayer --> ChangeHistory
```

## Service Interface Analysis

### Current Service Interfaces

```python
# LLM Service Interface (Duplicated)
class LLMClient(Protocol):
    def call(self, prompt: str, schema: Optional[Dict] = None) -> Any: ...

class LLMService(Protocol):
    def call_llm(self, prompt: str, schema: Optional[Dict] = None) -> Any: ...

# Search Service Interface (Duplicated)
class SearchClient(Protocol):
    def search(self, query: str) -> List[Dict]: ...

# Storage Service Interface (Duplicated)
class StorageClient(Protocol):
    def store(self, key: str, value: Any) -> None: ...
    def retrieve(self, key: str) -> Any: ...

# Content Service Interface
class ContentClient(Protocol):
    def fetch(self, url: str) -> Dict[str, Any]: ...
```

## Dependency Injection Patterns

### Current Patterns (Problematic)

1. **Global Service Locator**
```python
# infrastructure/service_locator.py
_service_locator = ServiceLocator()

def get_llm_client() -> LLMClient:
    return _get_service_locator().llm_client
```

2. **Container Pattern**
```python
# container.py
_container = DefaultServiceContainer()

def get_container() -> ServiceContainer:
    return _container
```

3. **Direct Import Pattern**
```python
# utils/call_llm.py
from ..infrastructure.llm.fallback_provider import create_fallback_client
```

### Issues with Current Patterns

- **Multiple Patterns**: Three different ways to access services
- **Global State**: Both service locator and container use global variables
- **Tight Coupling**: Direct imports create tight coupling
- **Testing Difficulties**: Global state makes testing challenging
- **Inconsistent Interfaces**: Duplicated but slightly different interfaces

## Node Architecture Analysis

### Current Node Structure

```mermaid
classDiagram
    class Node {
        +prep(shared) Any
        +exec(prep_res) Any
        +exec_fallback(prep_res, exc) Any
        +post(shared, prep_res, exec_res) str
        +set_params(params) void
        -params: Dict
        -cur_retry: int
        -max_retries: int
    }

    class BatchNode {
        +prep(shared) Iterable
        +exec(item) Any
        +post(shared, prep_res, exec_res_list) str
    }

    class AsyncNode {
        +prep_async(shared) Awaitable
        +exec_async(prep_res) Awaitable
        +post_async(shared, prep_res, exec_res) Awaitable[str]
    }

    Node <|-- BatchNode
    Node <|-- AsyncNode
```

### Node Dependencies

Each node currently:
- Directly imports utility functions
- Accesses shared state directly
- May use service locator or container
- Handles its own error scenarios
- Manages its own logging

## Test Architecture Issues

### Current Test Problems

1. **Failing Tests**: 13/79 tests failing (16.5%)
2. **Mock Complexity**: Complex mocking setup for integration tests
3. **Global State**: Difficult to isolate tests due to global containers
4. **Inconsistent Fixtures**: Different test setup patterns across modules

### Test Categories

- **Unit Tests**: Test individual functions/utilities
- **Integration Tests**: Test node interactions and data flow
- **CLI Tests**: Test command-line interface behavior
- **Flow Tests**: Test complete flow execution

## Performance Baseline

### Current Performance Characteristics

- **Memory Usage**: In-memory storage (no persistence layer)
- **Execution Time**: ~5 seconds for full test suite
- **Concurrent Operations**: Single-threaded execution
- **External Calls**: Mocked for testing (deterministic)

### Performance Bottlenecks

1. **Sequential Processing**: All nodes execute sequentially
2. **In-Memory Storage**: No caching or optimization
3. **Synchronous I/O**: All operations are synchronous
4. **No Batching**: Individual service calls instead of batch operations

## Migration Strategy Overview

### Target Architecture

```mermaid
graph TD
    subgraph "Presentation Layer"
        CLI_CLI[CLI Adapters]
        API[API Adapters]
    end

    subgraph "Application Layer"
        UseCases[Use Cases]
        Commands[Commands]
        Queries[Queries]
        Events[Event Handlers]
    end

    subgraph "Domain Layer"
        Entities[Domain Entities]
        Services[Domain Services]
        Repositories[Repository Interfaces]
        DomainEvents[Domain Events]
    end

    subgraph "Infrastructure Layer"
        Persistence[Persistence Adapters]
        External[External Service Adapters]
        Messaging[Message Infrastructure]
        Config[Configuration]
    end

    subgraph "Shared Kernel"
        Utils[Pure Utilities]
        Types[Shared Types]
        Kernel[Cross-cutting Concerns]
    end

    CLI_CLI --> UseCases
    API --> UseCases

    UseCases --> DomainServices
    Commands --> DomainServices
    Queries --> DomainServices
    Events --> DomainServices

    DomainServices --> Entities
    DomainServices --> Repositories
    DomainServices --> DomainEvents

    Repositories --> Persistence
    DomainEvents --> Messaging

    UseCases --> External
    Commands --> External
    Queries --> External

    All --> Utils
    All --> Types
    All --> Kernel
```

### Migration Phases

1. **Phase 1**: Infrastructure consolidation and cleanup
2. **Phase 2**: Domain layer extraction and interface definition
3. **Phase 3**: Application layer implementation
4. **Phase 4**: Adapter layer creation and testing
5. **Phase 5**: Quality assurance and optimization

---

*This document provides the comprehensive baseline analysis for the modularization effort.*
