"""No-storage acceptance tests for Context Epoch (#33) and WorkContext schema integration."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))
import context_epoch as epoch  # noqa: E402


class ContextEpochTests(unittest.TestCase):
    def test_zero_and_bounds(self):
        self.assertEqual(epoch.format_epoch(0), "0x0000000000000000")
        self.assertEqual(epoch.format_epoch(epoch.UINT64_MAX), "0xFFFFFFFFFFFFFFFF")
        self.assertEqual(epoch.parse_epoch("0x0"), 0)
        self.assertEqual(epoch.parse_epoch("0xffffffffffffffff"), epoch.UINT64_MAX)
        self.assertEqual(epoch.format_epoch(0x2A, compact=True), "0x2A")

    def test_invalid_inputs_fail_closed(self):
        invalid = [
            "", "1", "2A", "0x", "0x-1", "0x10000000000000000",
            " 0x1", "0x1 ", "0x1\n", "0x1_0", "0xg", 10, None,
        ]
        for value in invalid:
            with self.subTest(value=value), self.assertRaises(epoch.EpochError):
                epoch.parse_epoch(value)
        for value in [-1, 2**64, True, 1.5, "1"]:
            with self.subTest(value=value), self.assertRaises(epoch.EpochError):
                epoch.format_epoch(value)

    def test_commit_and_batch_advance_one(self):
        epoch.verify_transition(base_epoch="0x0", result_epoch="0x1", changed=True)
        epoch.verify_transition(base_epoch="0x2A", result_epoch="0x2B", changed=True)
        with self.assertRaisesRegex(epoch.EpochError, "INVALID_EPOCH_TRANSITION"):
            epoch.verify_transition(base_epoch="0x2A", result_epoch="0x31", changed=True)

    def test_noop_no_advance(self):
        epoch.verify_transition(base_epoch="0x2A", result_epoch="0x2A", changed=False)
        with self.assertRaisesRegex(epoch.EpochError, "INVALID_EPOCH_TRANSITION"):
            epoch.verify_transition(base_epoch="0x2A", result_epoch="0x2B", changed=False)
        with self.assertRaisesRegex(epoch.EpochError, "changed must be boolean"):
            epoch.verify_transition(base_epoch="0x0", result_epoch="0x1", changed=1)

    def test_stale_rejected(self):
        epoch.check_base(base_epoch="0x2A", current_epoch="0x000000000000002A")
        with self.assertRaisesRegex(epoch.EpochError, "STALE_BASE"):
            epoch.check_base(base_epoch="0x2A", current_epoch="0x2B")

    def test_overflow_does_not_wrap(self):
        with self.assertRaisesRegex(epoch.EpochError, "EPOCH_EXHAUSTED"):
            epoch.verify_transition(base_epoch="0xFFFFFFFFFFFFFFFF", result_epoch="0x0", changed=True)
        epoch.verify_transition(base_epoch="0xFFFFFFFFFFFFFFFF", result_epoch="0xFFFFFFFFFFFFFFFF", changed=False)

    def test_legacy_alias_not_second_counter(self):
        self.assertEqual(epoch.epoch_from_state_version(9), "0x0000000000000009")
        epoch.verify_state_version_alias("0x9", 9)
        with self.assertRaisesRegex(epoch.EpochError, "EPOCH_ALIAS_MISMATCH"):
            epoch.verify_state_version_alias("0xA", 9)
        with self.assertRaises(epoch.EpochError):
            epoch.epoch_from_state_version(True)

    def test_json_safe_decimal_string(self):
        value = json.loads(json.dumps({"context_epoch": epoch.format_epoch(2**64 - 1)}))
        self.assertEqual(value["context_epoch"], "0xFFFFFFFFFFFFFFFF")

    def test_work_context_schema_optional_uint64_epoch(self):
        schema_path = ROOT / "contracts" / "work-context.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        self.assertNotIn("epoch", schema["required"])
        self.assertIn("epoch", schema["properties"])
        prop = schema["properties"]["epoch"]
        self.assertEqual(prop["type"], "integer")
        self.assertEqual(prop["minimum"], 0)
        self.assertEqual(prop["maximum"], epoch.UINT64_MAX)

    def test_monotonic_transition_over_work_context_epochs(self):
        # Monotonic progression 0 -> 1 -> 2 (changed), 2 -> 2 (noop), rejecting regressions/skips.
        sequence = [(0, 1, True), (1, 2, True), (2, 2, False)]
        for before, after, changed in sequence:
            epoch.verify_transition(
                base_epoch=epoch.format_epoch(before),
                result_epoch=epoch.format_epoch(after),
                changed=changed,
            )
        for before, after, changed in [(2, 1, True), (2, 4, True), (2, 1, False)]:
            with self.assertRaisesRegex(epoch.EpochError, "INVALID_EPOCH_TRANSITION"):
                epoch.verify_transition(
                    base_epoch=epoch.format_epoch(before),
                    result_epoch=epoch.format_epoch(after),
                    changed=changed,
                )

    def test_cli_is_read_only(self):
        tool = ROOT / "tools/context_epoch.py"

        def run(*args):
            return subprocess.run([sys.executable, str(tool), *args], capture_output=True, text=True)

        response = run("inspect", "0x2A")
        self.assertEqual(response.returncode, 0, response.stderr)
        self.assertEqual(json.loads(response.stdout)["epoch"], "0x000000000000002A")
        response = run("check-base", "--base", "0x2A", "--current", "0x2B")
        self.assertEqual(response.returncode, 2)
        self.assertEqual(json.loads(response.stdout)["error"], "STALE_BASE")
        response = run("verify", "--base", "0x2A", "--result", "0x2B", "--changed")
        self.assertEqual(response.returncode, 0)
        self.assertEqual(json.loads(response.stdout)["status"], "VALID_TRANSITION")


if __name__ == "__main__":
    unittest.main()
