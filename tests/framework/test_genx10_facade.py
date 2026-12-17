import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "clients/genx"))
from genx10_facade import ContractError, plan_route, validate_topology


def fixture():
    return {
        "schema": "genx10/topology-v1", "seat_id": "operator-01",
        "agents": [
            {"id": "chatgpt-cloud", "kind": "cloud", "accessible_nodes": ["laptop", "prod"]},
            {"id": "local-llm", "kind": "local", "accessible_nodes": ["laptop"]},
            {"id": "cli-agent", "kind": "cli", "accessible_nodes": ["laptop"]},
        ],
        "nodes": [
            {"id": "laptop", "kind": "local", "environment": "dev"},
            {"id": "prod", "kind": "remote", "environment": "production"},
        ]
    }


def obs():
    return {"nodes": {
        "laptop": {"capabilities": ["work.read", "context.checkpoint", "evidence.fetch"]},
        "prod": {"capabilities": ["ssh.exec-readonly", "evidence.fetch"]}},
        "verified_bridges": [["chatgpt-cloud", "laptop"]]}


class TestGenXFacade(unittest.TestCase):
    def test_valid_multi_provider(self):
        self.assertEqual(validate_topology(fixture())["seat_id"], "operator-01")

    def test_cloud_local_needs_bridge(self):
        observed = obs()
        observed["verified_bridges"] = []
        res = plan_route(fixture(), {"agent": "chatgpt-cloud", "node": "laptop", "operation": "work.read"}, observed)
        self.assertEqual(res["reason"], "LOCAL_BRIDGE_NOT_VERIFIED")

    def test_cloud_local_with_bridge_only_plans(self):
        res = plan_route(fixture(), {"agent": "chatgpt-cloud", "node": "laptop", "operation": "work.read"}, obs())
        self.assertEqual(res["status"], "REQUIRES_TRUSTED_AUTHORIZATION")
        self.assertFalse(res["executed"])

    def test_local_llm_without_cloud(self):
        res = plan_route(fixture(), {"agent": "local-llm", "node": "laptop", "operation": "work.read"}, obs())
        self.assertEqual(res["status"], "REQUIRES_TRUSTED_AUTHORIZATION")

    def test_cli_agent_supported(self):
        res = plan_route(fixture(), {"agent": "cli-agent", "node": "laptop", "operation": "work.read"}, obs())
        self.assertNotEqual(res["status"], "BLOCKED")

    def test_prod_can_be_selected_but_not_granted(self):
        res = plan_route(fixture(), {"agent": "chatgpt-cloud", "node": "prod", "operation": "ssh.exec-readonly"}, obs())
        self.assertEqual(res["environment"], "production")
        self.assertIn("TARGET_SCOPED_RUNTIME_GRANT", res["required_controls"])
        self.assertFalse(res["executed"])

    def test_evidence_requires_verified_adapter(self):
        res = plan_route(fixture(), {"agent": "local-llm", "node": "laptop", "operation": "evidence.fetch"}, obs())
        self.assertIn("VERIFIED_EVIDENCE_ADAPTER", res["required_controls"])
        self.assertIn("COMPLETE_FILE_SHA256", res["required_controls"])

    def test_generic_core_has_no_product_binding(self):
        res = plan_route(fixture(), {"agent": "chatgpt-cloud", "node": "prod", "operation": "ssh.exec-readonly"}, obs())
        self.assertIn("VERIFIED_SSH_ADAPTER", res["required_controls"])
        self.assertNotIn("example-monitor", str(res))

    def test_missing_capability_fail_closed(self):
        res = plan_route(fixture(), {"agent": "cli-agent", "node": "laptop", "operation": "ssh.exec-readonly"}, obs())
        self.assertEqual(res["status"], "BLOCKED")

    def test_unverified_host_fail_closed(self):
        res = plan_route(fixture(), {"agent": "local-llm", "node": "laptop", "operation": "work.read"}, {})
        self.assertEqual(res["reason"], "HOST_CAPABILITIES_UNVERIFIED")

    def test_reject_duplicate_agents(self):
        t = fixture(); t["agents"].append(t["agents"][0])
        with self.assertRaises(ContractError): validate_topology(t)

    def test_reject_arbitrary_operation(self):
        with self.assertRaises(ContractError):
            plan_route(fixture(), {"agent": "cli-agent", "node": "laptop", "operation": "shell.delete"}, obs())

    def test_checkpoint_requires_gen9_real_hook(self):
        res = plan_route(fixture(), {"agent": "cli-agent", "node": "laptop", "operation": "context.checkpoint"}, obs())
        self.assertIn("HOST_RESPONSE_EXIT_HOOK", res["required_controls"])
        self.assertFalse(res["checkpoint_persisted"])

    def test_agent_isolation(self):
        res = plan_route(fixture(), {"agent": "local-llm", "node": "prod", "operation": "ssh.exec-readonly"}, obs())
        self.assertEqual(res["reason"], "AGENT_ROUTE_NOT_CONFIGURED")

    def test_no_secret_or_command_field(self):
        res = plan_route(fixture(), {"agent": "chatgpt-cloud", "node": "prod", "operation": "ssh.exec-readonly"}, obs())
        self.assertIsNone(res["command"])
        self.assertNotIn("password", str(res).lower())


if __name__ == "__main__":
    unittest.main()
