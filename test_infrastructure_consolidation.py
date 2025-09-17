#!/usr/bin/env python3
"""Test script to verify infrastructure consolidation."""

from src.dynamic_kb.infrastructure import (
    # New unified interfaces
    LLMService, SearchService, ContentService, StorageService,
    # Backward compatibility
    get_llm_client, get_search_client, get_content_client, get_storage_client,
    # Container
    get_infrastructure_container,
)

def test_unified_interfaces():
    """Test that unified interfaces work correctly."""
    print("Testing unified infrastructure interfaces...")

    # Test new container interface
    container = get_infrastructure_container()

    llm_service = container.llm_service
    search_service = container.search_service
    content_service = container.content_service
    storage_service = container.storage_service

    assert isinstance(llm_service, LLMService)
    assert isinstance(search_service, SearchService)
    assert isinstance(content_service, ContentService)
    assert isinstance(storage_service, StorageService)

    print("✓ Container services work correctly")

    # Test backward compatibility functions
    llm_client = get_llm_client()
    search_client = get_search_client()
    content_client = get_content_client()
    storage_client = get_storage_client()

    # Test that backward compatibility functions return adapters
    assert hasattr(llm_client, 'call')
    assert hasattr(search_client, 'search')
    assert hasattr(content_client, 'fetch')
    assert hasattr(storage_client, 'store')

    print("✓ Backward compatibility functions work correctly")

    # Test LLM functionality
    response = llm_client.call("Test prompt")
    assert "[mock-llm]" in response
    assert "Test prompt" in response

    print("✓ LLM service works correctly")

    # Test search functionality
    results = search_client.search("test query")
    assert isinstance(results, list)
    assert len(results) > 0

    print("✓ Search service works correctly")

    # Test storage functionality
    storage_client.store("test_key", "test_value")
    retrieved = storage_client.retrieve("test_key")
    assert retrieved == "test_value"

    print("✓ Storage service works correctly")

    print("\n🎉 All infrastructure consolidation tests passed!")

if __name__ == "__main__":
    test_unified_interfaces()
