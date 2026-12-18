"""Fail-closed GATE01_VIOLATION receipt: detection, blocking of UserPromptSubmit, explicit clear."""
import json
import os
import stat
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "clients/genx"
sys.path.insert(0, str(ROOT))
from genx_core import gate01  # noqa: E402

GOOD = {"checkpoint": {"status": "TASK_CHECKPOINT_PERSISTED"}, "text_released": True}


class DetectTest(unittest.TestCase):
    def test_good_receipts_pass(self):
        self.assertIsNone(gate01.detect(GOOD))
        self.assertIsNone(gate01.detect({"checkpoint": {"status": "TASK_CONTINUITY_UNCHANGED"}, "text_released": True}))
        # withheld text with a failed checkpoint is the gate working, not a violation
        self.assertIsNone(gate01.detect({"checkpoint": {"status": "CONFLICT"}, "text_released": False}))

    def test_release_without_checkpoint_is_violation(self):
        self.assertEqual(gate01.detect({"checkpoint": {"status": "CONFLICT"}, "text_released": True}),
                         "TEXT_RELEASED_WITHOUT_VERIFIED_CHECKPOINT")

    def test_malformed_is_violation(self):
        for bad in (None, [], "x", {}, {"checkpoint": "x", "text_released": True},
                    {"checkpoint": {}, "text_released": True}):
            self.assertIsNotNone(gate01.detect(bad), bad)
        self.assertEqual(gate01.detect({"checkpoint": {"status": "TASK_CHECKPOINT_PERSISTED"}}), "RELEASE_FLAG_MISSING")
        self.assertEqual(gate01.detect({"checkpoint": {"status": "TASK_CHECKPOINT_PERSISTED"}, "text_released": "yes"}),
                         "RELEASE_FLAG_MISSING")


class ReceiptTest(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.d = Path(self._t.name) / "state"
        self.addCleanup(self._t.cleanup)

    def test_no_receipt_no_block(self):
        self.assertIsNone(gate01.pending(self.d))
        self.assertIsNone(gate01.block_decision(self.d))

    def test_violation_blocks_prompt_until_cleared(self):
        rec = gate01.record_violation(self.d, "Stop", "CHECKPOINT_MISSING", "secret text")
        self.assertEqual(rec["code"], "GATE01_VIOLATION")
        dec = gate01.block_decision(self.d)
        self.assertEqual(dec["decision"], "block")
        self.assertIn(rec["receipt_id"], dec["reason"])
        self.assertNotIn("secret text", json.dumps(rec))  # only a digest is stored
        if os.name == "posix":
            self.assertEqual(stat.S_IMODE(gate01.receipt_path(self.d).stat().st_mode), 0o600)
        self.assertTrue(gate01.clear(self.d, rec["receipt_id"]))
        self.assertIsNone(gate01.block_decision(self.d))

    def test_wrong_id_does_not_clear(self):
        gate01.record_violation(self.d, "Stop", "X")
        with self.assertRaises(gate01.Gate01Error):
            gate01.clear(self.d, "nope")
        self.assertIsNotNone(gate01.block_decision(self.d))

    def test_repeat_keeps_first_id_and_counts(self):
        a = gate01.record_violation(self.d, "Stop", "A")
        b = gate01.record_violation(self.d, "Stop", "B")
        self.assertEqual(a["receipt_id"], b["receipt_id"])
        self.assertEqual(b["count"], 2)
        self.assertEqual(gate01.pending(self.d)["last_reason"], "B")

    def test_corrupt_receipt_still_blocks(self):
        self.d.mkdir(parents=True)
        gate01.receipt_path(self.d).write_text("{not json")
        self.assertEqual(gate01.block_decision(self.d)["decision"], "block")
        self.assertEqual(gate01.pending(self.d)["receipt_id"], "CORRUPT")
        self.assertTrue(gate01.clear(self.d, "CORRUPT"))
        self.assertIsNone(gate01.block_decision(self.d))

    def test_wrong_shape_receipt_still_blocks(self):
        self.d.mkdir(parents=True)
        gate01.receipt_path(self.d).write_text(json.dumps({"code": "OTHER"}))
        self.assertIsNotNone(gate01.block_decision(self.d))

    def test_clear_when_nothing_pending(self):
        self.assertFalse(gate01.clear(self.d, "anything"))


@unittest.skipUnless(os.name == "posix", "GenX CLI requires POSIX host storage")
class CliTest(unittest.TestCase):
    def test_cli_gate01_status_and_clear(self):
        import subprocess
        with tempfile.TemporaryDirectory() as t:
            home = Path(t) / "h"
            rec = gate01.record_violation(home, "Stop", "CHECKPOINT_MISSING")
            os.makedirs(home, exist_ok=True); os.chmod(home, 0o700)
            env = {**os.environ, "GENX_HOME": str(home)}

            def run(*args):
                return subprocess.run([sys.executable, str(ROOT / "genx_core" / "cli.py"), *args],
                                      capture_output=True, text=True, env=env, cwd=ROOT)
            r = run("gate01", "status")
            self.assertIn("VIOLATION", r.stdout, r.stderr)
            r = run("status")  # any turn command is refused while pending
            self.assertEqual(r.returncode, 2, r.stderr)
            self.assertIn("GATE01_VIOLATION", r.stderr)
            self.assertEqual(run("gate01", "clear", "bad").returncode, 2)
            r = run("gate01", "clear", rec["receipt_id"])
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("gate01=clear", run("gate01", "status").stdout)


if __name__ == "__main__":
    unittest.main()
