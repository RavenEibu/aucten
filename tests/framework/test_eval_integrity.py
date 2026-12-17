import unittest
from copy import deepcopy

from tools.eval_integrity import holdout_digest, validate


class IntegrityTests(unittest.TestCase):
    def setUp(self):
        self.bundle = {
            "benchmark_revision": "r1",
            "cases": {"artifact_type": "BENCHMARK_CASE_SET", "items": {"A": "prompt"}},
            "expectations": {"artifact_type": "BENCHMARK_EXPECTATION_SET", "items": {"A": "answer"},
                             "sut_access": "FORBIDDEN", "repair_worker_access": "FORBIDDEN",
                             "immutability": "FROZEN", "authority_scope": "BENCHMARK_SCORING_ONLY",
                             "consumer_policy": "EVALUATOR_ONLY", "mutation_policy": "NEW_REVISION_ONLY"},
            "outputs": {"artifact_type": "BENCHMARK_RUN_OUTPUT_SET", "items": {"A": "answer"},
                        "frozen_before_exposure": True},
            "report": {"artifact_type": "BENCHMARK_EVALUATION_REPORT", "independence": "PARTIAL",
                       "result": "BENCHMARK_PASS"},
            "decision": {"artifact_type": "BENCHMARK_DECISION", "claim": "BENCHMARK_PASS",
                         "authority_scope": "BENCHMARK_SCORING_ONLY"},
        }
        self.pin = self.bundle["holdout_sha256"] = holdout_digest(self.bundle)

    def test_types(self):
        validate(self.bundle, self.pin)
        for name in ("cases", "expectations", "outputs", "report", "decision"):
            self.reject(name, "artifact_type", "OTHER")

    def reject(self, name, field, value):
        bundle = deepcopy(self.bundle)
        bundle[name][field] = value
        pin = bundle["holdout_sha256"] = holdout_digest(bundle)
        with self.assertRaises(ValueError):
            validate(bundle, pin)

    def test_forbidden_access_and_timing(self):
        for key in ("sut_access", "repair_worker_access"):
            self.reject("expectations", key, "ALLOWED")
        for value in (False, 1, "true"):
            self.reject("outputs", "frozen_before_exposure", value)
        self.reject("outputs", "items", {"B": "answer"})

    def test_pin_cannot_be_rewritten_with_data(self):
        for name in ("cases", "expectations"):
            bundle = deepcopy(self.bundle)
            bundle[name]["items"]["A"] = "changed"
            bundle["holdout_sha256"] = holdout_digest(bundle)
            with self.assertRaisesRegex(ValueError, "holdout"):
                validate(bundle, self.pin)

    def test_benchmark_pass_is_bounded(self):
        self.reject("decision", "claim", "DOMAIN_TRUTH")
        self.reject("decision", "domain_truth", True)
        self.reject("decision", "authority_scope", "PRODUCTION_PROOF")
        self.reject("report", "result", "NOT_MEASURED")
