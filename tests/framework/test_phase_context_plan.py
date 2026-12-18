"""All cases are synthetic, disposable and independent of model or runtime."""
import copy
import hashlib
import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from phase_context_plan import select_phase


class E06PhasePointerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="generic-e06-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "docs").mkdir()
        (self.root / "docs" / "active.md").write_text("# A\n## Required\nDENY unverified\n## Optional\nextra details\n", encoding="utf-8", newline="\n")
        (self.root / "docs" / "history.md").write_text("# Historical\nold evidence\n", encoding="utf-8", newline="\n")
        digest = hashlib.sha256((self.root / "docs" / "active.md").read_bytes()).hexdigest()
        history_digest = hashlib.sha256((self.root / "docs" / "history.md").read_bytes()).hexdigest()
        self.manifest = {
            "data_class": "FULLY_SYNTHETIC", "sections": [
                {"path": "docs/active.md", "line_start": 2, "line_end": 3,
                 "heading_path": ["A", "Required"], "phases": ["triage", "investigation", "design"],
                 "state": "ACTIVE", "required": True, "priority": 0, "file_sha256": digest},
                {"path": "docs/active.md", "line_start": 4, "line_end": 5,
                 "heading_path": ["A", "Optional"], "phases": ["triage"],
                 "state": "ACTIVE", "required": False, "priority": 9, "file_sha256": digest},
                {"path": "docs/history.md", "line_start": 1, "line_end": 2,
                 "heading_path": ["Historical"], "phases": ["triage"],
                 "state": "HISTORICAL_ONLY", "required": False, "priority": 1,
                 "file_sha256": history_digest},
            ]}

    def test_triage_selects_complete_sections(self):
        result = select_phase(self.root, self.manifest, "triage", 1000)
        self.assertEqual(result["status"], "PLAN_REQUIRES_REVIEW")
        self.assertEqual(len(result["selected"]), 2)
        self.assertEqual(result["required_bytes"], len(b"## Required\nDENY unverified\n"))
        self.assertFalse(result["source_ref_verified"])
        self.assertIsNone(result["model_token_count"])
        self.assertFalse(result["eligible_for_promotion"])

    def test_mandatory_over_budget_never_truncates(self):
        result = select_phase(self.root, self.manifest, "triage", 1)
        self.assertEqual(result["reason"], "REQUIRED_EXCEEDS_BYTE_BUDGET")
        self.assertNotIn("selected", result)

    def test_optional_can_be_skipped_but_required_stays(self):
        needed = len(b"## Required\nDENY unverified\n")
        result = select_phase(self.root, self.manifest, "triage", needed)
        self.assertEqual(result["status"], "PLAN_REQUIRES_REVIEW")
        self.assertEqual(len(result["selected"]), 1)
        self.assertEqual(len(result["skipped_optional"]), 1)

    def test_order_independent(self):
        expected = select_phase(self.root, self.manifest, "triage", 1000)
        m = copy.deepcopy(self.manifest)
        m["sections"].reverse()
        self.assertEqual(expected, select_phase(self.root, m, "triage", 1000))

    def test_historical_required_fails(self):
        m = copy.deepcopy(self.manifest)
        m["sections"][-1]["required"] = True
        self.assertEqual(select_phase(self.root, m, "triage", 1000)["reason"], "REQUIRED_HISTORICAL_SECTION")

    def test_duplicate_and_overlap_denied(self):
        m = copy.deepcopy(self.manifest)
        m["sections"].append(copy.deepcopy(m["sections"][0]))
        self.assertEqual(select_phase(self.root, m, "triage", 1000)["reason"], "DUPLICATE_SECTION")
        m["sections"][-1]["line_start"] = 3
        self.assertEqual(select_phase(self.root, m, "triage", 1000)["reason"], "OVERLAPPING_SECTIONS")

    def test_stale_file_sha_denied(self):
        with (self.root / "docs" / "active.md").open("a") as handle:
            handle.write("changed")
        self.assertEqual(select_phase(self.root, self.manifest, "triage", 1000)["reason"], "STALE_SOURCE_SHA256")

    def test_traversal_and_symlink_denied(self):
        m = copy.deepcopy(self.manifest)
        m["sections"][0]["path"] = "../other.md"
        self.assertEqual(select_phase(self.root, m, "triage", 1000)["reason"], "UNSAFE_SOURCE_PATH")
        (self.root / "docs" / "linked.md").symlink_to(self.root / "docs" / "active.md")
        m["sections"][0]["path"] = "docs/linked.md"
        self.assertEqual(select_phase(self.root, m, "triage", 1000)["reason"], "SYMLINK_SOURCE_DENIED")

    def test_wrong_scope_runtime_and_bool_budget_denied(self):
        self.assertEqual(select_phase(self.root, self.manifest, "execute", 1000)["status"], "BLOCKED")
        self.assertEqual(select_phase(self.root, self.manifest, "triage", True)["status"], "BLOCKED")
        m = copy.deepcopy(self.manifest)
        m["data_class"] = "PRODUCTION"
        self.assertEqual(select_phase(self.root, m, "triage", 1000)["status"], "BLOCKED")

    def test_phase_without_required_is_blocked(self):
        m = copy.deepcopy(self.manifest)
        m["sections"][0]["phases"] = ["triage"]
        self.assertEqual(select_phase(self.root, m, "design", 1000)["reason"], "NO_REQUIRED_SECTIONS")

    def test_no_prompt_or_semantic_claim(self):
        result = select_phase(self.root, self.manifest, "investigation", 1000)
        self.assertEqual(result["status"], "PLAN_REQUIRES_REVIEW")
        self.assertFalse(result["text_materialized_for_model"])
        self.assertEqual(result["semantic_sufficiency"], "NOT_EVALUATED")
        self.assertEqual(result["runtime_effect"], "NOT_VERIFIED")


    def test_unhashable_phase_argument_fails_closed(self):
        for phase in (["triage"], {"phase": "triage"}, [1]):
            with self.subTest(phase=phase):
                result = select_phase(self.root, self.manifest, phase, 1000)
                self.assertEqual(result["status"], "BLOCKED")
                self.assertFalse(result["eligible_for_promotion"])

    def test_unhashable_policy_fields_fail_closed(self):
        for key, value in (
            ("phases", [{"nested": "triage"}]),
            ("phases", ["triage", ["design"]]),
            ("state", {"state": "ACTIVE"}),
            ("state", ["ACTIVE"]),
        ):
            with self.subTest(field=key, value=value):
                manifest = copy.deepcopy(self.manifest)
                manifest["sections"][0][key] = value
                result = select_phase(self.root, manifest, "triage", 1000)
                self.assertEqual(result["status"], "BLOCKED")
                self.assertFalse(result["eligible_for_promotion"])

    def test_invalid_root_type_fails_closed(self):
        for root in (None, "wrong-root", ["wrong-root"], {}):
            with self.subTest(root=root):
                result = select_phase(root, self.manifest, "triage", 1000)
                self.assertEqual(result["status"], "BLOCKED")


if __name__ == "__main__":
    unittest.main()
