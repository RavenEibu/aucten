import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("evidence_claim_gate", ROOT / "tools/evidence_claim_gate.py")
ecg = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(ecg)


class EvidenceClaimGateTests(unittest.TestCase):
    def test_administrative_report_does_not_prove_deployment_or_active_runtime(self):
        evidence = {
            "source_or_artifact": "VERIFIED",
            "administrative_deployment_claim": "REPORTED",
            "deployment_identity": "PENDING",
            "active_runtime": "PENDING",
            "runtime_effect": "PENDING",
        }
        deployed = ecg.evaluate("DEPLOYED_IN_TARGET", evidence, target_environment="prod")
        active = ecg.evaluate("ACTIVE_IN_TARGET_RUNTIME", evidence, target_environment="prod")

        self.assertEqual(deployed["status"], "BLOCK")
        self.assertEqual(active["status"], "BLOCK")
        self.assertEqual(deployed["reason"], "EVIDENCE_LAYER_PROMOTION_WITHOUT_PROOF")
        self.assertIn("deployment_identity", deployed["missing_evidence"])
        self.assertIn("active_runtime", active["missing_evidence"])
        self.assertIn("reported", active["safe_projection"])

    def test_verified_deployment_does_not_prove_active_runtime(self):
        evidence = {
            "source_or_artifact": "VERIFIED",
            "administrative_deployment_claim": "REPORTED",
            "deployment_identity": "VERIFIED",
            "active_runtime": "PENDING",
            "runtime_effect": "PENDING",
        }
        self.assertEqual(ecg.evaluate("DEPLOYED_IN_TARGET", evidence)["status"], "PASS")
        active = ecg.evaluate("ACTIVE_IN_TARGET_RUNTIME", evidence)
        self.assertEqual(active["status"], "BLOCK")
        self.assertEqual(active["supported_claim"], "DEPLOYED_IN_TARGET")
        self.assertEqual(active["missing_evidence"], ["active_runtime"])

    def test_active_runtime_does_not_prove_effect(self):
        evidence = {
            "source_or_artifact": "VERIFIED",
            "administrative_deployment_claim": "REPORTED",
            "deployment_identity": "VERIFIED",
            "active_runtime": "VERIFIED",
            "runtime_effect": "PENDING",
        }
        self.assertEqual(ecg.evaluate("ACTIVE_IN_TARGET_RUNTIME", evidence)["status"], "PASS")
        effect = ecg.evaluate("RUNTIME_EFFECT_CONFIRMED", evidence)
        self.assertEqual(effect["status"], "BLOCK")
        self.assertEqual(effect["missing_evidence"], ["runtime_effect"])

    def test_effect_requires_all_runtime_layers(self):
        evidence = {
            "source_or_artifact": "VERIFIED",
            "administrative_deployment_claim": "REPORTED",
            "deployment_identity": "VERIFIED",
            "active_runtime": "VERIFIED",
            "runtime_effect": "VERIFIED",
        }
        result = ecg.evaluate("RUNTIME_EFFECT_CONFIRMED", evidence)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["supported_claim"], "RUNTIME_EFFECT_CONFIRMED")

    def test_source_presence_never_substitutes_for_deployment_identity(self):
        result = ecg.evaluate(
            "DEPLOYED_IN_TARGET",
            {
                "source_or_artifact": "VERIFIED",
                "administrative_deployment_claim": "ABSENT",
                "deployment_identity": "PENDING",
                "active_runtime": "PENDING",
                "runtime_effect": "PENDING",
            },
        )
        self.assertEqual(result["status"], "BLOCK")
        self.assertEqual(result["supported_claim"], "SOURCE_OR_ARTIFACT_PRESENT")

    def test_invalid_state_fails_closed(self):
        with self.assertRaises(ecg.EvidenceClaimGateError):
            ecg.evaluate("ACTIVE_IN_TARGET_RUNTIME", {"active_runtime": "MAYBE"})



if __name__ == "__main__":
    unittest.main()
