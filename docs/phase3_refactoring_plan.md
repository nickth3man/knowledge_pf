# Phase 3: Incremental Refactoring Implementation

## Refactoring Overview

Phase 3 focuses on **incremental, safe refactoring** with zero functional impact. Each step includes:
- Comprehensive testing before/after
- Rollback capability
- Performance validation
- Functional equivalence verification

## Step 1: Infrastructure Consolidation (Week 1)

### Goal: Eliminate duplication between `infrastructure/` and `services/`

#### Current Issues
- Duplicate LLM implementations (`infrastructure/llm/` vs `services/llm/`)
- Duplicate search implementations (`infrastructure/search/` vs `services/search/`)
- Duplicate storage implementations (`infrastructure/storage/` vs `services/storage/`)
- Conflicting service access patterns (Container vs Service Locator)

#### Implementation Plan

**1A: Analyze Current Usage Patterns**
```bash
# Find all imports of infrastructure modules
grep -r "from.*infrastructure" src/dynamic_kb/

# Find all imports of services modules
grep -r "from.*services" src/dynamic_kb/

# Identify which implementation is actually used
grep -r "create_fallback_client\|FallbackLLMService" src/dynamic_kb/
```

**1B: Create Unified Infrastructure Layer**
```python
# New structure under infrastructure/
infrastructure/
├── core/                    # Core infrastructure protocols
│   ├── llm.py              # Unified LLM protocol
│   ├── search.py           # Unified search protocol
│   ├── storage.py          # Unified storage protocol
│   └── content.py          # Unified content protocol
├── providers/              # Concrete implementations
│   ├── openai_llm.py       # OpenAI LLM provider
│   ├── fallback_llm.py     # Fallback LLM provider
│   ├── web_search.py       # Web search provider
│   ├── memory_storage.py   # In-memory storage provider
│   └── web_content.py      # Web content provider
└── adapters/               # Adapter layer for external services
    ├── llm_adapter.py
    ├── search_adapter.py
    ├── storage_adapter.py
    └── content_adapter.py
```

**1C: Implement Dependency Injection Container**
```python
# infrastructure/container.py
from typing import Protocol
from .core.llm import LLMService
from .core.search import SearchService
from .providers.fallback_llm import FallbackLLMProvider
from .providers.web_search import WebSearchProvider

class InfrastructureContainer(Protocol):
    @property
    def llm_service(self) -> LLMService: ...

    @property
    def search_service(self) -> SearchService: ...

class DefaultInfrastructureContainer:
    def __init__(self):
        self._llm_service: Optional[LLMService] = None
        self._search_service: Optional[SearchService] = None

    @property
    def llm_service(self) -> LLMService:
        if self._llm_service is None:
            self._llm_service = self._create_llm_service()
        return self._llm_service

    def _create_llm_service(self) -> LLMService:
        # Configuration-based service creation
        if os.environ.get("POCKETFLOW_USE_LIVE_LLM") == "1":
            return OpenAILLMAdapter()
        return FallbackLLMAdapter()
```

**1D: Migration Strategy**
```python
# Step 1: Create new unified infrastructure (no breaking changes)
# Step 2: Update container.py to use new infrastructure
# Step 3: Update utils to use container instead of direct imports
# Step 4: Remove old infrastructure/ and services/ directories
# Step 5: Update all imports throughout codebase
```

#### Testing Strategy
```python
def test_infrastructure_consolidation():
    """Test that consolidated infrastructure maintains same behavior."""

    # Test old interface still works
    old_container = get_container()
    old_result = old_container.llm_client.call("test")

    # Test new interface works
    new_container = get_infrastructure_container()
    new_result = new_container.llm_service.call("test")

    # Results should be identical
    assert old_result == new_result

def test_dependency_injection():
    """Test that dependency injection works correctly."""

    # Test with mock services
    mock_llm = MockLLMService()
    container = TestInfrastructureContainer(llm_service=mock_llm)

    # Should use injected service
    service = container.llm_service
    assert service is mock_llm
```

## Step 2: Domain Layer Extraction (Week 2)

### Goal: Extract domain models and create clean domain layer

#### Current Issues
- Domain models mixed with shared state in `domain.py`
- Business logic scattered across nodes and utils
- No clear domain boundaries

#### Implementation Plan

**2A: Extract Domain Entities**
```python
# domain/entities/knowledge_entry.py
@dataclass(frozen=True)
class KnowledgeEntry:
    topic_path: str
    title: str
    content: str
    citations: List[str]
    confidence: float
    embedding: List[float]
    last_reviewed: datetime
    expiry: Optional[datetime] = None

    def is_expired(self) -> bool:
        return self.expiry and self.expiry < datetime.utcnow()

    def is_stale(self, threshold_days: int = 30) -> bool:
        return (datetime.utcnow() - self.last_reviewed).days > threshold_days
```

**2B: Create Domain Services**
```python
# domain/services/knowledge_service.py
class KnowledgeService:
    def __init__(self, repository: KnowledgeRepository):
        self.repository = repository

    def find_knowledge(self, topic_path: str) -> Optional[KnowledgeEntry]:
        return self.repository.find_by_topic_path(topic_path)

    def save_knowledge(self, entry: KnowledgeEntry) -> None:
        self.repository.save(entry)

    def find_related_knowledge(self, embedding: List[float], limit: int = 5) -> List[KnowledgeEntry]:
        return self.repository.find_by_embedding_similarity(embedding, limit)
```

**2C: Create Repository Interfaces**
```python
# domain/repositories/knowledge_repository.py
class KnowledgeRepository(Protocol):
    def find_by_topic_path(self, topic_path: str) -> Optional[KnowledgeEntry]: ...

    def find_by_embedding_similarity(self, embedding: List[float], limit: int) -> List[KnowledgeEntry]: ...

    def save(self, entry: KnowledgeEntry) -> None: ...

    def find_all_expired(self) -> List[KnowledgeEntry]: ...
```

#### Testing Strategy
```python
def test_domain_entities():
    """Test domain entity behavior."""
    entry = KnowledgeEntry(
        topic_path="ai/history",
        title="AI History",
        content="AI started in 1950s...",
        citations=["https://example.com"],
        confidence=0.8,
        embedding=[0.1, 0.2, 0.3],
        last_reviewed=datetime.utcnow()
    )

    assert not entry.is_expired()
    assert not entry.is_stale()

def test_domain_services():
    """Test domain service with mock repository."""
    mock_repo = MockKnowledgeRepository()
    service = KnowledgeService(mock_repo)

    # Test service behavior
    entry = service.find_knowledge("ai/history")
    assert entry is not None
    assert entry.topic_path == "ai/history"
```

## Step 3: Application Layer Creation (Week 3)

### Goal: Extract business logic from nodes into use cases

#### Current Issues
- Business logic scattered across PocketFlow nodes
- Nodes mix UI concerns with business logic
- Hard to test business logic in isolation

#### Implementation Plan

**3A: Extract Use Cases**
```python
# application/use_cases/discover_sources.py
class DiscoverSourcesUseCase:
    def __init__(
        self,
        search_service: SearchService,
        content_service: ContentService,
        llm_service: LLMService
    ):
        self.search_service = search_service
        self.content_service = content_service
        self.llm_service = llm_service

    def execute(self, request: DiscoverSourcesRequest) -> DiscoverSourcesResponse:
        # Step 1: Generate search queries
        search_queries = self._generate_search_queries(request.topic, request.goals)

        # Step 2: Execute searches
        search_results = []
        for query in search_queries:
            results = self.search_service.search(query)
            search_results.extend(results)

        # Step 3: Deduplicate and filter
        unique_sources = self._deduplicate_sources(search_results)

        # Step 4: Return response
        return DiscoverSourcesResponse(
            sources=unique_sources,
            total_found=len(unique_sources)
        )
```

**3B: Create Application Services**
```python
# application/services/research_service.py
class ResearchService:
    def __init__(
        self,
        discover_sources_use_case: DiscoverSourcesUseCase,
        ingest_content_use_case: IngestContentUseCase,
        assess_credibility_use_case: AssessCredibilityUseCase
    ):
        self.discover_sources = discover_sources_use_case
        self.ingest_content = ingest_content_use_case
        self.assess_credibility = assess_credibility_use_case

    def execute_research_flow(self, topic: str, goals: List[str]) -> ResearchResult:
        # Orchestrate the research workflow
        discovery_result = self.discover_sources.execute(
            DiscoverSourcesRequest(topic=topic, goals=goals)
        )

        # Continue with remaining steps...
        return ResearchResult(
            topic=topic,
            sources_discovered=len(discovery_result.sources),
            status="completed"
        )
```

#### Testing Strategy
```python
def test_discover_sources_use_case():
    """Test discover sources use case with mocked dependencies."""
    mock_search = MockSearchService()
    mock_content = MockContentService()
    mock_llm = MockLLMService()

    use_case = DiscoverSourcesUseCase(mock_search, mock_content, mock_llm)

    request = DiscoverSourcesRequest(topic="AI", goals=["history"])
    response = use_case.execute(request)

    assert response.total_found > 0
    assert len(response.sources) == response.total_found

def test_research_service_orchestration():
    """Test that research service properly orchestrates use cases."""
    mock_discover = MockDiscoverSourcesUseCase()
    mock_ingest = MockIngestContentUseCase()
    mock_assess = MockAssessCredibilityUseCase()

    service = ResearchService(mock_discover, mock_ingest, mock_assess)
    result = service.execute_research_flow("AI", ["history"])

    assert result.topic == "AI"
    assert result.status == "completed"
```

## Step 4: Adapter Layer Implementation (Week 4)

### Goal: Create clean separation between application and infrastructure

#### Implementation Plan

**4A: Create CLI Adapters**
```python
# adapters/cli/research_cli_adapter.py
class ResearchCLIAdapter:
    def __init__(self, research_service: ResearchService):
        self.research_service = research_service

    def handle_research_command(self, topic: str, goals: List[str]) -> None:
        result = self.research_service.execute_research_flow(topic, goals)

        # Format and display results
        print(f"Research completed for topic: {result.topic}")
        print(f"Sources discovered: {result.sources_discovered}")
        print(f"Status: {result.status}")

# adapters/cli/cli_application.py
class CLIApplication:
    def __init__(self, research_adapter: ResearchCLIAdapter):
        self.research_adapter = research_adapter

    def run(self, args: argparse.Namespace) -> None:
        if args.command == "research":
            self.research_adapter.handle_research_command(
                args.topic,
                args.goals or []
            )
```

**4B: Create Persistence Adapters**
```python
# adapters/persistence/knowledge_repository_adapter.py
class KnowledgeRepositoryAdapter(KnowledgeRepository):
    def __init__(self, storage_service: StorageService):
        self.storage = storage_service

    def find_by_topic_path(self, topic_path: str) -> Optional[KnowledgeEntry]:
        data = self.storage.retrieve(f"knowledge:{topic_path}")
        return self._deserialize_entry(data) if data else None

    def save(self, entry: KnowledgeEntry) -> None:
        data = self._serialize_entry(entry)
        self.storage.store(f"knowledge:{entry.topic_path}", data)
```

#### Testing Strategy
```python
def test_cli_adapter():
    """Test CLI adapter properly delegates to service."""
    mock_service = MockResearchService()
    adapter = ResearchCLIAdapter(mock_service)

    with patch('builtins.print') as mock_print:
        adapter.handle_research_command("AI", ["history"])

    mock_print.assert_called_with("Research completed for topic: AI")

def test_persistence_adapter():
    """Test persistence adapter correctly serializes/deserializes."""
    mock_storage = MockStorageService()
    adapter = KnowledgeRepositoryAdapter(mock_storage)

    entry = KnowledgeEntry(
        topic_path="ai/history",
        title="AI History",
        content="Content...",
        citations=[],
        confidence=0.8,
        embedding=[0.1, 0.2],
        last_reviewed=datetime.utcnow()
    )

    # Test save
    adapter.save(entry)

    # Test retrieve
    retrieved = adapter.find_by_topic_path("ai/history")
    assert retrieved.topic_path == entry.topic_path
    assert retrieved.title == entry.title
```

## Step 5: Shared Kernel Creation (Week 5)

### Goal: Extract common utilities and cross-cutting concerns

#### Implementation Plan

**5A: Create Pure Utilities**
```python
# shared/utilities/text_processor.py
class TextProcessor:
    @staticmethod
    def chunk_text(text: str, chunk_size: int = 1000) -> List[str]:
        """Split text into chunks of specified size."""
        return [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]

    @staticmethod
    def calculate_similarity(embedding1: List[float], embedding2: List[float]) -> float:
        """Calculate cosine similarity between embeddings."""
        import numpy as np
        vec1 = np.array(embedding1)
        vec2 = np.array(embedding2)
        return np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))
```

**5B: Create Cross-Cutting Concerns**
```python
# shared/kernel/logging.py
class StructuredLogger:
    def __init__(self, context: str):
        self.context = context

    def info(self, message: str, **kwargs):
        """Log info with structured context."""
        log_data = {
            "level": "INFO",
            "context": self.context,
            "message": message,
            "timestamp": datetime.utcnow().isoformat(),
            **kwargs
        }
        print(json.dumps(log_data))  # Replace with proper logging
```

## Migration Validation Strategy

### Pre-Migration Testing
```python
def test_baseline_behavior():
    """Establish baseline behavior before migration."""
    # Run complete system with known inputs
    result = main('artificial intelligence', ['history'], 'master')

    # Capture all outputs and state changes
    baseline = {
        'core_entries_count': len(result.get('core_layer', {}).get('entries', {})),
        'dynamic_entries_count': len(result.get('dynamic_layer', [])),
        'sources_count': len(result.get('metadata_layer', {}).get('sources_catalog', {})),
        'execution_time': time.time() - start_time
    }

    return baseline
```

### Post-Migration Validation
```python
def test_migration_equivalence(baseline):
    """Verify migrated system produces identical results."""
    # Run migrated system with same inputs
    result = migrated_main('artificial intelligence', ['history'], 'master')

    # Compare all outputs
    assert len(result.get('core_layer', {}).get('entries', {})) == baseline['core_entries_count']
    assert len(result.get('dynamic_layer', [])) == baseline['dynamic_entries_count']
    assert len(result.get('metadata_layer', {}).get('sources_catalog', {})) == baseline['sources_count']

    # Verify execution time is within acceptable range
    assert abs(result['execution_time'] - baseline['execution_time']) < 0.1  # 100ms tolerance
```

### Performance Monitoring
```python
def monitor_performance_during_migration():
    """Monitor performance throughout migration."""
    metrics = []

    while migration_in_progress:
        start_time = time.time()

        # Run performance test
        result = run_performance_test()

        end_time = time.time()

        metrics.append({
            'timestamp': datetime.utcnow(),
            'execution_time': end_time - start_time,
            'memory_usage': result['memory_usage'],
            'migration_step': current_migration_step
        })

    return metrics
```

## Rollback Strategy

### Feature Flags
```python
# config/features.py
class FeatureFlags:
    USE_NEW_INFRASTRUCTURE = os.environ.get("USE_NEW_INFRASTRUCTURE", "false").lower() == "true"
    USE_NEW_DOMAIN_LAYER = os.environ.get("USE_NEW_DOMAIN_LAYER", "false").lower() == "true"
    USE_NEW_APPLICATION_LAYER = os.environ.get("USE_NEW_APPLICATION_LAYER", "false").lower() == "true"
```

### Gradual Rollout
```python
# adapters/compatibility_layer.py
class CompatibilityLayer:
    def __init__(self, old_system, new_system):
        self.old_system = old_system
        self.new_system = new_system

    def execute_with_fallback(self, request):
        """Execute with new system, fallback to old on failure."""
        try:
            if FeatureFlags.USE_NEW_SYSTEM:
                return self.new_system.execute(request)
            else:
                return self.old_system.execute(request)
        except Exception as e:
            logger.error(f"New system failed, falling back to old: {e}")
            return self.old_system.execute(request)
```

## Success Metrics

### Functional Equivalence
- [ ] All CLI commands produce identical output
- [ ] All flows execute with same results
- [ ] Error handling maintains same behavior
- [ ] Performance within 10% of baseline

### Code Quality
- [ ] Cyclomatic complexity < 10 per module
- [ ] Test coverage > 90%
- [ ] Zero circular dependencies
- [ ] SOLID principles compliance

### Architecture
- [ ] Clean dependency flow (infrastructure → domain → application → adapters)
- [ ] Single responsibility per module
- [ ] Interface segregation maintained
- [ ] Dependency inversion principle followed

---

*This detailed refactoring plan ensures safe, incremental modernization with zero functional impact.*
