import json
import unittest

from tools.privacy_project import project


class ProjectionTests(unittest.TestCase):
    def project(self, record, scope="first", salt="test-key"):
        return project(record, [["abc123", "protected-one"], ["protected-two"]],
                       salt=salt, scope=scope)

    def test_provenance_and_union(self):
        ids = {"commit": "abc123" + "f" * 34, "sha256": "abc123" + "e" * 58,
               "evidence_ids": ["EV-1", "EV-2"], "evidence_id": "EV-3"}
        record = dict(ids, content="protected-one", path="protected-two", summary="safe")
        result = self.project({"evidence": [record]})["evidence"][0]
        self.assertEqual(ids, {k: result[k] for k in ids})
        self.assertEqual(result["summary"], "safe")
        self.assertEqual(result["content"], "[REDACTED]")
        self.assertNotIn("protected-", json.dumps(result))
        self.assertEqual(record["content"], "protected-one")

    def test_alias_boundaries(self):
        record = {"path": "sample"}
        self.assertEqual(self.project(record), self.project(record))
        self.assertNotEqual(self.project(record), self.project(record, scope="other"))
        self.assertNotEqual(self.project(record), self.project(record, salt="other"))

    def test_reject_untrusted_presentation_and_metadata(self):
        for bad in ({"summary": "protected-one"}, {"presentation": "PROTECTED-TWO"},
                    {"evidence_id": "EV-protected-one"}, {"commit": "protected-two"},
                    {"unknown": "protected-one"}, {"protected-two": "safe"}):
            with self.assertRaisesRegex(ValueError, "^(?!.*protected-)"):
                self.project(bad)
