import unittest

from dynamic_kb.constants import SharedKey
from dynamic_kb.flows import (
    create_initial_research_flow,
    create_query_handling_flow,
)
from dynamic_kb.shared_state import create_shared_state


class FlowIntegrationTests(unittest.TestCase):
    def test_initial_flow_bootstraps_core_entries(self) -> None:
        shared = create_shared_state("renewable energy", ["overview"])
        flow = create_initial_research_flow()
        flow.run(shared)
        self.assertGreater(len(shared[SharedKey.CORE.value]["entries"]), 0)

    def test_query_flow_logs_answer(self) -> None:
        shared = create_shared_state("renewable energy", ["overview"])
        create_initial_research_flow().run(shared)
        shared[SharedKey.QUERY_SESSION.value]["question"] = "What is renewable energy?"
        query_flow = create_query_handling_flow()
        query_flow.run(shared)
        history = shared[SharedKey.METADATA.value]["change_history"]
        self.assertTrue(any(entry.get("action") == "answer_logged" for entry in history))


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
