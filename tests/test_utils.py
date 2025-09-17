import os
import unittest

from dynamic_kb.constants import KnowledgeLayer, SharedKey
from dynamic_kb.shared_state import create_shared_state
from dynamic_kb.utils.call_llm import call_llm
from dynamic_kb.utils.chunk_embed import chunk_and_embed
from dynamic_kb.utils.change_log import log_change
from dynamic_kb.utils.fetch_source import fetch_source_content
from dynamic_kb.utils.persist_entry import persist_entry
from dynamic_kb.utils.research import research_query
from dynamic_kb.utils.score_source import score_source
from dynamic_kb.utils.search_web import search_web
from dynamic_kb.utils.time import utc_now
from dynamic_kb.nodes.shared import (
    append_retrieved_chunk,
    planned_updates,
    pop_removal_queue,
    query_session,
    queue_verification,
    replace_planned_updates,
    reset_query_session,
    set_coverage_decision,
    set_query_answer,
    extend_removal_queue,
)


class UtilityTests(unittest.TestCase):
    def setUp(self) -> None:
        self.shared = create_shared_state(
            "test topic",
            coverage_goals=["overview"],
            credibility_threshold=0.6,
            update_interval_days=7,
        )

    def test_call_llm_fallback_contains_prompt(self) -> None:
        os.environ.pop("OPENAI_API_KEY", None)
        prompt = "Summarize solar energy adoption trends."
        response = call_llm(prompt)
        self.assertIn("mock-llm", response)
        self.assertIn("solar", response.lower())

    def test_search_and_fetch_pipeline(self) -> None:
        results = search_web("renewable energy policy", {"limit": "2"})
        self.assertGreater(len(results), 0)
        first = results[0]
        self.assertIn("url", first)
        doc = fetch_source_content(first)
        self.assertIn("text", doc)
        self.assertIn("metadata", doc)
        self.assertTrue(doc["text"])
        self.assertEqual(doc["metadata"]["url"], first["url"])

    def test_score_source_range(self) -> None:
        result = search_web("climate resilience", {})[0]
        doc = fetch_source_content(result)
        doc["metadata"]["published_at"] = result["published_at"]
        scored = score_source(doc)
        self.assertGreaterEqual(scored["score"], 0.0)
        self.assertLessEqual(scored["score"], 1.0)
        self.assertIn("length=", scored["rationale"])

    def test_chunk_and_embed_dimensions(self) -> None:
        descriptor = {
            "url": "https://example.org/test",
            "title": "Test Document",
            "keywords": ["analysis", "insights"],
        }
        doc = fetch_source_content(descriptor)
        chunks = chunk_and_embed(doc["text"], doc["metadata"], chunk_size=30)
        self.assertGreater(len(chunks), 0)
        for chunk in chunks:
            self.assertEqual(len(chunk["embedding"]), 3)

    def test_persist_entry_core_and_dynamic(self) -> None:
        identifier = persist_entry(
            self.shared,
            {
                "layer": KnowledgeLayer.CORE,
                "topic_path": "overview",
                "content": "Summary about overview",
                "citations": ["https://example.org/core"],
                "confidence": 0.9,
                "embedding": [0.1, 0.2, 0.3],
            },
        )
        self.assertEqual(identifier, "core:overview")
        self.assertIn("overview", self.shared[SharedKey.CORE.value]["entries"])

        dyn_id = persist_entry(
            self.shared,
            {
                "layer": KnowledgeLayer.DYNAMIC,
                "topic_path": "updates/1",
                "content": "Incremental update",
                "citations": ["https://example.org/delta"],
                "confidence": 0.6,
                "expiry": "2025-12-31",
            },
        )
        self.assertEqual(dyn_id, "dynamic:updates/1")
        self.assertGreater(len(self.shared[SharedKey.DYNAMIC.value]), 0)

    def test_log_change_appends_history(self) -> None:
        initial_length = len(self.shared[SharedKey.METADATA.value]["change_history"])
        log_change(self.shared, {"action": "update", "actor": "system"})
        self.assertEqual(
            len(self.shared[SharedKey.METADATA.value]["change_history"]),
            initial_length + 1,
        )

    def test_queue_verification_helper(self) -> None:
        item = queue_verification(
            self.shared,
            topic_path="overview",
            identifier="dynamic:overview",
            reason="manual_test",
            confidence=0.7,
            source="https://example.org/overview",
        )
        open_items = self.shared[SharedKey.VERIFICATION.value]["open_items"]
        self.assertIn(item, open_items)
        self.assertEqual(item["reason"], "manual_test")

    def test_query_session_helpers(self) -> None:
        session = query_session(self.shared)
        self.assertEqual(session["question"], "")
        self.assertEqual(session["retrieved_chunks"], [])

        append_retrieved_chunk(
            self.shared,
            {
                "chunk_text": "Example chunk",
                "embedding": [0.1, 0.2, 0.3],
                "metadata": {"url": "https://example.org"},
                "score": 0.5,
            },
        )
        set_query_answer(self.shared, "Answer text")
        set_coverage_decision(self.shared, "complete")

        session_after = query_session(self.shared)
        self.assertEqual(session_after["coverage_decision"], "complete")
        self.assertEqual(session_after["answer"], "Answer text")
        self.assertEqual(len(session_after["retrieved_chunks"]), 1)

        cleared = reset_query_session(self.shared)
        self.assertEqual(cleared["retrieved_chunks"], [])
        self.assertEqual(cleared["answer"], "")

    def test_planned_updates_helpers(self) -> None:
        replace_planned_updates(self.shared, [{"topic_path": "alpha"}])
        updates = planned_updates(self.shared)
        self.assertEqual(len(updates), 1)
        self.assertEqual(updates[0]["topic_path"], "alpha")

        replace_planned_updates(self.shared, [])
        self.assertEqual(planned_updates(self.shared), [])

    def test_removal_queue_helpers(self) -> None:
        extend_removal_queue(self.shared, [{"topic_path": "alpha"}])
        extend_removal_queue(self.shared, [{"topic_path": "beta"}])
        removals = pop_removal_queue(self.shared)
        self.assertEqual(len(removals), 2)
        self.assertEqual(pop_removal_queue(self.shared), [])

    def test_research_query_pipeline(self) -> None:
        results = research_query("renewable energy policy", limit=2)
        self.assertEqual(len(results), 2)
        first = results[0]
        self.assertIn("descriptor", first)
        self.assertIn("document", first)
        self.assertIn("score", first)
        self.assertIn("rationale", first)
        self.assertIn("published_at", first["document"]["metadata"])

    def test_utc_now_format(self) -> None:
        timestamp = utc_now()
        self.assertTrue(timestamp.endswith("Z"))
        self.assertEqual(len(timestamp.split("T")), 2)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
