"""Adversarial pure peer drift classification; no Git checkout or provider access."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))
import peer_drift  # noqa: E402


def example() -> dict:
    return {
        "schema": peer_drift.SCHEMA,
        "left": {
            "ref": "origin/alice/work-a",
            "sha": "a" * 40,
            "exclusive_commits": 2,
            "changed_paths": ["AGENTS.md"],
            "task_ids": ["curation"],
        },
        "right": {
            "ref": "origin/bob/work-b",
            "sha": "b" * 40,
            "exclusive_commits": 1,
            "changed_paths": ["AGENTS.md"],
            "task_ids": ["curation"],
        },
        "common_ancestor": "c" * 40,
        "merge_probe": {
            "method": "git-merge-tree",
            "result": "CLEAN",
            "left_sha": "a" * 40,
            "right_sha": "b" * 40,
        },
        "authoritative_paths": ["AGENTS.md"],
    }


class PeerDriftTests(unittest.TestCase):
    def test_clean_merge_of_same_contract_still_needs_review(self):
        value = peer_drift.classify(example())
        self.assertEqual(value["classification"], "SHARED_CONTRACT_DRIFT")
        self.assertTrue(value["review_required"])
        self.assertEqual(value["evidence_validation"], "CALLER_SUPPLIED_NOT_INDEPENDENTLY_VERIFIED")

    def test_reported_git_conflict_takes_priority(self):
        item = example()
        item["merge_probe"]["result"] = "CONFLICT"
        self.assertEqual(peer_drift.classify(item)["classification"], "CONFIRMED_MERGE_CONFLICT")

    def test_same_file_without_authority(self):
        item = example()
        item["authoritative_paths"] = []
        self.assertEqual(peer_drift.classify(item)["classification"], "SHARED_FILE_DRIFT")

    def test_same_task_different_files_is_advisory(self):
        item = example()
        item["right"]["changed_paths"] = ["other.md"]
        response = peer_drift.classify(item)
        self.assertEqual(response["classification"], "SAME_TASK_DRIFT")
        self.assertFalse(response["review_required"])

    def test_parallel_disjoint_work_has_no_material_alert(self):
        item = example()
        item["right"]["changed_paths"] = ["other.md"]
        item["right"]["task_ids"] = ["frontend"]
        self.assertEqual(peer_drift.classify(item)["classification"], "NO_MATERIAL_OVERLAP")

    def test_branch_contains_peer_no_false_conflict(self):
        item = example()
        item["right"]["exclusive_commits"] = 0
        self.assertEqual(peer_drift.classify(item)["classification"], "NO_INDEPENDENT_DRIFT")

    def test_missing_git_evidence_is_unverified(self):
        item = example()
        item["common_ancestor"] = None
        self.assertEqual(peer_drift.classify(item)["classification"], "MERGE_UNVERIFIED")
        item["common_ancestor"] = "c" * 40
        item["merge_probe"]["result"] = "UNVERIFIED"
        item["merge_probe"]["method"] = "NOT_RUN"
        self.assertEqual(peer_drift.classify(item)["classification"], "MERGE_UNVERIFIED")

    def test_zero_exclusive_does_not_bypass_unverified_probe(self):
        item = example()
        item["right"]["exclusive_commits"] = 0
        item["merge_probe"]["result"] = "UNVERIFIED"
        item["merge_probe"]["method"] = "NOT_RUN"
        result = peer_drift.classify(item)
        self.assertEqual(result["classification"], "MERGE_UNVERIFIED")
        self.assertTrue(result["review_required"])

    def test_zero_exclusive_does_not_bypass_conflicting_probe(self):
        item = example()
        item["right"]["exclusive_commits"] = 0
        item["merge_probe"]["result"] = "CONFLICT"
        result = peer_drift.classify(item)
        self.assertEqual(result["classification"], "CONFIRMED_MERGE_CONFLICT")
        self.assertTrue(result["review_required"])

    def test_probe_not_bound_to_heads_rejected(self):
        item = example()
        item["merge_probe"]["right_sha"] = "d" * 40
        with self.assertRaisesRegex(peer_drift.DriftError, "UNBOUND_MERGE_PROBE"):
            peer_drift.classify(item)

    def test_boolean_and_ambiguous_counter_rejected(self):
        item = example()
        item["left"]["exclusive_commits"] = True
        with self.assertRaises(peer_drift.DriftError):
            peer_drift.classify(item)

    def test_untrusted_paths_and_duplicate_authority_rejected(self):
        for path in ("/tmp/private", "../secret", "tasks//state.md", "a\\b", ".", "folder/", "a/./b"):
            item = example()
            item["left"]["changed_paths"] = [path]
            with self.subTest(path=path), self.assertRaises(peer_drift.DriftError):
                peer_drift.classify(item)
        item = example()
        item["authoritative_paths"] = ["AGENTS.md", "AGENTS.md"]
        with self.assertRaises(peer_drift.DriftError):
            peer_drift.classify(item)

    def test_same_sha_with_exclusive_commits_is_inconsistent(self):
        item = example()
        item["right"]["sha"] = item["left"]["sha"]
        item["merge_probe"]["right_sha"] = item["left"]["sha"]
        with self.assertRaisesRegex(peer_drift.DriftError, "INCONSISTENT_BRANCH_IDENTITY"):
            peer_drift.classify(item)

    def test_source_evidence_only_no_identity_grant(self):
        item = example()
        outcome = peer_drift.classify(item)
        self.assertNotIn("authorized", outcome)
        self.assertNotIn("accepted", outcome)
        self.assertNotIn("updated", outcome)


if __name__ == "__main__":
    unittest.main()
