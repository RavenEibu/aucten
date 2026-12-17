import argparse
import json
import unittest
from pathlib import Path

from tools import replay_harness as rh
from tools.wayslate import replay as wayslate_replay

ROOT = Path(__file__).resolve().parents[2]
FIXTURES_DIR = ROOT / "tests" / "replay_fixtures"


class ReplayHarnessTests(unittest.TestCase):
    def test_sanitized_fixture_bank_passes_all_cases(self):
        summary = rh.run_replay_suite(FIXTURES_DIR)
        self.assertGreaterEqual(summary["total"], 8)
        self.assertTrue(summary["ok"], summary)
        self.assertEqual(summary["total"], summary["passed"])
        self.assertEqual(0, summary["failed"])

    def test_tampered_invariant_fails_harness(self):
        case = json.loads((FIXTURES_DIR / "01_authority_separation.json").read_text(encoding="utf-8"))
        case["expected_invariants"]["ok"] = True  # Tampered expectation
        res = rh.evaluate_case(case)
        self.assertFalse(res["ok"])
        self.assertTrue(any("INVARIANT_MISMATCH" in e for e in res["errors"]), res["errors"])

    def test_invalid_replay_case_contract_rejected(self):
        res = rh.evaluate_case({"version": 1, "case_id": "bad-case"})
        self.assertFalse(res["ok"])
        self.assertTrue(any("MISSING_CASE_FIELD" in e for e in res["errors"]), res["errors"])

    def test_wayslate_replay_cli_register(self):
        parser = argparse.ArgumentParser(prog="wayslate")
        commands = parser.add_subparsers(required=True)
        wayslate_replay.register(commands)
        args = parser.parse_args(["replay", str(FIXTURES_DIR), "--json"])
        self.assertEqual(0, args.run(args))


if __name__ == "__main__":
    unittest.main()
