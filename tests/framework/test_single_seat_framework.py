import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from jsonschema import Draft202012Validator, FormatChecker, ValidationError

ROOT = Path(__file__).resolve().parents[2]
INIT_TOOLS = ROOT / "tools/init"
PRIVATE_TOOLS = ROOT / "modules/private-state"
for directory in (INIT_TOOLS, PRIVATE_TOOLS):
    sys.path.insert(0, str(directory))

import seat_state  # noqa: E402
import workspace_mapper  # noqa: E402


class SingleSeatFrameworkTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        shutil.copytree(Path(__file__).with_name("fixtures"), self.root / "framework/contracts")
        (self.root / "CONTEXT.toml").write_text("version = 1\n", encoding="utf-8")
        (self.root / "framework/state").mkdir(parents=True, exist_ok=True)
        (self.root / "projects/example-project").mkdir(parents=True, exist_ok=True)
        self._write_fixture()

    def tearDown(self):
        self.temp.cleanup()

    def _write_fixture(self):
        deployment = {
            "version": 1,
            "deployment_id": "fixture",
            "mode": "SINGLE_SEAT",
            "context_registry": "CONTEXT.toml",
            "framework_root": "framework",
            "active_seat_id": "primary",
            "repositories": [{
                "repository_id": "fixture-framework",
                "role": "FRAMEWORK_DEVELOPMENT",
                "location": ".",
                "authority": True,
            }],
            "seats": [{
                "seat_id": "primary",
                "state_ref": "framework/state/seat-context.json",
                "private": False,
                "status": "ACTIVE",
            }],
            "shared_contexts": [],
            "migration": {
                "single_to_multi": "FIRST_CLASS",
                "multi_to_single": "CONTROLLED_COLLAPSE",
                "stable_seat_identity": True,
            },
        }
        work = {
            "version": 1,
            "project": "example-project",
            "task": "continuity",
            "updated_at": "2026-10-21T22:00:00-03:00",
            "status": "IN_PROGRESS",
            "objective": "Preserve material work across controller loss.",
            "phase": "IMPLEMENTATION",
            "current_truth": ["The durable work context exists outside chat."],
            "decisions": ["Use manifest-first discovery."],
            "blockers": ["One bounded adapter remains to validate."],
            "do_not_repeat": ["Do not reconstruct the task from transcript."],
            "identities": [],
            "capability_requirements": [],
            "active_handoffs": [],
            "evidence_refs": ["framework/README.md"],
            "next_action": "Run the forced-loss regression.",
            "authority": "projects/example-project/work-context.json",
        }
        seat = {
            "version": 1,
            "deployment_id": "fixture",
            "seat_id": "primary",
            "state_version": 0,
            "updated_at": "2026-10-21T22:00:00-03:00",
            "active_topics": [{
                "topic_id": "continuity",
                "project": "example-project",
                "task": "continuity",
                "status": "IN_PROGRESS",
                "objective": "Preserve material work across controller loss.",
                "phase": "IMPLEMENTATION",
                "work_context_ref": "projects/example-project/work-context.json",
                "next_action": "Run the forced-loss regression.",
                "updated_at": "2026-10-21T22:00:00-03:00",
            }],
            "recent_material_changes": [],
            "environment_refs": [],
            "capability_refs": [],
            "promotion_candidate_refs": [],
            "next_action": "Run the forced-loss regression.",
        }
        (self.root / "framework/deployment.json").write_text(
            json.dumps(deployment, indent=2) + "\n", encoding="utf-8"
        )
        (self.root / "projects/example-project/work-context.json").write_text(
            json.dumps(work, indent=2) + "\n", encoding="utf-8"
        )
        (self.root / "framework/state/seat-context.json").write_text(
            json.dumps(seat, indent=2) + "\n", encoding="utf-8"
        )

    def delta(self, *, event_id="event-1", base=0, materiality="MATERIAL", scope="SEAT_CONTEXT"):
        operations = [] if materiality == "NOOP" else [
            {"op": "SET_NEXT_ACTION", "key": None, "value": "Continue from durable state."},
            {"op": "ADD_MATERIAL_CHANGE", "key": None, "value": "A material turn was committed."},
        ]
        return {
            "version": 1,
            "event_id": event_id,
            "turn_id": "turn-1",
            "deployment_id": "fixture",
            "seat_id": "primary",
            "scope": scope,
            "materiality": materiality,
            "base_state_version": base,
            "observed_at": "2026-10-21T22:05:00-03:00",
            "authority_class": "HUMAN",
            "freshness": "STABLE",
            "summary": "Material state changed.",
            "operations": operations,
        }

    def test_fixture_deployment_state_and_work_context_validate(self):
        cases = (
            ("framework/deployment.json", "framework/contracts/deployment.schema.json"),
            ("framework/state/seat-context.json", "framework/contracts/seat-context.schema.json"),
            ("projects/example-project/work-context.json", "framework/contracts/work-context.schema.json"),
        )
        for relative, schema_rel in cases:
            schema = json.loads((self.root / schema_rel).read_text())
            data = json.loads((self.root / relative).read_text())
            Draft202012Validator(schema, format_checker=FormatChecker()).validate(data)

    def test_single_seat_manifest_rejects_two_seats(self):
        schema = json.loads((self.root / "framework/contracts/deployment.schema.json").read_text())
        deployment = json.loads((self.root / "framework/deployment.json").read_text())
        other = copy.deepcopy(deployment["seats"][0])
        other["seat_id"] = "second"
        deployment["seats"].append(other)
        with self.assertRaises(ValidationError):
            Draft202012Validator(schema).validate(deployment)

    def test_mapper_is_manifest_first_and_does_not_iterate_root(self):
        with patch.object(Path, "iterdir", side_effect=AssertionError("unexpected crawl")):
            result = workspace_mapper.map_workspace(self.root)
        self.assertEqual(result["deployment_map"]["mode"], "SINGLE_SEAT")
        context = result["work_map"]["active_topics"][0]["work_context"]
        self.assertEqual(context["objective"], "Preserve material work across controller loss.")

    def test_mapper_rejects_reference_escape(self):
        deployment = json.loads((self.root / "framework/deployment.json").read_text())
        deployment["seats"][0]["state_ref"] = "../outside.json"
        (self.root / "framework/deployment.json").write_text(json.dumps(deployment), encoding="utf-8")
        with self.assertRaises(workspace_mapper.MapError):
            workspace_mapper.map_workspace(self.root)

    def test_material_delta_appends_event_and_advances_current_state(self):
        status, state = seat_state.apply_delta(self.root, self.delta())
        self.assertEqual(status, "COMMITTED")
        self.assertEqual(state["state_version"], 1)
        self.assertEqual(state["next_action"], "Continue from durable state.")
        events = list((self.root / "framework/state/events").glob("*.json"))
        self.assertEqual(len(events), 1)
        record = json.loads(events[0].read_text())
        self.assertEqual(record["base_state_version"], 0)
        self.assertEqual(record["new_state_version"], 1)
        self.assertTrue(record["before_hash"].startswith("sha256:"))
        self.assertTrue(record["after_hash"].startswith("sha256:"))

    def test_noop_creates_no_event_and_does_not_advance_state(self):
        status, state = seat_state.apply_delta(self.root, self.delta(materiality="NOOP"))
        self.assertEqual(status, "NOOP")
        self.assertEqual(state["state_version"], 0)
        self.assertFalse((self.root / "framework/state/events").exists())

    def test_stale_writer_fails_closed(self):
        seat_state.apply_delta(self.root, self.delta(event_id="first"))
        with self.assertRaisesRegex(seat_state.SeatStateError, "STALE_WRITE"):
            seat_state.apply_delta(self.root, self.delta(event_id="second", base=0))

    def test_non_seat_scope_requires_owner_gate(self):
        with self.assertRaisesRegex(seat_state.SeatStateError, "owner/reconciliation gate"):
            seat_state.apply_delta(self.root, self.delta(scope="DOMAIN_CANDIDATE"))

    def test_append_first_crash_is_recovered_by_fresh_process(self):
        status, old_state = seat_state.apply_delta(
            self.root, self.delta(event_id="crash"), stop_after_event=True
        )
        self.assertEqual(status, "EVENT_COMMITTED")
        self.assertEqual(old_state["state_version"], 0)
        disk_before = json.loads((self.root / "framework/state/seat-context.json").read_text())
        self.assertEqual(disk_before["state_version"], 0)
        proc = subprocess.run(
            [sys.executable, str(PRIVATE_TOOLS / "seat_state.py"), "--root", str(self.root), "--recover", "--json"],
            text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
        recovered = json.loads(proc.stdout)
        self.assertEqual(recovered["state_version"], 1)
        self.assertEqual(recovered["state"]["next_action"], "Continue from durable state.")

    def test_forced_session_loss_resumes_without_transcript(self):
        seat_state.apply_delta(self.root, self.delta(event_id="forced-loss"))
        proc = subprocess.run(
            [sys.executable, str(INIT_TOOLS / "workspace_mapper.py"), "--root", str(self.root), "--json"],
            text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
        resumed = json.loads(proc.stdout)
        work = resumed["work_map"]
        context = work["active_topics"][0]["work_context"]
        self.assertEqual(context["objective"], "Preserve material work across controller loss.")
        self.assertEqual(context["blockers"], ["One bounded adapter remains to validate."])
        self.assertEqual(context["do_not_repeat"], ["Do not reconstruct the task from transcript."])
        self.assertEqual(work["next_action"], "Continue from durable state.")
        self.assertEqual(work["state_version"], 1)



if __name__ == "__main__":
    unittest.main()
