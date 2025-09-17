"""Infrastructure adapters - backward compatibility layer."""

from .content_adapter import (
    ContentAdapter,
    create_content_adapter,
    get_content_client,
    create_web_content_client,
)
from .llm_adapter import (
    LLMAdapter,
    create_llm_adapter,
    get_llm_client,
    create_fallback_client,
    create_openai_client,
)
from .search_adapter import (
    SearchAdapter,
    create_search_adapter,
    get_search_client,
    create_web_search_client,
)
from .storage_adapter import (
    StorageAdapter,
    create_storage_adapter,
    get_storage_client,
    create_in_memory_client,
)

__all__ = [
    # Content adapters
    "ContentAdapter",
    "create_content_adapter",
    "get_content_client",
    "create_web_content_client",

    # LLM adapters
    "LLMAdapter",
    "create_llm_adapter",
    "get_llm_client",
    "create_fallback_client",
    "create_openai_client",

    # Search adapters
    "SearchAdapter",
    "create_search_adapter",
    "get_search_client",
    "create_web_search_client",

    # Storage adapters
    "StorageAdapter",
    "create_storage_adapter",
    "get_storage_client",
    "create_in_memory_client",
]
