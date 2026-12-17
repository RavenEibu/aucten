import importlib.util
import json
from pathlib import Path
import unittest

from jsonschema import Draft202012Validator, FormatChecker, ValidationError

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "work_context_freshness", ROOT / "tools/work_context_freshness.py"
)
wf = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(wf)

FRAMEWORK_SCHEMA = Path(__file__).with_name("fixtures") / "work-context.schema.json"


def freshness_policy():
    return {
        "required_actions": ["source_handoff", "task_closure"],
        "dependencies": [
            {
                "dependency_id": "canonical-source",
                "authority": "source-authority",
                "dependency_kind": "CANONICAL_SOURCE_REVISION",
                "logical_ref": "main",
                "expected_revision_or_state": "a" * 40,
                "comparison": "EXACT",
                "material_actions": ["source_handoff", "task_closure"],
            },
            {
                "dependency_id": "review-state",
                "authority": "review-authority",
                "dependency_kind": "CHANGE_REQUEST_STATE",
                "logical_ref": "review/42",
                "expected_revision_or_state": "MERGED",
                "comparison": "EXACT",
                "material_actions": ["task_closure"],
            },
        ],
        "reconciliation_targets": [
            {
                "target_id": "current-work-context",
                "material_actions": ["source_handoff", "task_closure"],
            },
            {
                "target_id": "derived-navigation",
                "material_actions": ["task_closure"],
            },
        ],
    }


def context(with_policy=True):
    data = {
        "version": 1,
        "project": "synthetic-project",
        "task": "synthetic-task",
        "updated_at": "2026-10-27T15:00:00Z",
        "status": "IN_PROGRESS",
        "objective": "Protect material actions from stale WorkContext state.",
        "phase": "VALIDATE",
        "current_truth": ["The context has a bounded current-state view."],
        "decisions": ["Exact authority observations are deterministic."],
        "blockers": [],
        "do_not_repeat": [],
        "identities": [],
        "capability_requirements": [],
        "active_handoffs": [],
        "evidence_refs": [],
        "next_action": "Evaluate one protected action.",
        "authority": "synthetic-authority",
    }
    if with_policy:
        data["freshness_policy"] = freshness_policy()
    return data


def observations(source="a" * 40, review="MERGED"):
    return [
        {
            "dependency_id": "canonical-source",
            "authority": "source-authority",
            "logical_ref": "main",
            "observed_revision_or_state": source,
            "available": True,
        },
        {
            "dependency_id": "review-state",
            "authority": "review-authority",
            "logical_ref": "review/42",
            "observed_revision_or_state": review,
            "available": True,
        },
    ]


class WorkContextFreshnessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schemas = [
            json.loads(FRAMEWORK_SCHEMA.read_text(encoding="utf-8")),
        ]

    def validate_both(self, data):
        for schema in self.schemas:
            Draft202012Validator(schema, format_checker=FormatChecker()).validate(data)

    def test_schema_accepts_declared_freshness_policy(self):
        self.validate_both(context())

    def test_legacy_work_context_without_policy_remains_valid(self):
        data = context(with_policy=False)
        self.validate_both(data)
        result = wf.evaluate(data, "source_handoff")
        self.assertTrue(result["allow"])
        self.assertEqual(result["classification"], "NO_DECLARED_FRESHNESS_POLICY")
        self.assertFalse(result["adopted"])

    def test_schema_rejects_undeclared_secret_or_provider_payload(self):
        data = context()
        data["freshness_policy"]["dependencies"][0]["token"] = "secret"
        for schema in self.schemas:
            with self.assertRaises(ValidationError):
                Draft202012Validator(schema, format_checker=FormatChecker()).validate(data)

    def test_exact_current_observation_is_fresh(self):
        result = wf.evaluate(context(), "source_handoff", observations())
        self.assertTrue(result["allow"])
        self.assertEqual(result["classification"], "FRESH")
        self.assertEqual(result["checked_dependencies"], ["canonical-source"])

    def test_external_authority_drift_blocks(self):
        result = wf.evaluate(context(), "source_handoff", observations(source="b" * 40))
        self.assertFalse(result["allow"])
        self.assertEqual(result["classification"], "STALE_EXTERNAL_AUTHORITY")
        self.assertEqual(result["dependency_id"], "canonical-source")

    def test_missing_material_observation_fails_closed(self):
        result = wf.evaluate(context(), "source_handoff", [])
        self.assertFalse(result["allow"])
        self.assertEqual(result["classification"], "FRESHNESS_UNVERIFIED")

    def test_right_value_from_wrong_authority_is_unverified(self):
        obs = observations()
        obs[0]["authority"] = "wrong-authority"
        result = wf.evaluate(context(), "source_handoff", obs)
        self.assertFalse(result["allow"])
        self.assertEqual(result["classification"], "FRESHNESS_UNVERIFIED")

    def test_right_value_from_wrong_logical_ref_is_unverified(self):
        obs = observations()
        obs[0]["logical_ref"] = "other-main"
        result = wf.evaluate(context(), "source_handoff", obs)
        self.assertFalse(result["allow"])
        self.assertEqual(result["classification"], "FRESHNESS_UNVERIFIED")

    def test_material_change_requires_reconciliation_receipt(self):
        result = wf.evaluate(
            context(),
            "source_handoff",
            observations(),
            material_change_observed=True,
        )
        self.assertFalse(result["allow"])
        self.assertEqual(result["classification"], "RECONCILIATION_REQUIRED")

    def test_checkpoint_must_be_durable_before_action(self):
        result = wf.evaluate(
            context(),
            "source_handoff",
            observations(),
            material_change_observed=True,
            reconciliation={"checkpoint_updated": False, "completed_targets": ["current-work-context"]},
        )
        self.assertFalse(result["allow"])
        self.assertEqual(result["classification"], "RECONCILIATION_BLOCKED")

    def test_incomplete_reconciliation_write_set_blocks(self):
        result = wf.evaluate(
            context(),
            "task_closure",
            observations(),
            material_change_observed=True,
            reconciliation={"checkpoint_updated": True, "completed_targets": ["current-work-context"]},
        )
        self.assertFalse(result["allow"])
        self.assertEqual(result["classification"], "RECONCILIATION_BLOCKED")
        self.assertEqual(result["missing_targets"], ["derived-navigation"])

    def test_complete_reconciliation_allows(self):
        result = wf.evaluate(
            context(),
            "task_closure",
            observations(),
            material_change_observed=True,
            reconciliation={
                "checkpoint_updated": True,
                "completed_targets": ["current-work-context", "derived-navigation"],
            },
        )
        self.assertTrue(result["allow"])
        self.assertEqual(result["classification"], "FRESH")
        self.assertTrue(result["reconciliation_verified"])

    def test_required_action_without_any_binding_is_policy_invalid(self):
        data = context()
        data["freshness_policy"]["required_actions"].append("orphan_action")
        result = wf.evaluate(data, "orphan_action", observations())
        self.assertFalse(result["allow"])
        self.assertEqual(result["classification"], "POLICY_INVALID")

    def test_unrelated_dependency_does_not_block_other_action(self):
        obs = observations(review="OPEN")
        result = wf.evaluate(context(), "source_handoff", obs)
        self.assertTrue(result["allow"])
        self.assertEqual(result["checked_dependencies"], ["canonical-source"])

    def test_non_required_action_is_not_forced_through_gate(self):
        result = wf.evaluate(context(), "read_only_exploration", [])
        self.assertTrue(result["allow"])
        self.assertEqual(result["classification"], "FRESHNESS_NOT_REQUIRED")


if __name__ == "__main__":
    unittest.main()
