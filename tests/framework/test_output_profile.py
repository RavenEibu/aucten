import unittest

from tools import output_profile as op


class OutputProfileTests(unittest.TestCase):
    def test_all_six_profiles_defined(self):
        expected = {"re-entry", "task-delta", "diagnosis", "adr", "evidence", "audit"}
        self.assertEqual(expected, set(op.PROFILES.keys()))

    def test_valid_delta_first_compaction_passes(self):
        source = (
            "Task TASK-42 (F-036) updated commit a1b2c3d4e5f6 and digest "
            "sha256:0123456789abcdef0123456789abcdef.\n"
            "Detailed logs in tools/handoff_preflight.py#L10-L40.\n"
            "Background: prior iteration completed setup.\n"
        )
        compacted = (
            "## Delta\n"
            "TASK-42 (F-036) verified at a1b2c3d4e5f6 "
            "(sha256:0123456789abcdef0123456789abcdef).\n"
            "ref: tools/handoff_preflight.py#L10-L40\n"
            "## Background\n"
            "Prior iteration completed setup.\n"
        )
        res = op.verify_compaction(source, compacted, "task-delta")
        self.assertTrue(res["ok"], res)

    def test_silent_truncation_rejected(self):
        source = "TASK-42 complete."
        compacted = "Delta: TASK-42 ...\nref: tools/output_profile.py#L1\n"
        res = op.verify_compaction(source, compacted, "task-delta")
        self.assertFalse(res["ok"])
        self.assertTrue(any("SILENT_TRUNCATION_DETECTED" in e for e in res["errors"]), res["errors"])

    def test_missing_exact_id_or_sha_rejected(self):
        source = "TASK-42 commit a1b2c3d4e5f6 sha256:0123456789abcdef0123456789abcdef"
        compacted = "Delta: TASK-42 commit a1b2c3d\nref: tools/output_profile.py#L1\n"
        res = op.verify_compaction(source, compacted, "re-entry")
        self.assertFalse(res["ok"])
        self.assertTrue(any("MISSING_EXACT_IDS_OR_SHAS" in e for e in res["errors"]), res["errors"])

    def test_missing_reversible_reference_rejected(self):
        source = "TASK-42 complete with some details."
        compacted = "Delta: TASK-42 complete."
        res = op.verify_compaction(source, compacted, "re-entry")
        self.assertFalse(res["ok"])
        self.assertIn("MISSING_REVERSIBLE_REFERENCE", res["errors"])

    def test_budget_bounds_enforced(self):
        source = "TASK-42"
        oversized = "TASK-42 ref: docs/a.md#L1\n" + ("x" * 2000)
        res = op.verify_compaction(source, oversized, "task-delta")
        self.assertFalse(res["ok"])
        self.assertTrue(any("BYTE_BUDGET_EXCEEDED" in e for e in res["errors"]), res["errors"])

        many_lines = "TASK-42 ref: docs/a.md#L1\n" + ("\n".join(["line"] * 35))
        res_lines = op.verify_compaction(source, many_lines, "task-delta")
        self.assertFalse(res_lines["ok"])
        self.assertTrue(any("LINE_BUDGET_EXCEEDED" in e for e in res_lines["errors"]), res_lines["errors"])

    def test_delta_first_ordering_enforced(self):
        source = "TASK-42"
        compacted = (
            "## Background\nSome context.\n"
            "## Delta\nTASK-42 updated. ref: tools/output_profile.py#L1\n"
        )
        res = op.verify_compaction(source, compacted, "re-entry")
        self.assertFalse(res["ok"])
        self.assertIn("DELTA_FIRST_ORDER_VIOLATED", res["errors"])


if __name__ == "__main__":
    unittest.main()
