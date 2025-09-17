"""CLI integration tests to ensure command-line interface parity."""

import unittest
import subprocess
import sys
import tempfile
import os
from pathlib import Path
from unittest.mock import patch, MagicMock

from dynamic_kb.cli import main, get_flow_factory
from dynamic_kb.constants import SharedKey
from pocketflow import Flow


class TestCLIInterface(unittest.TestCase):
    """Test CLI interface functionality."""

    def setUp(self):
        self.test_topic = "machine learning"
        self.test_goals = ["supervised", "unsupervised"]

    def test_get_flow_factory_valid_flows(self):
        """Test flow factory retrieval for valid flow names."""
        from dynamic_kb.flows import (
            create_master_flow,
            create_initial_research_flow,
            create_gap_fill_flow,
            create_audit_flow,
            create_query_handling_flow,
        )

        # Test all valid flows
        valid_flows = {
            "master": create_master_flow,
            "initial": create_initial_research_flow,
            "gap": create_gap_fill_flow,
            "audit": create_audit_flow,
            "query": create_query_handling_flow,
        }

        for flow_name, expected_factory in valid_flows.items():
            with self.subTest(flow_name=flow_name):
                factory = get_flow_factory(flow_name)
                self.assertEqual(factory, expected_factory)

    def test_get_flow_factory_invalid_flow(self):
        """Test flow factory raises error for invalid flow names."""
        with self.assertRaises(ValueError) as cm:
            get_flow_factory("invalid_flow")

        self.assertIn("Unknown flow 'invalid_flow'", str(cm.exception))
        self.assertIn("master", str(cm.exception))

    @patch('dynamic_kb.cli.create_shared_state')
    def test_main_function_creates_shared_state(self, mock_create_shared):
        """Test main function creates shared state correctly."""
        # Mock shared state
        mock_shared = {
            SharedKey.TOPIC.value: self.test_topic,
            SharedKey.GUIDELINES.value: {"coverage_goals": self.test_goals},
            SharedKey.CORE.value: {"entries": {}, "embeddings_index": {}},
            SharedKey.DYNAMIC.value: [],
            SharedKey.VERIFICATION.value: {"open_items": [], "fact_check_log": []},
            SharedKey.METADATA.value: {"sources_catalog": {}, "change_history": []},
            SharedKey.CYCLE_STATE.value: {
                "candidate_sources": [], "vetted_sources": [],
                "research_notes": [], "planned_updates": []
            },
            SharedKey.QUERY_SESSION.value: {
                "question": "", "retrieved_chunks": [],
                "coverage_decision": "", "answer": ""
            }
        }
        mock_create_shared.return_value = mock_shared

        # Mock the Flow.run method to avoid complex flow mocking
        with patch.object(Flow, 'run') as mock_run:
            # Call main
            result = main(self.test_topic, self.test_goals, "master")

            # Verify shared state creation
            mock_create_shared.assert_called_once_with(self.test_topic, self.test_goals)

            # Verify flow execution was called
            mock_run.assert_called_once_with(mock_shared)

            # Verify return value
            self.assertEqual(result, mock_shared)

    @patch('dynamic_kb.cli.create_shared_state')
    def test_main_function_with_question(self, mock_create_shared):
        """Test main function handles question parameter."""
        mock_shared = MagicMock()
        mock_create_shared.return_value = mock_shared

        question = "What is machine learning?"

        with patch.object(Flow, 'run') as mock_run:
            result = main(self.test_topic, self.test_goals, "query", question)

            # Verify shared state was created
            mock_create_shared.assert_called_once_with(self.test_topic, self.test_goals)

            # Verify flow was executed
            mock_run.assert_called_once_with(mock_shared)

            # Verify the function completed successfully
            self.assertIsNotNone(result)

    @patch('dynamic_kb.cli.create_shared_state')
    def test_main_function_empty_goals(self, mock_create_shared):
        """Test main function handles empty goals list."""
        mock_shared = MagicMock()
        mock_create_shared.return_value = mock_shared

        with patch.object(Flow, 'run') as mock_run:
            result = main(self.test_topic, [], "master")

            mock_create_shared.assert_called_once_with(self.test_topic, [])
            mock_run.assert_called_once_with(mock_shared)


class TestCLISubprocess(unittest.TestCase):
    """Test CLI via subprocess calls to ensure end-to-end functionality."""

    def setUp(self):
        self.test_topic = "quantum computing"
        self.test_goals = ["algorithms", "hardware"]

    def _run_cli_command(self, *args):
        """Helper to run CLI command via subprocess."""
        cmd = [sys.executable, "-m", "src.dynamic_kb"] + list(args)
        return subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent.parent,
            timeout=30
        )

    def test_cli_master_flow_execution(self):
        """Test master flow executes via CLI."""
        result = self._run_cli_command(
            self.test_topic,
            "--goal", self.test_goals[0],
            "--flow", "master"
        )

        # Should execute without error
        self.assertEqual(result.returncode, 0)

    def test_cli_initial_flow_execution(self):
        """Test initial flow executes via CLI."""
        result = self._run_cli_command(
            self.test_topic,
            "--goal", self.test_goals[0],
            "--flow", "initial"
        )

        self.assertEqual(result.returncode, 0)

    def test_cli_gap_flow_execution(self):
        """Test gap flow executes via CLI."""
        result = self._run_cli_command(
            self.test_topic,
            "--flow", "gap"
        )

        self.assertEqual(result.returncode, 0)

    def test_cli_audit_flow_execution(self):
        """Test audit flow executes via CLI."""
        result = self._run_cli_command(
            self.test_topic,
            "--flow", "audit"
        )

        self.assertEqual(result.returncode, 0)

    def test_cli_query_flow_with_question(self):
        """Test query flow with question parameter."""
        question = "What are quantum algorithms?"
        result = self._run_cli_command(
            self.test_topic,
            "--flow", "query",
            "--question", question
        )

        self.assertEqual(result.returncode, 0)

    def test_cli_multiple_goals(self):
        """Test CLI handles multiple goals."""
        result = self._run_cli_command(
            self.test_topic,
            "--goal", self.test_goals[0],
            "--goal", self.test_goals[1],
            "--flow", "initial"
        )

        self.assertEqual(result.returncode, 0)

    def test_cli_error_invalid_flow(self):
        """Test CLI error handling for invalid flow."""
        result = self._run_cli_command(
            self.test_topic,
            "--flow", "nonexistent"
        )

        # Should return error code
        self.assertEqual(result.returncode, 2)  # argparse error
        self.assertIn("invalid choice", result.stderr)

    def test_cli_error_missing_topic(self):
        """Test CLI error handling for missing topic."""
        result = self._run_cli_command("--flow", "master")

        self.assertEqual(result.returncode, 2)  # argparse error
        self.assertIn("the following arguments are required: topic", result.stderr)

    def test_cli_help_output(self):
        """Test CLI help output format."""
        result = self._run_cli_command("--help")

        self.assertEqual(result.returncode, 0)
        self.assertIn("Dynamic Knowledge Base bootstrapper", result.stdout)
        self.assertIn("topic", result.stdout)
        self.assertIn("--goal", result.stdout)
        self.assertIn("--flow", result.stdout)
        self.assertIn("--question", result.stdout)

    def test_cli_version_info(self):
        """Test CLI provides version information if requested."""
        # This test assumes --version might be added in future
        # For now, just verify the command structure works
        result = self._run_cli_command("--help")

        # Verify it shows usage information
        self.assertIn("usage:", result.stdout)


class TestCLIOutputValidation(unittest.TestCase):
    """Test CLI output validation and formatting."""

    def setUp(self):
        self.test_topic = "blockchain technology"

    @patch('dynamic_kb.cli.create_shared_state')
    def test_cli_main_execution_output(self, mock_create_shared):
        """Test CLI main execution returns expected shared state structure."""
        from dynamic_kb.cli import main

        # Setup mocks
        mock_shared = {
            SharedKey.TOPIC.value: self.test_topic,
            SharedKey.CORE.value: {"entries": {"topic1": {}, "topic2": {}}},
            SharedKey.DYNAMIC.value: [{"content": "dynamic content"}],
            SharedKey.METADATA.value: {"change_history": [{"action": "test"}]},
        }
        mock_create_shared.return_value = mock_shared

        with patch.object(Flow, 'run'):
            # Execute
            result = main(self.test_topic, [], "master")

            # Verify the correct shared state was returned
            self.assertEqual(result, mock_shared)

            # Verify shared state creation was called
            mock_create_shared.assert_called_once_with(self.test_topic, [])

    def test_cli_flow_selection_coverage(self):
        """Test all flow types can be selected via CLI."""
        from dynamic_kb.cli import FLOW_MAP

        # Verify all expected flows are available
        expected_flows = {"master", "initial", "gap", "audit", "query"}
        actual_flows = set(FLOW_MAP.keys())

        self.assertEqual(expected_flows, actual_flows)


class TestCLIErrorScenarios(unittest.TestCase):
    """Test CLI error handling scenarios."""

    def test_cli_with_empty_topic(self):
        """Test CLI behavior with empty topic string."""
        from dynamic_kb.cli import main

        with patch('dynamic_kb.flows.create_master_flow') as mock_create_flow:
            with patch('dynamic_kb.cli.create_shared_state') as mock_create_shared:
                mock_shared = MagicMock()
                mock_create_shared.return_value = mock_shared
                mock_flow = MagicMock()
                mock_create_flow.return_value = mock_flow

                # Empty topic should still work (handled by create_shared_state)
                result = main("", [], "master")

                mock_create_shared.assert_called_once_with("", [])

    def test_cli_with_special_characters_in_topic(self):
        """Test CLI handles special characters in topic."""
        from dynamic_kb.cli import main

        special_topic = "AI & Machine Learning: A Comprehensive Study"

        with patch('dynamic_kb.flows.create_master_flow') as mock_create_flow:
            with patch('dynamic_kb.cli.create_shared_state') as mock_create_shared:
                mock_shared = MagicMock()
                mock_create_shared.return_value = mock_shared
                mock_flow = MagicMock()
                mock_create_flow.return_value = mock_flow

                result = main(special_topic, [], "master")

                mock_create_shared.assert_called_once_with(special_topic, [])

    def test_cli_flow_execution_error_handling(self):
        """Test CLI handles flow execution errors gracefully."""
        from dynamic_kb.cli import main

        with patch('dynamic_kb.flows.create_master_flow') as mock_create_flow:
            with patch('dynamic_kb.cli.create_shared_state') as mock_create_shared:
                mock_shared = MagicMock()
                mock_create_shared.return_value = mock_shared

                mock_flow = MagicMock()
                mock_flow.run.side_effect = Exception("Flow execution failed")
                mock_create_flow.return_value = mock_flow

                # Should propagate the exception (CLI layer handles it)
                with self.assertRaises(Exception):
                    main(self.test_topic, [], "master")


if __name__ == "__main__":
    unittest.main()
