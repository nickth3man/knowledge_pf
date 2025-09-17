"""External service implementations for the Dynamic Knowledge Base system."""
from .embedding.deterministic import DeterministicEmbeddingService
from .llm.fallback import FallbackLLMService
from .llm.openai import OpenAILLMService
from .search.web_search import WebSearchService
from .storage.in_memory import InMemoryStorageService
from ..config.settings import should_use_live_llm, get_openai_api_key, settings
from ..domain import SharedState
from ..interfaces.embedding import EmbeddingService
from ..interfaces.llm import LLMService
from ..interfaces.search import SearchService
from ..interfaces.storage import StorageService


def get_llm_service() -> LLMService:
    """Get the appropriate LLM service based on configuration."""
    if should_use_live_llm():
        return OpenAILLMService(
            api_key=get_openai_api_key(),
            model=settings.openai_model
        )
    return FallbackLLMService()


def get_search_service() -> SearchService:
    """Get the search service."""
    return WebSearchService()


def get_storage_service(shared_state: SharedState) -> StorageService:
    """Get the storage service for the given shared state."""
    return InMemoryStorageService(shared_state)


def get_embedding_service() -> EmbeddingService:
    """Get the embedding service."""
    return DeterministicEmbeddingService()


__all__ = [
    "get_llm_service",
    "get_search_service",
    "get_storage_service",
    "get_embedding_service",
    "FallbackLLMService",
    "OpenAILLMService",
    "WebSearchService",
    "InMemoryStorageService",
    "DeterministicEmbeddingService",
]
