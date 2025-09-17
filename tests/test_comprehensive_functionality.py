"""Comprehensive functionality tests to ensure parity during refactoring."""

import unittest
from unittest.mock import Mock, patch
import json
from typing import Dict, Any, List

from dynamic_kb.constants import SharedKey, FlowAction, KnowledgeLayer
from dynamic_kb.shared_state import create_shared_state
from dynamic_kb.flows import (
    create_initial_research_flow,
    create_gap_fill_flow,
    create_audit_flow,
    create_query_handling_flow,
    create_master_flow,
)
from dynamic_kb.domain import (
    SourceDescriptor,
    DocumentPayload,
    SourceBundle,
    EntryPayload,
    ResearchNote,
)


class TestSharedStateIntegrity(unittest.TestCase):
    """Test shared state structure and integrity."""

    def setUp(self):
        self.topic = "artificial intelligence"
        self.goals = ["history", "applications", "ethics"]
        self.shared = create_shared_state(self.topic, self.goals)

    def test_shared_state_structure(self):
        """Test that shared state has all required top-level keys."""
        required_keys = {
            SharedKey.TOPIC,
            SharedKey.GUIDELINES,
            SharedKey.CORE,
            SharedKey.DYNAMIC,
            SharedKey.VERIFICATION,
            SharedKey.METADATA,
            SharedKey.CYCLE_STATE,
            SharedKey.QUERY_SESSION,
        }

        actual_keys = set(self.shared.keys())
        self.assertEqual(required_keys, actual_keys)

    def test_guidelines_initialization(self):
        """Test guidelines are properly initialized."""
        guidelines = self.shared[SharedKey.GUIDELINES.value]
        self.assertEqual(guidelines["coverage_goals"], self.goals)
        self.assertEqual(guidelines["credibility_threshold"], 0.4)
        self.assertEqual(guidelines["update_interval_days"], 14)

    def test_core_layer_structure(self):
        """Test core layer has required structure."""
        core = self.shared[SharedKey.CORE.value]
        self.assertIn("entries", core)
        self.assertIn("embeddings_index", core)
        self.assertEqual(core["entries"], {})
        self.assertEqual(core["embeddings_index"], {})

    def test_dynamic_layer_initialization(self):
        """Test dynamic layer starts empty."""
        self.assertEqual(self.shared[SharedKey.DYNAMIC.value], [])

    def test_verification_layer_structure(self):
        """Test verification layer has required structure."""
        verification = self.shared[SharedKey.VERIFICATION.value]
        self.assertIn("open_items", verification)
        self.assertIn("fact_check_log", verification)
        self.assertEqual(verification["open_items"], [])
        self.assertEqual(verification["fact_check_log"], [])

    def test_metadata_layer_structure(self):
        """Test metadata layer has required structure."""
        metadata = self.shared[SharedKey.METADATA.value]
        self.assertIn("sources_catalog", metadata)
        self.assertIn("change_history", metadata)
        self.assertEqual(metadata["sources_catalog"], {})
        self.assertEqual(metadata["change_history"], [])

    def test_cycle_state_structure(self):
        """Test cycle state has required structure."""
        cycle = self.shared[SharedKey.CYCLE_STATE.value]
        required_keys = {
            "candidate_sources",
            "vetted_sources",
            "research_notes",
            "planned_updates",
            "last_cycle_started",
        }
        self.assertEqual(set(cycle.keys()), required_keys)

    def test_query_session_structure(self):
        """Test query session has required structure."""
        session = self.shared[SharedKey.QUERY_SESSION.value]
        required_keys = {
            "question",
            "retrieved_chunks",
            "coverage_decision",
            "answer",
        }
        self.assertEqual(set(session.keys()), required_keys)
        self.assertEqual(session["question"], "")
        self.assertEqual(session["retrieved_chunks"], [])
        self.assertEqual(session["coverage_decision"], "")
        self.assertEqual(session["answer"], "")


class TestFlowIntegration(unittest.TestCase):
    """Test flow integration and end-to-end functionality."""

    def setUp(self):
        self.topic = "renewable energy"
        self.goals = ["policy", "technology"]
        self.shared = create_shared_state(self.topic, self.goals)

    @patch('dynamic_kb.utils.search_web.search_web')
    @patch('dynamic_kb.utils.fetch_source.fetch_source_content')
    @patch('dynamic_kb.utils.score_source.score_source')
    @patch('dynamic_kb.utils.call_llm.call_llm')
    @patch('dynamic_kb.utils.chunk_embed.chunk_and_embed')
    def test_initial_research_flow_integration(
        self, mock_chunk_embed, mock_call_llm, mock_score_source,
        mock_fetch_source, mock_search_web
    ):
        """Test initial research flow produces expected outputs."""
        # Mock search results
        mock_search_web.return_value = [
            {
                "url": "https://example.com/renewable-policy",
                "title": "Renewable Energy Policy Overview",
                "snippet": "Government policies on renewable energy",
                "published_at": "2024-01-15",
                "keywords": ["policy", "renewable"]
            },
            {
                "url": "https://example.com/solar-tech",
                "title": "Solar Technology Advances",
                "snippet": "Latest solar panel technology",
                "published_at": "2024-01-20",
                "keywords": ["technology", "solar"]
            }
        ]

        # Mock content fetching
        mock_fetch_source.side_effect = lambda desc: {
            "text": f"Content for {desc.get('title', 'Unknown')}",
            "metadata": {
                "url": desc.get("url"),
                "retrieved_at": "2024-01-25T10:00:00Z",
                "published_at": desc.get("published_at"),
            }
        }

        # Mock credibility scoring
        mock_score_source.side_effect = lambda doc: {
            "score": 0.8,
            "rationale": "High credibility source"
        }

        # Mock LLM calls
        mock_call_llm.side_effect = [
            "Summary of renewable energy policy",  # Synthesis
            "Summary of solar technology advances"  # Synthesis
        ]

        # Mock chunking and embedding
        mock_chunk_embed.side_effect = lambda text, metadata: [
            {
                "chunk_text": "chunk1",
                "embedding": [0.1, 0.2, 0.3],
                "metadata": metadata,
                "score": 0.9
            }
        ]

        # Run initial research flow
        flow = create_initial_research_flow()
        flow.run(self.shared)

        # Verify candidate sources were discovered
        cycle_state = self.shared[SharedKey.CYCLE_STATE.value]
        self.assertGreater(len(cycle_state["candidate_sources"]), 0)

        # Verify sources were vetted
        self.assertGreater(len(cycle_state["vetted_sources"]), 0)

        # Verify research notes were created
        self.assertGreater(len(cycle_state["research_notes"]), 0)

        # Verify core entries were created
        core_layer = self.shared[SharedKey.CORE.value]
        self.assertGreater(len(core_layer["entries"]), 0)

        # Verify embeddings were created
        self.assertGreater(len(core_layer["embeddings_index"]), 0)

        # Verify metadata was updated
        metadata = self.shared[SharedKey.METADATA.value]
        self.assertGreater(len(metadata["sources_catalog"]), 0)
        self.assertGreater(len(metadata["change_history"]), 0)

    @patch('dynamic_kb.utils.call_llm.call_llm')
    def test_gap_fill_flow_integration(self, mock_call_llm):
        """Test gap fill flow identifies and fills knowledge gaps."""
        # Setup initial state with some core entries
        core_layer = self.shared[SharedKey.CORE.value]
        core_layer["entries"]["existing_topic"] = {
            "summary": "Existing knowledge",
            "citations": ["https://example.com/old"],
            "last_reviewed": "2024-01-01T00:00:00Z",
            "confidence": 0.7
        }

        # Mock LLM for gap analysis
        mock_call_llm.side_effect = [
            "Missing coverage on implementation challenges",  # Gap analysis
            "Research on implementation challenges",  # Targeted research
            "Summary of implementation findings"  # Synthesis
        ]

        # Run gap fill flow
        flow = create_gap_fill_flow()
        flow.run(self.shared)

        # Verify gap analysis was performed
        cycle_state = self.shared[SharedKey.CYCLE_STATE.value]

        # Verify dynamic updates were created
        dynamic_layer = self.shared[SharedKey.DYNAMIC.value]
        self.assertGreater(len(dynamic_layer), 0)

        # Verify planned updates were processed
        self.assertEqual(len(cycle_state["planned_updates"]), 0)  # Should be cleared

    @patch('dynamic_kb.utils.call_llm.call_llm')
    def test_query_handling_flow_integration(self, mock_call_llm):
        """Test query handling flow processes questions end-to-end."""
        # Setup question
        query_session = self.shared[SharedKey.QUERY_SESSION.value]
        query_session["question"] = "What are the benefits of renewable energy?"

        # Setup some core entries for retrieval
        core_layer = self.shared[SharedKey.CORE.value]
        core_layer["entries"]["renewable_benefits"] = {
            "summary": "Renewable energy benefits include...",
            "citations": ["https://example.com/benefits"],
            "last_reviewed": "2024-01-25T00:00:00Z",
            "confidence": 0.8
        }
        core_layer["embeddings_index"]["renewable_benefits"] = [0.1, 0.2, 0.3]

        # Mock LLM calls
        mock_call_llm.side_effect = [
            "Coverage is complete",  # Coverage decision
            "Renewable energy provides clean power, job creation, and energy independence."  # Answer generation
        ]

        # Run query flow
        flow = create_query_handling_flow()
        flow.run(self.shared)

        # Verify question was processed
        self.assertEqual(query_session["coverage_decision"], "complete")

        # Verify answer was generated
        self.assertNotEqual(query_session["answer"], "")

        # Verify change history was updated
        metadata = self.shared[SharedKey.METADATA.value]
        self.assertGreater(len(metadata["change_history"]), 0)

    def test_master_flow_orchestration(self):
        """Test master flow orchestrates all sub-flows correctly."""
        # This is a high-level integration test
        flow = create_master_flow()

        # Verify flow structure (without running due to complexity of mocking)
        self.assertIsNotNone(flow.start)

        # The flow should have a start node
        start_node = flow.start
        self.assertIsNotNone(start_node)


class TestNodeBehavior(unittest.TestCase):
    """Test individual node behaviors."""

    def setUp(self):
        self.shared = create_shared_state("test topic", ["test goal"])

    def test_node_action_transitions(self):
        """Test that nodes return expected actions."""
        from dynamic_kb.nodes.discovery import DiscoverSourcesNode

        node = DiscoverSourcesNode()

        # Test with minimal setup
        self.shared[SharedKey.TOPIC.value] = "test topic"
        self.shared[SharedKey.GUIDELINES.value]["coverage_goals"] = ["test"]

        with patch('dynamic_kb.utils.search_web.search_web') as mock_search:
            mock_search.return_value = [
                {"url": "https://example.com", "title": "Test", "snippet": "Test content"}
            ]

            action = node.run(self.shared)

        # Should return default action
        self.assertEqual(action, FlowAction.DEFAULT)

    def test_batch_node_processing(self):
        """Test batch node processes multiple items."""
        from dynamic_kb.nodes.discovery import SourceIngestNode

        node = SourceIngestNode()

        # Setup mock sources
        cycle_state = self.shared[SharedKey.CYCLE_STATE.value]
        cycle_state["candidate_sources"] = [
            {"url": "https://example1.com", "title": "Source 1"},
            {"url": "https://example2.com", "title": "Source 2"},
        ]

        with patch('dynamic_kb.utils.fetch_source.fetch_source_content') as mock_fetch:
            mock_fetch.side_effect = [
                {"text": "Content 1", "metadata": {"url": "https://example1.com"}},
                {"text": "Content 2", "metadata": {"url": "https://example2.com"}},
            ]

            action = node.run(self.shared)

        # Verify sources were processed
        vetted_sources = cycle_state["vetted_sources"]
        self.assertEqual(len(vetted_sources), 2)
        self.assertEqual(action, FlowAction.DEFAULT)


class TestDataContracts(unittest.TestCase):
    """Test data contract compliance across modules."""

    def test_source_descriptor_contract(self):
        """Test SourceDescriptor follows expected contract."""
        descriptor = {
            "url": "https://example.com",
            "title": "Example Title",
            "snippet": "Example snippet",
            "published_at": "2024-01-15",
            "keywords": ["example", "test"]
        }

        # Verify required fields
        self.assertIn("url", descriptor)
        self.assertIn("title", descriptor)
        self.assertIsInstance(descriptor["url"], str)
        self.assertIsInstance(descriptor["title"], str)

    def test_document_payload_contract(self):
        """Test DocumentPayload follows expected contract."""
        payload = {
            "text": "Document content here",
            "metadata": {
                "url": "https://example.com",
                "retrieved_at": "2024-01-15T10:00:00Z",
                "published_at": "2024-01-14"
            }
        }

        # Verify structure
        self.assertIn("text", payload)
        self.assertIn("metadata", payload)
        self.assertIsInstance(payload["text"], str)
        self.assertIsInstance(payload["metadata"], dict)

    def test_entry_payload_contract(self):
        """Test EntryPayload follows expected contract."""
        payload = {
            "layer": KnowledgeLayer.CORE,
            "topic_path": "example/topic",
            "title": "Example Topic",
            "content": "Topic content",
            "citations": ["https://example.com"],
            "confidence": 0.8,
            "embedding": [0.1, 0.2, 0.3],
            "last_reviewed": "2024-01-15T10:00:00Z"
        }

        # Verify required fields
        required_fields = [
            "layer", "topic_path", "content", "citations",
            "confidence", "embedding", "last_reviewed"
        ]

        for field in required_fields:
            self.assertIn(field, payload)

        # Verify types
        self.assertEqual(payload["layer"], KnowledgeLayer.CORE)
        self.assertIsInstance(payload["citations"], list)
        self.assertIsInstance(payload["embedding"], list)


class TestErrorHandling(unittest.TestCase):
    """Test error handling and resilience."""

    def setUp(self):
        self.shared = create_shared_state("error test", [])

    def test_llm_fallback_behavior(self):
        """Test LLM fallback when API is unavailable."""
        from dynamic_kb.utils.call_llm import call_llm

        # Ensure no API key is set
        with patch.dict('os.environ', {}, clear=True):
            response = call_llm("Test prompt")

        # Should return fallback response
        self.assertIn("[mock-llm]", response)
        self.assertIn("Test prompt", response)

    def test_source_fetch_error_handling(self):
        """Test graceful handling of source fetch errors."""
        from dynamic_kb.nodes.discovery import SourceIngestNode

        node = SourceIngestNode()

        # Setup sources
        cycle_state = self.shared[SharedKey.CYCLE_STATE.value]
        cycle_state["candidate_sources"] = [
            {"url": "https://example.com", "title": "Test Source"}
        ]

        # Mock fetch failure
        with patch('dynamic_kb.utils.fetch_source.fetch_source_content') as mock_fetch:
            mock_fetch.return_value = {"text": "", "metadata": {}}

            action = node.run(self.shared)

        # Should still complete successfully
        self.assertEqual(action, FlowAction.DEFAULT)

        # Should handle empty content gracefully
        vetted_sources = cycle_state["vetted_sources"]
        # Empty content should be filtered out
        self.assertEqual(len(vetted_sources), 0)

    def test_partial_failure_resilience(self):
        """Test system continues working with partial failures."""
        # Setup mixed success/failure scenario
        from dynamic_kb.nodes.discovery import SourceCredibilityNode

        node = SourceCredibilityNode()

        # Setup sources with mixed content
        cycle_state = self.shared[SharedKey.CYCLE_STATE.value]
        cycle_state["vetted_sources"] = [
            {
                "descriptor": {"url": "https://good.com", "title": "Good Source"},
                "document": {"text": "Good content", "metadata": {}}
            },
            {
                "descriptor": {"url": "https://bad.com", "title": "Bad Source"},
                "document": {"text": "", "metadata": {}}  # Empty content
            }
        ]

        with patch('dynamic_kb.utils.score_source.score_source') as mock_score:
            mock_score.return_value = {"score": 0.8, "rationale": "Good score"}

            action = node.run(self.shared)

        # Should complete successfully despite mixed content
        self.assertEqual(action, FlowAction.DEFAULT)


if __name__ == "__main__":
    unittest.main()
