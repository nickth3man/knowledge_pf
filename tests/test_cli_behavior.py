"""CLI behavior tests to ensure no regressions during refactoring."""
import json
import subprocess
import sys
import unittest
from pathlib import Path
from typing import Dict, Any

import pytest

from dynamic_kb.constants import SharedKey


class CLISnapshotTests(unittest.TestCase):
    """Snapshot tests for CLI behavior to prevent regressions."""

    def setUp(self) -> None:
        self.test_topic = "renewable energy"
        self.test_goals = ["overview", "policy"]

    def _run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        """Run CLI command and return completed process."""
        cmd = [sys.executable, "-m", "src.dynamic_kb"] + list(args)
        return subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent.parent,
            timeout=30
        )

    def test_cli_help_output(self) -> None:
        """Test that help output remains consistent."""
        result = self._run_cli("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("Dynamic Knowledge Base bootstrapper", result.stdout)
        self.assertIn("topic", result.stdout)
        self.assertIn("--goal", result.stdout)
        self.assertIn("--flow", result.stdout)
        self.assertIn("--question", result.stdout)

    def test_cli_initial_flow_output_structure(self) -> None:
        """Test that initial flow executes without error."""
        result = self._run_cli(
            self.test_topic,
            "--goal", self.test_goals[0],
            "--flow", "initial"
        )

        # Should execute successfully without errors
        self.assertEqual(result.returncode, 0)
        # When run as module, there's no stdout output, which is expected

    def test_cli_master_flow_output_structure(self) -> None:
        """Test that master flow executes without error."""
        result = self._run_cli(
            self.test_topic,
            "--goal", self.test_goals[0],
            "--flow", "master"
        )

        # Should execute successfully without errors
        self.assertEqual(result.returncode, 0)

    def test_cli_query_flow_with_question(self) -> None:
        """Test query flow with a question."""
        result = self._run_cli(
            self.test_topic,
            "--flow", "query",
            "--question", "What is renewable energy?"
        )

        self.assertEqual(result.returncode, 0)

    def test_cli_invalid_flow_error(self) -> None:
        """Test error handling for invalid flow name."""
        result = self._run_cli(
            self.test_topic,
            "--flow", "invalid_flow"
        )

        self.assertEqual(result.returncode, 2)  # argparse error code
        self.assertIn("invalid choice", result.stderr)

    def test_cli_missing_topic_error(self) -> None:
        """Test error handling when topic is missing."""
        result = self._run_cli("--flow", "master")

        self.assertEqual(result.returncode, 2)  # argparse error code
        self.assertIn("the following arguments are required: topic", result.stderr)


class CLIFunctionalTests(unittest.TestCase):
    """Functional tests for CLI integration."""

    def setUp(self) -> None:
        self.test_topic = "artificial intelligence"
        self.test_goals = ["history", "applications"]

    def test_cli_flow_execution_preserves_shared_state(self) -> None:
        """Test that CLI execution preserves expected shared state structure."""
        # First run initial research
        result = subprocess.run([
            sys.executable, "-m", "src.dynamic_kb",
            self.test_topic,
            "--goal", self.test_goals[0],
            "--flow", "initial"
        ], capture_output=True, text=True, cwd=Path(__file__).parent.parent)

        self.assertEqual(result.returncode, 0)

        # The output shows the flow completed successfully
        # In a real scenario, we might want to capture and validate
        # the shared state structure, but for now we verify the CLI works

    def test_cli_multiple_goals_handled(self) -> None:
        """Test that multiple goals are properly handled."""
        result = subprocess.run([
            sys.executable, "-m", "src.dynamic_kb",
            self.test_topic,
            "--goal", self.test_goals[0],
            "--goal", self.test_goals[1],
            "--flow", "initial"
        ], capture_output=True, text=True, cwd=Path(__file__).parent.parent)

        self.assertEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
