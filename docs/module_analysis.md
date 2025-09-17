# Phase 2: Module Analysis & Architecture Design

## Current Module Boundaries Analysis

### 1. **Infrastructure Layer Analysis**

#### Current State
- **Duplication**: `infrastructure/` and `services/` contain overlapping functionality
- **Mixed Abstractions**: Both protocol-based and concrete implementations
- **Circular Dependencies**: Container imports from infrastructure, infrastructure depends on domain
- **Service Location vs DI**: Two competing patterns for service access

#### Identified Modules

**A. Core Infrastructure Services**
```
infrastructure/
├── external/           # External API clients (LLM, Search, Content)
├── persistence/        # Storage and data persistence
├── messaging/          # Event and message infrastructure
└── config/            # Configuration management
```

**B. Service Abstractions**
```
interfaces/
├── external_services.py  # External service contracts
├── persistence.py        # Persistence contracts
├── messaging.py          # Messaging contracts
└── config.py            # Configuration contracts
```

#### Coupling Analysis
- **High Coupling**: Infrastructure modules depend on domain models
- **Protocol Violations**: Infrastructure leaking business logic
- **Factory Functions**: Mixed with protocol definitions

### 2. **Domain Layer Analysis**

#### Current State
- **Mixed Concerns**: Domain models, shared state, and constants in single file
- **Anemic Models**: Domain objects lack behavior
- **Shared State Coupling**: Domain models tightly coupled to shared state structure

#### Identified Modules

**A. Domain Core**
```
domain/
├── entities/           # Core business entities
├── value_objects/      # Value objects and invariants
├── events/            # Domain events
├── exceptions/        # Domain-specific exceptions
└── repositories/      # Repository interfaces
```

**B. Application State**
```
application/
├── state/             # Application state management
├── commands/          # Command definitions
├── queries/           # Query definitions
└── events/            # Application events
```

### 3. **Application Layer Analysis**

#### Current State
- **Node-Based Architecture**: Business logic scattered across PocketFlow nodes
- **Mixed Responsibilities**: Nodes handle UI, business logic, and infrastructure
- **Tight Coupling**: Direct utility function calls from nodes

#### Identified Modules

**A. Use Cases**
```
application/
├── use_cases/
│   ├── research/      # Research orchestration use cases
│   ├── auditing/      # Content auditing use cases
│   ├── querying/      # Query handling use cases
│   └── synthesis/     # Content synthesis use cases
```

**B. Application Services**
```
application/
├── services/
│   ├── research_service.py
│   ├── audit_service.py
│   ├── query_service.py
│   └── synthesis_service.py
```

### 4. **Presentation Layer Analysis**

#### Current State
- **CLI Coupling**: Business logic mixed with CLI presentation
- **No API Layer**: Only command-line interface
- **Direct Flow Execution**: CLI directly calls flow factories

#### Identified Modules

**A. Interface Adapters**
```
adapters/
├── cli/               # Command-line interface adapters
├── api/               # REST API adapters (future)
├── persistence/       # Persistence adapters
└── external/          # External service adapters
```

### 5. **Utility Layer Analysis**

#### Current State
- **God Module**: `utils/` contains 11 different utility modules
- **Mixed Abstractions**: Some utilities are infrastructure, others are pure functions
- **Direct Dependencies**: Utilities directly call infrastructure services

#### Identified Modules

**A. Pure Utilities**
```
shared/
├── utilities/
│   ├── text_processing.py
│   ├── data_structures.py
│   ├── hashing.py
│   └── validation.py
```

**B. Cross-Cutting Concerns**
```
shared/
├── kernel/
│   ├── logging.py
│   ├── caching.py
│   ├── metrics.py
│   └── error_handling.py
```

## Dependency Analysis

### Current Dependency Graph

```mermaid
graph TD
    CLI[cli.py] --> Flows[flows/]
    CLI --> SharedState[shared_state.py]
    CLI --> Container[container.py]

    Flows --> Nodes[nodes/]
    Flows --> Constants[constants.py]

    Nodes --> Utils[utils/]
    Nodes --> Domain[domain.py]
    Nodes --> Constants
    Nodes --> SharedState

    Utils --> Infrastructure[infrastructure/]
    Utils --> Services[services/]
    Utils --> Domain

    Infrastructure --> Domain
    Services --> Domain

    Container --> Infrastructure
    Infrastructure --> Container  # CIRCULAR!

    SharedState --> Domain
    Domain --> Constants
```

### Proposed Dependency Graph

```mermaid
graph TD
    CLI[CLI Adapter] --> UseCases[Use Cases]
    API[API Adapter] --> UseCases

    UseCases --> AppServices[Application Services]
    UseCases --> DomainServices[Domain Services]

    AppServices --> Domain[Domain Layer]
    AppServices --> Infrastructure[Infrastructure Adapters]

    DomainServices --> Domain
    DomainServices --> Repositories[Repository Interfaces]

    Repositories --> Infrastructure

    Infrastructure --> ExternalServices[External Services]
    Infrastructure --> Persistence[Persistence Layer]

    Domain --> SharedKernel[Shared Kernel]

    All --> Config[Configuration]
```

## Module Cohesion Analysis

### 1. **Single Responsibility Principle (SRP) Violations**

| Module | Current Responsibilities | SRP Violation |
|--------|-------------------------|----------------|
| `utils/compatibility.py` | Mock setup, service bridging, fallback logic | Multiple responsibilities |
| `nodes/discovery.py` | Source discovery, search orchestration, data transformation | Business logic + infrastructure |
| `shared_state.py` | State creation, validation, accessor functions | Data + behavior |
| `container.py` | Service registration, factory logic, configuration | Multiple patterns |

### 2. **High Cohesion Opportunities**

| Potential Module | Related Components | Cohesion Benefit |
|------------------|-------------------|------------------|
| `research.orchestration` | Discovery, ingestion, credibility services | Research workflow cohesion |
| `content.processing` | Chunking, embedding, synthesis utilities | Content processing pipeline |
| `audit.workflow` | Validation, correction, removal logic | Audit process cohesion |
| `query.engine` | Retrieval, coverage analysis, response generation | Query processing cohesion |

### 3. **Low Coupling Opportunities**

| Current Coupling | Proposed Solution | Benefit |
|------------------|-------------------|---------|
| Nodes → Utils → Infrastructure | Application Services → Infrastructure Adapters | Clear dependency direction |
| Container ↔ Infrastructure | Infrastructure Adapters → Dependency Injection | Remove circular dependencies |
| CLI → Flow Factories | CLI Adapter → Use Cases | Separate presentation from business logic |

## Interface Design Strategy

### 1. **Dependency Injection Pattern**

```python
# Current: Service Locator
def get_llm_client() -> LLMClient:
    return _container.llm_client

# Proposed: Constructor Injection
@dataclass
class ResearchUseCase:
    llm_service: LLMService
    search_service: SearchService
    content_service: ContentService
```

### 2. **Repository Pattern**

```python
# Current: Direct shared state manipulation
def persist_entry(shared, entry):
    shared["core_layer"]["entries"][entry["topic_path"]] = entry

# Proposed: Repository interface
class KnowledgeBaseRepository(Protocol):
    def save_entry(self, entry: Entry) -> None
    def find_entry(self, topic_path: str) -> Optional[Entry]
    def find_all_entries(self) -> List[Entry]
```

### 3. **Use Case Pattern**

```python
# Current: Node-based business logic
class DiscoverSourcesNode(Node):
    def exec(self, prep_res):
        # Business logic mixed with infrastructure

# Proposed: Use case with injected dependencies
class DiscoverSourcesUseCase:
    def __init__(self, search_service: SearchService):
        self.search_service = search_service

    def execute(self, request: DiscoveryRequest) -> DiscoveryResponse:
        # Pure business logic
```

## Migration Strategy

### Phase 2A: Infrastructure Consolidation (Week 1)

1. **Merge Infrastructure/Services**: Combine duplicated functionality
2. **Define Clear Interfaces**: Create protocol-based service contracts
3. **Remove Circular Dependencies**: Implement proper dependency injection
4. **Create Infrastructure Adapters**: Separate external concerns

### Phase 2B: Domain Extraction (Week 2)

1. **Extract Domain Models**: Move from `domain.py` to structured domain layer
2. **Create Repository Interfaces**: Define data access contracts
3. **Implement Domain Services**: Extract business logic from nodes
4. **Define Domain Events**: Create domain event system

### Phase 2C: Application Layer Creation (Week 3)

1. **Extract Use Cases**: Convert nodes to use case classes
2. **Create Application Services**: Implement service layer
3. **Define Commands/Queries**: Create CQRS pattern implementation
4. **Implement Application Events**: Create application event system

### Phase 2D: Adapter Layer Implementation (Week 4)

1. **Create CLI Adapters**: Extract CLI logic into adapters
2. **Implement Persistence Adapters**: Create repository implementations
3. **Build External Service Adapters**: Implement infrastructure adapters
4. **Create API Adapters**: Prepare for future API layer

## Success Metrics

### Architectural Metrics
- **Cyclomatic Complexity**: < 10 per module
- **Circular Dependencies**: 0
- **Module Coupling**: < 5 dependencies per module
- **Test Coverage**: > 90%

### Code Quality Metrics
- **SOLID Compliance**: All principles followed
- **DRY Principle**: No code duplication
- **Single Responsibility**: One reason to change per module
- **Open/Closed**: Extensible without modification

### Performance Metrics
- **Execution Time**: Maintain current baseline
- **Memory Usage**: No regression from baseline
- **Test Execution**: < 10 seconds for full suite

## Risk Assessment

### High Risk Items
1. **Shared State Refactoring**: Complex state management changes
2. **Node to Use Case Conversion**: Significant architectural shift
3. **Dependency Injection**: Potential runtime issues if not properly configured

### Mitigation Strategies
1. **Incremental Migration**: Small, testable changes with rollback capability
2. **Comprehensive Testing**: Full test coverage before/after each change
3. **Feature Flags**: Ability to switch between old/new implementations
4. **Performance Monitoring**: Continuous performance validation

## Implementation Roadmap

### Week 1: Infrastructure Foundation
- [ ] Analyze current infrastructure duplication
- [ ] Design unified service interfaces
- [ ] Implement dependency injection container
- [ ] Create infrastructure adapters
- [ ] Test infrastructure consolidation

### Week 2: Domain Layer
- [ ] Extract domain entities and value objects
- [ ] Create repository interfaces
- [ ] Implement domain services
- [ ] Define domain events
- [ ] Test domain layer isolation

### Week 3: Application Layer
- [ ] Extract use cases from nodes
- [ ] Create application services
- [ ] Implement CQRS pattern
- [ ] Define application events
- [ ] Test application layer

### Week 4: Adapter Layer & Integration
- [ ] Create CLI adapters
- [ ] Implement persistence adapters
- [ ] Build external service adapters
- [ ] Full system integration testing
- [ ] Performance validation

---

*This analysis provides the foundation for systematic modularization while maintaining system stability and functionality.*
