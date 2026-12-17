from pathlib import Path
import importlib.util
import unittest

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("capability_action", ROOT / "modules/capabilities/capability_action.py")
assert SPEC and SPEC.loader
capability_action = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(capability_action)


class CapabilityActionTests(unittest.TestCase):
    def packet(self, **overrides):
        packet = {
            "capability_id": "domain.read",
            "status": "AVAILABLE",
            "effect_class": "READ_ONLY",
            "authorized": True,
            "provider_can_execute": True,
            "operation_complete": True,
            "environment_known": True,
        }
        packet.update(overrides)
        return packet

    def test_available_authorized_current_surface_executes(self):
        self.assertEqual("EXECUTE_NOW", capability_action.decide(self.packet())["decision"])

    def test_known_other_environment_hands_off(self):
        self.assertEqual(
            "PREPARE_EXECUTION_HANDOFF",
            capability_action.decide(self.packet(provider_can_execute=False))["decision"],
        )

    def test_missing_environment_is_resolved(self):
        self.assertEqual(
            "RESOLVE_EXECUTION_ENVIRONMENT",
            capability_action.decide(self.packet(provider_can_execute=False, environment_known=False))["decision"],
        )

    def test_other_statuses_have_actionable_progression(self):
        expected = {
            "STALE": "REVALIDATE_CAPABILITY",
            "MISSING": "REPAIR_OR_BOOTSTRAP_ENVIRONMENT",
            "NOT_IMPLEMENTED": "CAPABILITY_IMPLEMENTATION_GAP",
            "BLOCKED": "TROUBLESHOOT_CAPABILITY",
        }
        for status, action in expected.items():
            self.assertEqual(action, capability_action.decide(self.packet(status=status))["decision"])

    def test_authority_and_operation_completeness_fail_before_execution(self):
        self.assertEqual("AUTHORIZATION_REQUIRED", capability_action.decide(self.packet(authorized=False))["decision"])
        self.assertEqual("COMPLETE_OPERATION_CONTRACT", capability_action.decide(self.packet(operation_complete=False))["decision"])

    def test_unknown_effect_fails_closed(self):
        self.assertEqual("FAIL_CLOSED", capability_action.decide(self.packet(effect_class="UNKNOWN"))["decision"])

    def test_describe_next_command_is_never_terminal(self):
        for status in capability_action.STATUSES:
            result = capability_action.decide(self.packet(status=status, provider_can_execute=False))
            self.assertNotEqual("DESCRIBE_NEXT_COMMAND", result["decision"])
            self.assertFalse(result["terminal_description_only"])


if __name__ == "__main__":
    unittest.main()
