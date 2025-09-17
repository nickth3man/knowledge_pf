"""Unified infrastructure layer - consolidating infrastructure and services."""

# Core protocols
from .core import (
    ContentService, BaseContentService, ContentClient, BaseContentClient,
    LLMService, BaseLLMService, LLMClient, BaseLLMClient,
    SearchService, BaseSearchService, SearchClient, BaseSearchClient,
    StorageService, BaseStorageService, StorageClient, BaseStorageClient,
)

# Providers (concrete implementations)
from .providers import (
    UnifiedFallbackLLMProvider, create_fallback_provider,
    UnifiedOpenAILLMProvider, create_openai_provider,
    # Backward compatibility
    FallbackLLMProvider, FallbackLLMService, create_fallback_client,
    OpenAILLMProvider, OpenAILLMService, create_openai_client,
)

# Adapters (backward compatibility layer)
from .adapters import (
    ContentAdapter, create_content_adapter, get_content_client, create_web_content_client,
    LLMAdapter, create_llm_adapter, get_llm_client, create_fallback_client, create_openai_client,
    SearchAdapter, create_search_adapter, get_search_client, create_web_search_client,
    StorageAdapter, create_storage_adapter, get_storage_client, create_in_memory_client,
)

# Container (dependency injection)
from .container import (
    InfrastructureContainer, DefaultInfrastructureContainer,
    get_infrastructure_container, set_infrastructure_container, reset_infrastructure_container,
    get_llm_service, get_search_service, get_content_service, get_storage_service,
)

__all__ = [
    # Core protocols
    "ContentService", "BaseContentService", "ContentClient", "BaseContentClient",
    "LLMService", "BaseLLMService", "LLMClient", "BaseLLMClient",
    "SearchService", "BaseSearchService", "SearchClient", "BaseSearchClient",
    "StorageService", "BaseStorageService", "StorageClient", "BaseStorageClient",

    # Providers
    "UnifiedFallbackLLMProvider", "create_fallback_provider",
    "UnifiedOpenAILLMProvider", "create_openai_provider",
    "FallbackLLMProvider", "FallbackLLMService", "create_fallback_client",
    "OpenAILLMProvider", "OpenAILLMService", "create_openai_client",

    # Adapters
    "ContentAdapter", "create_content_adapter", "get_content_client", "create_web_content_client",
    "LLMAdapter", "create_llm_adapter", "get_llm_client",
    "SearchAdapter", "create_search_adapter", "get_search_client", "create_web_search_client",
    "StorageAdapter", "create_storage_adapter", "get_storage_client", "create_in_memory_client",

    # Container
    "InfrastructureContainer", "DefaultInfrastructureContainer",
    "get_infrastructure_container", "set_infrastructure_container", "reset_infrastructure_container",
    "get_llm_service", "get_search_service", "get_content_service", "get_storage_service",
]