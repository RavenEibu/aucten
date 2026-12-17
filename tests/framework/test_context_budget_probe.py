"""Stdlib-only negative and positive tests for the experimental E0 probe."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PROBE = Path(__file__).resolve().parents[2] / "tools/dev/context_budget_probe.py"
sys.path.insert(0, str(PROBE.parent))

from context_budget_probe import ProbeError, measure


class BudgetProbeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "AI_BOOTSTRAP.md").write_text("CORE", encoding="utf-8")
        (self.root / "policies").mkdir()
        (self.root / "policies" / "a.md").write_text("DENY all unverified", encoding="utf-8")
        (self.root / "tasks" / "10001").mkdir(parents=True)
        (self.root / "tasks" / "10001" / "current.md").write_text("UNKNOWN", encoding="utf-8")
        self.registry = self.root / "CONTEXT.toml"
        self.registry.write_text('bootstrap="AI_BOOTSTRAP.md"\n[intents.continue_task]\nload=["policies/a.md", "tasks/{task}/current.md"]\n', encoding="utf-8")

    def test_exact_order_and_sizes_without_token_estimate(self):
        result = measure(self.registry, "continue_task", "10001")
        self.assertEqual(result["status"], "COMPLETE")
        self.assertEqual(result["declared_file_count"], 3)
        self.assertEqual(result["measured_bytes"], 4 + 19 + 7)
        self.assertEqual([x["path"] for x in result["files"]],
                         ["AI_BOOTSTRAP.md", "policies/a.md", "tasks/10001/current.md"])
        self.assertIsNone(result["loaded_text_tokens"])
        self.assertFalse(result["runtime_load_verified"])

    def test_missing_file_is_partial_not_validated(self):
        (self.root / "tasks" / "10001" / "current.md").unlink()
        result = measure(self.registry, "continue_task", "10001")
        self.assertEqual(result["status"], "PARTIAL")
        self.assertEqual(result["issues"][0]["reason"], "FILE_MISSING_OR_NOT_REGULAR")

    def test_invalid_task_rejected(self):
        for task in (None, "../secret", "/tmp/data", ".."):
            with self.subTest(task=task), self.assertRaises(ProbeError):
                measure(self.registry, "continue_task", task)

    def test_symlink_escape_rejected(self):
        outside = self.root.parent / (self.root.name + "_outside")
        outside.write_text("secret", encoding="utf-8")
        self.addCleanup(outside.unlink)
        (self.root / "policies" / "a.md").unlink()
        (self.root / "policies" / "a.md").symlink_to(outside)
        with self.assertRaises(ProbeError):
            measure(self.registry, "continue_task", "10001")

    def test_glob_and_unknown_intent_rejected(self):
        self.registry.write_text('bootstrap="AI_BOOTSTRAP.md"\n[intents.continue_task]\nload=["policies/*.md"]\n', encoding="utf-8")
        with self.assertRaises(ProbeError):
            measure(self.registry, "continue_task")
        with self.assertRaises(ProbeError):
            measure(self.registry, "write_hld")

    def test_duplicates_reported_instead_of_hidden(self):
        self.registry.write_text('bootstrap="AI_BOOTSTRAP.md"\n[intents.continue_task]\nload=["policies/a.md", "policies/a.md"]\n', encoding="utf-8")
        result = measure(self.registry, "continue_task")
        self.assertEqual(result["duplicate_paths"], ["policies/a.md"])
        self.assertEqual(result["declared_file_count"], 3)

    def test_explicit_bootstrap_is_not_duplicated(self):
        self.registry.write_text('bootstrap="AI_BOOTSTRAP.md"\n[intents.continue_task]\nload=["AI_BOOTSTRAP.md", "policies/a.md"]\n', encoding="utf-8")
        result = measure(self.registry, "continue_task")
        self.assertEqual(result["declared_file_count"], 2)

    def test_missing_tokenizer_dependency_fails_closed(self):
        # A missing path cannot trigger any implicit network retrieval.
        with self.assertRaises((ProbeError, FileNotFoundError)):
            measure(self.registry, "continue_task", "10001", Path("/unavailable/tokenizer.json"))

    def test_cli_json_contract(self):
        cli = subprocess.run([sys.executable, str(PROBE),
                              "--registry", str(self.registry), "--intent", "continue_task", "--task", "10001"],
                             capture_output=True, text=True)
        self.assertEqual(cli.returncode, 0, cli.stderr)
        self.assertEqual(json.loads(cli.stdout)["status"], "COMPLETE")


if __name__ == "__main__":
    unittest.main()
