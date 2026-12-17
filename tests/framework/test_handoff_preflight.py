import argparse
import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("handoff_preflight", ROOT / "tools" / "handoff_preflight.py")
assert SPEC and SPEC.loader
hp = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(hp)

from tools.wayslate import handoff as wayslate_handoff  # noqa: E402


def _make_valid_manifest(payload_bytes: bytes = b"print('ok')\n") -> dict:
    return {
        "version": 1,
        "handoff_id": "handoff-001",
        "blocker_id": "blk-001",
        "failure_class": "EXECUTION_ENVIRONMENT_REQUIRED",
        "logical_environment_id": "gpu-runner-alpha",
        "payload_files": [
            {
                "filename": "run_probe.py",
                "sha256": hashlib.sha256(payload_bytes).hexdigest(),
                "role": "probe_script",
            }
        ],
        "runner_prompt": "Run `python3 run_probe.py` in gpu-runner-alpha and return JSON.",
        "expected_return_contract": {
            "format": "json",
            "required_fields": ["status", "exit_code", "summary"],
            "success_criteria": "exit_code == 0 and status == 'OK'",
        },
    }


class HandoffPreflightTests(unittest.TestCase):
    def test_valid_four_part_handoff_on_disk_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            payload = b"print('ok')\n"
            (d / "run_probe.py").write_bytes(payload)
            manifest = _make_valid_manifest(payload)
            manifest_path = d / "handoff.json"
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

            res = hp.preflight_handoff(manifest_path)
            self.assertTrue(res["ok"], res)
            self.assertEqual(["run_probe.py"], res["checked_files"])
            self.assertEqual("gpu-runner-alpha", res["logical_environment_id"])

    def test_filename_mismatch_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            payload = b"print('ok')\n"
            # Disk has different filename case / spelling than manifest
            (d / "Run_Probe.py").write_bytes(payload)
            manifest = _make_valid_manifest(payload)
            manifest_path = d / "handoff.json"
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

            res = hp.preflight_handoff(manifest_path)
            self.assertFalse(res["ok"])
            self.assertTrue(any("FILENAME_MISMATCH_OR_MISSING" in e for e in res["errors"]), res["errors"])

    def test_missing_runner_prompt_is_rejected(self):
        manifest = _make_valid_manifest()
        manifest["runner_prompt"] = "   "
        res = hp.preflight_handoff(manifest, disk_entries={"run_probe.py": b"print('ok')\n"})
        self.assertFalse(res["ok"])
        self.assertTrue(any("MISSING_RUNNER_PROMPT" in e for e in res["errors"]), res["errors"])

    def test_missing_expected_return_contract_is_rejected(self):
        manifest = _make_valid_manifest()
        del manifest["expected_return_contract"]
        res = hp.preflight_handoff(manifest, disk_entries={"run_probe.py": b"print('ok')\n"})
        self.assertFalse(res["ok"])
        self.assertTrue(any("MISSING_EXPECTED_RETURN_CONTRACT" in e for e in res["errors"]), res["errors"])

    def test_unsafe_environment_id_is_rejected(self):
        for bad_env in ("/tmp/private-box", "192.168.1.50", "host.internal", "UPPER_ENV"):
            manifest = _make_valid_manifest()
            manifest["logical_environment_id"] = bad_env
            res = hp.preflight_handoff(manifest, disk_entries={"run_probe.py": b"print('ok')\n"})
            self.assertFalse(res["ok"], f"Expected failure for {bad_env}")
            self.assertTrue(any("LOGICAL_ENV_ID" in e for e in res["errors"]), res["errors"])

    def test_permission_denial_finality_blocks_handoff_and_retry(self):
        blocker = {
            "version": 1,
            "blocker_id": "blk-sec-1",
            "failure_class": "SAFETY_STOP",
            "summary": "Access denied by policy",
            "reason": "Target repository write permission denied.",
            "permission_denial_final": True,
            "observed_at": "2026-12-16T00:00:00Z",
        }
        bp_res = hp.validate_blocker_packet(blocker)
        self.assertTrue(bp_res["ok"])
        self.assertTrue(bp_res["terminal"])
        self.assertFalse(bp_res["handoff_allowed"])

        # Attempting to package a SAFETY_STOP as a handoff must fail closed
        manifest = _make_valid_manifest()
        manifest["failure_class"] = "SAFETY_STOP"
        res = hp.preflight_handoff(manifest, disk_entries={"run_probe.py": b"print('ok')\n"}, blocker_packet=blocker)
        self.assertFalse(res["ok"])
        self.assertTrue(any("SAFETY_STOP" in e for e in res["errors"]), res["errors"])

    def test_query_shape_narrowing_separated_from_capability_gap(self):
        # Query shape too broad without narrowing -> invalid blocker
        bad_query_blocker = {
            "version": 1,
            "blocker_id": "blk-q-1",
            "failure_class": "QUERY_SHAPE_TOO_BROAD",
            "summary": "Unbounded repo scan",
            "reason": "Query matched 50000 files",
            "permission_denial_final": False,
            "observed_at": "2026-12-16T00:00:00Z",
        }
        self.assertFalse(hp.validate_blocker_packet(bad_query_blocker)["ok"])

        # Valid query-shape blocker is NOT handoffable as an execution capability gap
        good_query_blocker = {
            **bad_query_blocker,
            "suggested_narrowing": "Restrict glob to tools/*.py",
        }
        bp_res = hp.validate_blocker_packet(good_query_blocker)
        self.assertTrue(bp_res["ok"])
        self.assertFalse(bp_res["handoff_allowed"])

        manifest = _make_valid_manifest()
        manifest["failure_class"] = "QUERY_SHAPE_TOO_BROAD"
        res = hp.preflight_handoff(
            manifest,
            disk_entries={"run_probe.py": b"print('ok')\n"},
            blocker_packet=good_query_blocker,
        )
        self.assertFalse(res["ok"])
        self.assertTrue(any("QUERY_SHAPE_NOT_HANDOFFABLE" in e for e in res["errors"]), res["errors"])

    def test_wayslate_handoff_check_cli_register(self):
        parser = argparse.ArgumentParser(prog="wayslate")
        commands = parser.add_subparsers(required=True)
        wayslate_handoff.register(commands)
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            payload = b"print('ok')\n"
            (d / "run_probe.py").write_bytes(payload)
            manifest_path = d / "handoff.json"
            manifest_path.write_text(json.dumps(_make_valid_manifest(payload)), encoding="utf-8")
            args = parser.parse_args(["handoff-check", str(manifest_path), "--json"])
            self.assertEqual(0, args.run(args))


if __name__ == "__main__":
    unittest.main()
