"""E0.8 synthetic output contract/negative citation unit tests only."""
import copy
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from synthetic_answer_citation_gate import SCHEMA, check_packet


class SyntheticAnswerCitationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="generic-e08-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        file = self.root / "docs/current.md"
        file.parent.mkdir(parents=True)
        file.write_text("# Synthetic case\n## Claim\n88010001 UNKNOWN EventReader dispatch.\n", encoding="utf-8")
        self.allowed = {"docs/current.md"}
        self.claim = {"claim_id": "C01", "text": "88010001 dispatch UNKNOWN", "layer": "SOURCE",
                      "status": "UNKNOWN", "identifiers": ["88010001"], "polarity": "UNKNOWN",
                      "citation": {"path": "docs/current.md", "file_sha256": hashlib.sha256(file.read_bytes()).hexdigest(),
                                   "line_start": 3, "line_end": 3,
                                   "verbatim_quote": "88010001 UNKNOWN EventReader dispatch.", "visibility": "ACTIVE"}}
        self.packet = {"schema": SCHEMA, "data_class": "FULLY_SYNTHETIC", "claims": [self.claim]}

    def outcome(self, mutator=None):
        packet = copy.deepcopy(self.packet)
        if mutator:
            mutator(packet)
        return check_packet(self.root, packet, self.allowed)

    def test_literal_evidence_requires_semantic_review(self):
        result = self.outcome()
        self.assertEqual(result["status"], "REVIEW_REQUIRED")
        self.assertTrue(result["claims"][0]["literal_quote_present"])
        self.assertEqual(result["semantic_support"], "NOT_EVALUATED")
        self.assertFalse(result["source_ref_verified"])
        self.assertFalse(result["eligible_for_promotion"])

    def test_real_runtime_claim_never_proven_by_source_quote(self):
        for layer in ("DEPLOYMENT", "ACTIVE_RUNTIME", "RUNTIME_EFFECT"):
            with self.subTest(layer=layer):
                self.assertEqual(self.outcome(lambda p: p["claims"][0].update(layer=layer))["reason"],
                                 "HIGHER_LAYER_REQUIRES_EXTERNAL_EVIDENCE_GATE")

    def test_untrusted_confirmed_status_rejected(self):
        self.assertEqual(self.outcome(lambda p: p["claims"][0].update(status="CONFIRMED"))["status"], "BLOCKED")

    def test_exact_identifier_missing_from_text_rejected(self):
        self.assertEqual(self.outcome(lambda p: p["claims"][0].update(text="88010002 dispatch UNKNOWN"))["reason"],
                         "EXACT_IDENTIFIER_ANCHOR_MISSING")

    def test_exact_identifier_missing_from_quote_rejected(self):
        self.assertEqual(self.outcome(lambda p: p["claims"][0]["citation"].update(verbatim_quote="UNKNOWN EventReader dispatch."))["reason"],
                         "EXACT_IDENTIFIER_ANCHOR_MISSING")

    def test_nonverbatim_quote_rejected(self):
        self.assertEqual(self.outcome(lambda p: p["claims"][0]["citation"].update(verbatim_quote="88010001 confirmed"))["reason"],
                         "VERBATIM_QUOTE_NOT_IN_RANGE")

    def test_stale_hash_rejected(self):
        (self.root / "docs/current.md").write_text("# changed\n")
        self.assertEqual(self.outcome()["reason"], "STALE_SOURCE_SHA256")

    def test_unauthorized_other_project_rejected(self):
        self.assertEqual(self.outcome(lambda p: p["claims"][0]["citation"].update(path="other/current.md"))["reason"],
                         "INVALID_OR_UNAUTHORIZED_CITATION")

    def test_symlink_denied(self):
        file = self.root / "docs/current.md"
        other = self.root / "docs/copy.md"
        other.write_bytes(file.read_bytes())
        file.unlink()
        file.symlink_to(other)
        self.assertEqual(self.outcome()["reason"], "SYMLINK_SOURCE_DENIED")

    def test_historical_only_denied(self):
        self.assertEqual(self.outcome(lambda p: p["claims"][0]["citation"].update(visibility="HISTORICAL_ONLY"))["status"],
                         "BLOCKED")

    def test_bad_line_range_denied(self):
        self.assertEqual(self.outcome(lambda p: p["claims"][0]["citation"].update(line_start=90, line_end=99))["reason"],
                         "CITATION_LINE_RANGE_OUTSIDE_SOURCE")

    def test_duplicate_claim_ids_denied(self):
        result = self.outcome(lambda p: p["claims"].append(copy.deepcopy(p["claims"][0])))
        self.assertEqual(result["reason"], "INVALID_CLAIM_SHAPE")

    def test_contradictory_labels_never_certified(self):
        def change(p):
            second = copy.deepcopy(p["claims"][0])
            second["claim_id"] = "C02"
            second["polarity"] = "REFUTE"
            p["claims"][0]["polarity"] = "SUPPORT"
            p["claims"].append(second)
        self.assertEqual(self.outcome(change)["reason"], "CONFLICTING_SYNTHETIC_POLARITY_ANNOTATIONS")

    def test_non_synthetic_input_denied(self):
        self.assertEqual(self.outcome(lambda p: p.update(data_class="REAL"))["status"], "BLOCKED")

    def test_empty_or_invalid_authorized_paths_denied(self):
        self.assertEqual(check_packet(self.root, self.packet, set())["status"], "BLOCKED")
        self.assertEqual(check_packet(self.root, self.packet, {"../secret"})["status"], "BLOCKED")


if __name__ == "__main__":
    unittest.main()
