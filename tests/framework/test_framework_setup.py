import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOOLS = ROOT / "tools/init"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import framework_setup  # noqa: E402
import workspace_mapper  # noqa: E402


class FrameworkSetupTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        shutil.copytree(Path(__file__).with_name("fixtures"), self.root / "framework/contracts")
        (self.root / "CONTEXT.toml").write_text("version = 1\n", encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def test_single_seat_setup_is_self_describing_and_mappable(self):
        result = framework_setup.init_single(self.root, "test-deployment", "seat-a", "CONTEXT.toml")
        self.assertEqual(result["status"], "INITIALIZED")
        mapped = workspace_mapper.map_workspace(self.root)
        self.assertEqual(mapped["deployment_map"]["mode"], "SINGLE_SEAT")
        self.assertEqual(mapped["deployment_map"]["active_seat_id"], "seat-a")
        self.assertEqual(mapped["deployment_map"]["active_seat_state_resolution"]["access"], "LOCAL_DECLARED")
        self.assertEqual(mapped["work_map"]["state_version"], 0)
        self.assertEqual(mapped["work_map"]["active_topics"], [])

    def test_setup_refuses_to_overwrite_existing_state(self):
        framework_setup.init_single(self.root, "test-deployment", "seat-a", "CONTEXT.toml")
        with self.assertRaisesRegex(framework_setup.SetupError, "refusing to overwrite"):
            framework_setup.init_single(self.root, "test-deployment", "seat-a", "CONTEXT.toml")

    def test_single_to_multi_plan_preserves_identity_and_has_zero_loss_gates(self):
        framework_setup.init_single(self.root, "test-deployment", "seat-a", "CONTEXT.toml")
        plan = framework_setup.plan_single_to_multi(self.root, "framework/deployment.json")
        self.assertEqual(plan["transition"], "SINGLE_SEAT_TO_MULTI_SEAT")
        self.assertEqual(plan["stable_seat_id"], "seat-a")
        self.assertEqual(plan["cutover_status"], "NOT_IMPLEMENTED_GENERICALLY")
        self.assertEqual(plan["acceptance"], {
            "context_loss": 0,
            "secret_leakage": 0,
            "authority_ambiguity": 0,
            "private_cross_seat_leakage": 0,
            "human_reconstruction": 0,
        })

    def test_multi_setup_cli_fails_closed_until_adapter_is_validated(self):
        proc = subprocess.run(
            [
                sys.executable,
                str(TOOLS / "framework_setup.py"),
                "--root",
                str(self.root),
                "--json",
                "init",
                "--mode",
                "multi",
            ],
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        self.assertEqual(proc.returncode, 1)
        payload = json.loads(proc.stdout)
        self.assertIn("MULTI_SEAT_ADAPTER_REQUIRED", payload["error"])

    def _make_external_multi_deployment(self):
        framework_setup.init_single(self.root, "test-deployment", "seat-a", "CONTEXT.toml")
        seat_a_state = json.loads((self.root / "framework/state/seat-context.json").read_text())
        deployment_path = self.root / "framework/deployment.json"
        deployment = json.loads(deployment_path.read_text())
        deployment["mode"] = "MULTI_SEAT"
        deployment["repositories"].extend([
            {
                "repository_id": "seat-a-private",
                "role": "SEAT_CONTEXT",
                "location": "adapter://private-seat-registry/seat-a",
                "authority": True,
            },
            {
                "repository_id": "seat-b-private",
                "role": "SEAT_CONTEXT",
                "location": "adapter://private-seat-registry/seat-b",
                "authority": True,
            },
        ])
        deployment["seats"][0].update({
            "state_ref": "seat-context/current",
            "state_repository_id": "seat-a-private",
            "state_access": "AUTHORIZED_ADAPTER",
        })
        deployment["seats"].append({
            "seat_id": "seat-b",
            "state_ref": "seat-context/current",
            "state_repository_id": "seat-b-private",
            "state_access": "AUTHORIZED_ADAPTER",
            "private": True,
            "status": "INACTIVE",
        })
        deployment_path.write_text(json.dumps(deployment, indent=2) + "\n", encoding="utf-8")
        return seat_a_state

    def test_multi_mapper_reads_only_active_seat_through_authorized_adapter(self):
        seat_a_state = self._make_external_multi_deployment()
        calls = []

        def authorized_loader(seat_meta):
            calls.append(seat_meta["seat_id"])
            if seat_meta["seat_id"] != "seat-a":
                raise AssertionError("inactive private seat must not be read")
            return seat_a_state

        mapped = workspace_mapper.map_workspace(self.root, seat_state_loader=authorized_loader)
        self.assertEqual(mapped["deployment_map"]["mode"], "MULTI_SEAT")
        self.assertEqual(mapped["work_map"]["seat_id"], "seat-a")
        self.assertEqual(mapped["deployment_map"]["active_seat_state_resolution"], {
            "access": "AUTHORIZED_ADAPTER",
            "repository_id": "seat-a-private",
            "state_ref": "seat-context/current",
        })
        self.assertEqual(calls, ["seat-a"])
        self.assertEqual(len(mapped["deployment_map"]["seats"]), 2)

    def test_multi_mapper_fails_closed_without_authorized_adapter(self):
        self._make_external_multi_deployment()
        with self.assertRaisesRegex(
            workspace_mapper.MapError,
            "AUTHORIZED_ACTIVE_SEAT_ADAPTER_REQUIRED",
        ):
            workspace_mapper.map_workspace(self.root)

    def test_multi_schema_requires_explicit_state_resolution_metadata(self):
        framework_setup.init_single(self.root, "test-deployment", "seat-a", "CONTEXT.toml")
        deployment_path = self.root / "framework/deployment.json"
        deployment = json.loads(deployment_path.read_text())
        deployment["mode"] = "MULTI_SEAT"
        deployment["seats"].append({
            "seat_id": "seat-b",
            "state_ref": "seat-b.json",
            "private": True,
            "status": "INACTIVE",
        })
        deployment_path.write_text(json.dumps(deployment, indent=2) + "\n", encoding="utf-8")
        with self.assertRaisesRegex(workspace_mapper.MapError, "validation failed"):
            workspace_mapper.map_workspace(self.root)

    def test_private_multi_seat_cannot_use_local_declared_state(self):
        framework_setup.init_single(self.root, "test-deployment", "seat-a", "CONTEXT.toml")
        deployment_path = self.root / "framework/deployment.json"
        deployment = json.loads(deployment_path.read_text())
        deployment["mode"] = "MULTI_SEAT"
        deployment["seats"][0].update({
            "state_repository_id": "seat-local",
            "state_access": "LOCAL_DECLARED",
        })
        deployment_path.write_text(json.dumps(deployment, indent=2) + "\n", encoding="utf-8")
        with self.assertRaisesRegex(workspace_mapper.MapError, "validation failed"):
            workspace_mapper.map_workspace(self.root)

    def test_multi_to_single_is_not_treated_as_symmetric_merge(self):
        framework_setup.init_single(self.root, "test-deployment", "seat-a", "CONTEXT.toml")
        proc = subprocess.run(
            [
                sys.executable,
                str(TOOLS / "framework_setup.py"),
                "--root",
                str(self.root),
                "--json",
                "migrate",
                "--to",
                "single",
            ],
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        self.assertEqual(proc.returncode, 1)
        payload = json.loads(proc.stdout)
        self.assertIn("CONTROLLED_COLLAPSE", payload["error"])


if __name__ == "__main__":
    unittest.main()
