"""Detailed node behavior tests for all node types."""

import unittest
from unittest.mock import Mock, patch, MagicMock
from typing import Dict, Any, List

from dynamic_kb.constants import SharedKey, FlowAction, KnowledgeLayer
from dynamic_kb.shared_state import create_shared_state
from dynamic_kb.nodes.discovery import (
    DiscoverSourcesNode, SourceIngestNode, SourceCredibilityNode
)
from dynamic_kb.nodes.synthesis import SynthesizeCoreNode, CorePersistenceNode
from dynamic_kb.nodes.gap import GapAnalysisNode
from dynamic_kb.nodes.query import QueryRetrievalNode, CoverageDecisionNode
from dynamic_kb.domain import SourceDescriptor, SourceBundle


class TestDiscoveryNodes(unittest.TestCase):
    """Test discovery-related nodes."""

    def setUp(self):
        self.shared = create_shared_state("test topic", ["goal1", "goal2"])

    def test_discover_sources_node_search_intents(self):
        """Test DiscoverSourcesNode generates correct search intents."""
        node = DiscoverSourcesNode()

        prep_result = node.prep(self.shared)

        # Should generate intents for topic + each goal
        expected_intents = ["test topic", "test topic goal1", "test topic goal2"]
        self.assertEqual(list(prep_result), expected_intents)

    @patch('dynamic_kb.utils.search_web.search_web')
    def test_discover_sources_node_processes_results(self, mock_search):
        """Test DiscoverSourcesNode processes search results correctly."""
        node = DiscoverSourcesNode()

        mock_search.return_value = [
            {"url": "https://example1.com", "title": "Title 1", "snippet": "Snippet 1"},
            {"url": "https://example2.com", "title": "Title 2", "snippet": "Snippet 2"},
        ]

        intents = ["intent1", "intent2"]
        exec_result = node.exec(intents[0])  # Test single intent processing

        self.assertEqual(len(exec_result), 2)
        self.assertEqual(exec_result[0]["url"], "https://example1.com")

    @patch('dynamic_kb.utils.search_web.search_web')
    def test_discover_sources_node_deduplicates_urls(self, mock_search):
        """Test DiscoverSourcesNode deduplicates URLs across intents."""
        node = DiscoverSourcesNode()

        # Mock search to return duplicate URLs
        mock_search.return_value = [
            {"url": "https://duplicate.com", "title": "Title 1", "snippet": "Snippet 1"},
            {"url": "https://unique.com", "title": "Title 2", "snippet": "Snippet 2"},
        ]

        intents = ["intent1", "intent2"]
        exec_results = [node.exec(intent) for intent in intents]

        # Run post processing
        node.post(self.shared, intents, exec_results)

        cycle_state = self.shared[SharedKey.CYCLE_STATE.value]
        candidates = cycle_state["candidate_sources"]

        # Should have deduplicated the duplicate URL
        urls = [c["url"] for c in candidates]
        self.assertEqual(len(urls), len(set(urls)))  # No duplicates

    def test_source_ingest_node_empty_content_filtering(self):
        """Test SourceIngestNode filters out empty content."""
        node = SourceIngestNode()

        # Setup sources with mixed content
        sources = [
            {"url": "https://good.com", "title": "Good Source"},
            {"url": "https://empty.com", "title": "Empty Source"},
        ]

        cycle_state = self.shared[SharedKey.CYCLE_STATE.value]
        cycle_state["candidate_sources"] = sources

        with patch('dynamic_kb.utils.fetch_source.fetch_source_content') as mock_fetch:
            mock_fetch.side_effect = [
                {"text": "Good content", "metadata": {"url": "https://good.com"}},
                {"text": "", "metadata": {"url": "https://empty.com"}},  # Empty content
            ]

            node.run(self.shared)

        vetted_sources = cycle_state["vetted_sources"]
        self.assertEqual(len(vetted_sources), 1)  # Only good content kept
        self.assertEqual(vetted_sources[0]["descriptor"]["url"], "https://good.com")

    def test_source_credibility_node_threshold_filtering(self):
        """Test SourceCredibilityNode filters by credibility threshold."""
        node = SourceCredibilityNode()

        # Setup sources
        cycle_state = self.shared[SharedKey.CYCLE_STATE.value]
        cycle_state["vetted_sources"] = [
            {
                "descriptor": {"url": "https://high.com", "title": "High Credibility"},
                "document": {"text": "High quality content", "metadata": {}}
            },
            {
                "descriptor": {"url": "https://low.com", "title": "Low Credibility"},
                "document": {"text": "Low quality content", "metadata": {}}
            }
        ]

        with patch('dynamic_kb.utils.score_source.score_source') as mock_score:
            mock_score.side_effect = [
                {"score": 0.8, "rationale": "High credibility"},  # Above threshold
                {"score": 0.2, "rationale": "Low credibility"},   # Below threshold
            ]

            node.run(self.shared)

        # Should keep only high credibility source
        vetted_sources = cycle_state["vetted_sources"]
        self.assertEqual(len(vetted_sources), 1)
        self.assertEqual(vetted_sources[0]["descriptor"]["url"], "https://high.com")
        self.assertEqual(vetted_sources[0]["score"], 0.8)


class TestSynthesisNodes(unittest.TestCase):
    """Test synthesis-related nodes."""

    def setUp(self):
        self.shared = create_shared_state("test topic", [])

    @patch('dynamic_kb.utils.call_llm.call_llm')
    @patch('dynamic_kb.utils.chunk_embed.chunk_and_embed')
    def test_synthesize_core_node_processing(self, mock_chunk_embed, mock_call_llm):
        """Test SynthesizeCoreNode processes sources into entries."""
        node = SynthesizeCoreNode()

        # Setup sources
        cycle_state = self.shared[SharedKey.CYCLE_STATE.value]
        cycle_state["vetted_sources"] = [
            {
                "descriptor": {"url": "https://example.com", "title": "Test Source"},
                "document": {
                    "text": "Test content about topic",
                    "metadata": {"retrieved_at": "2024-01-15T10:00:00Z"}
                },
                "score": 0.8
            }
        ]

        mock_call_llm.return_value = "Summary of test content"
        mock_chunk_embed.return_value = [
            {
                "chunk_text": "chunk1",
                "embedding": [0.1, 0.2, 0.3],
                "metadata": {},
                "score": 0.9
            }
        ]

        node.run(self.shared)

        # Verify core entries were created
        core_layer = self.shared[SharedKey.CORE.value]
        self.assertGreater(len(core_layer["entries"]), 0)

        # Verify embeddings were created
        self.assertGreater(len(core_layer["embeddings_index"]), 0)

    def test_core_persistence_node_updates_planned(self):
        """Test CorePersistenceNode processes planned updates."""
        node = CorePersistenceNode()

        # Setup planned updates
        cycle_state = self.shared[SharedKey.CYCLE_STATE.value]
        cycle_state["planned_updates"] = [
            {
                "layer": KnowledgeLayer.CORE,
                "topic_path": "test_entry",
                "content": "Test content",
                "citations": ["https://example.com"],
                "confidence": 0.8,
                "embedding": [0.1, 0.2, 0.3],
                "last_reviewed": "2024-01-15T10:00:00Z"
            }
        ]

        node.run(self.shared)

        # Verify planned updates were cleared
        self.assertEqual(len(cycle_state["planned_updates"]), 0)

        # Verify core entries were created
        core_layer = self.shared[SharedKey.CORE.value]
        self.assertIn("test_entry", core_layer["entries"])


class TestGapAnalysisNodes(unittest.TestCase):
    """Test gap analysis related nodes."""

    def setUp(self):
        self.shared = create_shared_state("test topic", [])

    @patch('dynamic_kb.utils.call_llm.call_llm')
    def test_gap_analysis_node_detects_gaps(self, mock_call_llm):
        """Test GapAnalysisNode detects knowledge gaps."""
        node = GapAnalysisNode()

        # Setup existing core entries
        core_layer = self.shared[SharedKey.CORE.value]
        core_layer["entries"]["existing"] = {
            "summary": "Existing knowledge",
            "citations": ["https://old.com"],
            "last_reviewed": "2024-01-01T00:00:00Z",
            "confidence": 0.7
        }

        mock_call_llm.return_value = "Missing coverage on recent developments"

        action = node.run(self.shared)

        # Should indicate needs research
        self.assertEqual(action, FlowAction.NEEDS_RESEARCH)

    @patch('dynamic_kb.utils.call_llm.call_llm')
    def test_gap_analysis_node_no_gaps_found(self, mock_call_llm):
        """Test GapAnalysisNode when no gaps are found."""
        node = GapAnalysisNode()

        # Setup comprehensive coverage
        core_layer = self.shared[SharedKey.CORE.value]
        core_layer["entries"]["comprehensive"] = {
            "summary": "Complete coverage of all aspects",
            "citations": ["https://recent.com"],
            "last_reviewed": "2024-01-25T00:00:00Z",
            "confidence": 0.9
        }

        mock_call_llm.return_value = "Coverage is complete and up-to-date"

        action = node.run(self.shared)

        # Should indicate up to date
        self.assertEqual(action, FlowAction.UP_TO_DATE)


class TestQueryNodes(unittest.TestCase):
    """Test query-related nodes."""

    def setUp(self):
        self.shared = create_shared_state("test topic", [])

    def test_query_retrieval_node_embedding_lookup(self):
        """Test QueryRetrievalNode performs embedding-based retrieval."""
        node = QueryRetrievalNode()

        # Setup core entries with embeddings
        core_layer = self.shared[SharedKey.CORE.value]
        core_layer["entries"]["relevant_entry"] = {
            "summary": "Relevant content",
            "citations": ["https://example.com"],
            "last_reviewed": "2024-01-15T00:00:00Z",
            "confidence": 0.8
        }
        core_layer["embeddings_index"]["relevant_entry"] = [0.1, 0.2, 0.3]

        # Setup question
        query_session = self.shared[SharedKey.QUERY_SESSION.value]
        query_session["question"] = "What is relevant content?"

        with patch('dynamic_kb.utils.chunk_embed.chunk_and_embed') as mock_chunk:
            mock_chunk.return_value = [
                {
                    "chunk_text": "relevant chunk",
                    "embedding": [0.1, 0.2, 0.3],  # Similar to stored embedding
                    "metadata": {},
                    "score": 0.9
                }
            ]

            node.run(self.shared)

        # Verify chunks were retrieved
        retrieved_chunks = query_session["retrieved_chunks"]
        self.assertGreater(len(retrieved_chunks), 0)

    @patch('dynamic_kb.utils.call_llm.call_llm')
    def test_coverage_decision_node_complete_coverage(self, mock_call_llm):
        """Test CoverageDecisionNode when coverage is complete."""
        node = CoverageDecisionNode()

        # Setup retrieved chunks
        query_session = self.shared[SharedKey.QUERY_SESSION.value]
        query_session["retrieved_chunks"] = [
            {
                "chunk_text": "Comprehensive information",
                "embedding": [0.1, 0.2, 0.3],
                "metadata": {},
                "score": 0.9
            }
        ]
        query_session["question"] = "Test question"

        mock_call_llm.return_value = "Coverage is complete"

        action = node.run(self.shared)

        # Should return complete
        self.assertEqual(action, FlowAction.COMPLETE)
        self.assertEqual(query_session["coverage_decision"], "complete")

    @patch('dynamic_kb.utils.call_llm.call_llm')
    def test_coverage_decision_node_needs_research(self, mock_call_llm):
        """Test CoverageDecisionNode when additional research is needed."""
        node = CoverageDecisionNode()

        # Setup minimal retrieved chunks
        query_session = self.shared[SharedKey.QUERY_SESSION.value]
        query_session["retrieved_chunks"] = [
            {
                "chunk_text": "Limited information",
                "embedding": [0.1, 0.2, 0.3],
                "metadata": {},
                "score": 0.5
            }
        ]
        query_session["question"] = "Complex question requiring more research"

        mock_call_llm.return_value = "Coverage is insufficient, needs research"

        action = node.run(self.shared)

        # Should return needs research
        self.assertEqual(action, FlowAction.NEEDS_RESEARCH)
        self.assertEqual(query_session["coverage_decision"], "needs_research")


class TestNodeErrorHandling(unittest.TestCase):
    """Test node error handling and resilience."""

    def setUp(self):
        self.shared = create_shared_state("error test", [])

    def test_discovery_node_handles_search_failure(self):
        """Test DiscoverSourcesNode handles search failures gracefully."""
        node = DiscoverSourcesNode()

        with patch('dynamic_kb.utils.search_web.search_web') as mock_search:
            mock_search.side_effect = Exception("Search API failure")

            # Should handle error and return empty results
            intents = ["failing intent"]
            result = node.exec(intents[0])

            # Should return empty list on failure
            self.assertEqual(result, [])

    def test_ingest_node_handles_fetch_failure(self):
        """Test SourceIngestNode handles fetch failures gracefully."""
        node = SourceIngestNode()

        # Setup source
        cycle_state = self.shared[SharedKey.CYCLE_STATE.value]
        cycle_state["candidate_sources"] = [
            {"url": "https://failing.com", "title": "Failing Source"}
        ]

        with patch('dynamic_kb.utils.fetch_source.fetch_source_content') as mock_fetch:
            mock_fetch.side_effect = Exception("Fetch failure")

            action = node.run(self.shared)

            # Should still complete successfully
            self.assertEqual(action, FlowAction.DEFAULT)

            # Should have empty vetted sources
            self.assertEqual(len(cycle_state["vetted_sources"]), 0)

    def test_credibility_node_handles_scoring_failure(self):
        """Test SourceCredibilityNode handles scoring failures gracefully."""
        node = SourceCredibilityNode()

        # Setup source
        cycle_state = self.shared[SharedKey.CYCLE_STATE.value]
        cycle_state["vetted_sources"] = [
            {
                "descriptor": {"url": "https://example.com", "title": "Test"},
                "document": {"text": "Test content", "metadata": {}}
            }
        ]

        with patch('dynamic_kb.utils.score_source.score_source') as mock_score:
            mock_score.side_effect = Exception("Scoring failure")

            # Should handle error gracefully
            with self.assertRaises(Exception):
                node.run(self.shared)


class TestNodeIntegration(unittest.TestCase):
    """Test node integration and data flow."""

    def setUp(self):
        self.shared = create_shared_state("integration test", [])

    def test_discovery_to_ingest_data_flow(self):
        """Test data flows correctly from discovery to ingest."""
        # Setup discovery results
        cycle_state = self.shared[SharedKey.CYCLE_STATE.value]
        cycle_state["candidate_sources"] = [
            {"url": "https://example.com", "title": "Test Source"}
        ]

        # Run ingest node
        ingest_node = SourceIngestNode()

        with patch('dynamic_kb.utils.fetch_source.fetch_source_content') as mock_fetch:
            mock_fetch.return_value = {
                "text": "Fetched content",
                "metadata": {"url": "https://example.com"}
            }

            ingest_node.run(self.shared)

        # Verify data was transformed correctly
        vetted_sources = cycle_state["vetted_sources"]
        self.assertEqual(len(vetted_sources), 1)

        bundle = vetted_sources[0]
        self.assertIn("descriptor", bundle)
        self.assertIn("document", bundle)
        self.assertEqual(bundle["descriptor"]["url"], "https://example.com")
        self.assertEqual(bundle["document"]["text"], "Fetched content")

    def test_ingest_to_credibility_data_flow(self):
        """Test data flows correctly from ingest to credibility."""
        # Setup vetted sources
        cycle_state = self.shared[SharedKey.CYCLE_STATE.value]
        cycle_state["vetted_sources"] = [
            {
                "descriptor": {"url": "https://example.com", "title": "Test"},
                "document": {"text": "Test content", "metadata": {}}
            }
        ]

        # Run credibility node
        credibility_node = SourceCredibilityNode()

        with patch('dynamic_kb.utils.score_source.score_source') as mock_score:
            mock_score.return_value = {"score": 0.8, "rationale": "Good score"}

            credibility_node.run(self.shared)

        # Verify credibility data was added
        vetted_sources = cycle_state["vetted_sources"]
        self.assertEqual(len(vetted_sources), 1)

        bundle = vetted_sources[0]
        self.assertIn("score", bundle)
        self.assertEqual(bundle["score"], 0.8)


if __name__ == "__main__":
    unittest.main()
