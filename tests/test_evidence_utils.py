import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from partition_evidence import partition_evidence, verify_partition
from structured_index_check import check_indexes


class EvidencePartitionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.source = self.root / "source.json"
        self.target = self.root / "partition"

    def test_byte_bound_exact_records_and_readback(self):
        records = ['{"label":"résumé"}', "123.45678901234567890123456789", '{"duplicate":1,"duplicate":2}']
        self.source.write_text("[\n" + ",\n".join(records) + "\n]", encoding="utf-8")
        manifest = partition_evidence(self.source, self.target, max_bytes=40, max_records=1)
        self.assertEqual(3, manifest["record_count"])
        self.assertEqual(manifest, verify_partition(self.target, source=self.source))
        for value, entry in zip(records, manifest["chunks"]):
            data = (self.target / entry["file"]).read_bytes()
            self.assertLessEqual(len(data), 40)
            self.assertEqual(f"[{value}]\n".encode(), data)

    def test_block_boundary_in_a_number_and_empty_array(self):
        padding = " " * (65536 - 3)
        self.source.write_text(f"[{padding}12e3,0]", encoding="utf-8")
        manifest = partition_evidence(self.source, self.target)
        self.assertEqual(b"[12e3,\n0]\n", (self.target / manifest["chunks"][0]["file"]).read_bytes())
        self.source.write_text("[]", encoding="utf-8")
        empty = partition_evidence(self.source, self.root / "empty")
        self.assertEqual([], empty["chunks"])

    def test_reject_malformed_input_and_oversized_records(self):
        for data, limit in (("[1,]", 100), ("[1] extra", 100), ("{}", 100),
                            ('["a long record"]', 4), ("[NaN]", 100)):
            with self.subTest(data=data):
                self.source.write_text(data, encoding="utf-8")
                with self.assertRaises(ValueError):
                    partition_evidence(self.source, self.target, max_bytes=limit)
                self.assertFalse(self.target.exists())

    def test_jsonl_and_corrupt_chunk(self):
        self.source.write_text('{"key":1}\n\n{"key":2}\n', encoding="utf-8")
        manifest = partition_evidence(self.source, self.target, input_format="jsonl")
        self.assertEqual(manifest, verify_partition(self.target, source=self.source, input_format="jsonl"))
        chunk = self.target / manifest["chunks"][0]["file"]
        chunk.write_bytes(chunk.read_bytes().replace(b":1", b":3"))
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            verify_partition(self.target)


class StructuredIndexTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def write(self, name, value):
        (self.root / name).write_text(value, encoding="utf-8")

    def test_all_formats_with_header_and_multiline_records(self):
        samples = {
            "rows.csv": 'id,value\n1,"whole\nfield"\n2,plain\n',
            "rows.tsv": "id\tvalue\n1\tfirst\n2\tsecond\n",
            "rows.jsonl": '{"id":1}\n\n{"id":2}\n',
            "rows.md": "| ID | Text |\n| --- | :---: |\n| 1 | left \\| right |\n| 2 | both |\n\n"
                       "```\nID | Text\n--- | ---\n3 | example\n```\n",
        }
        for name, value in samples.items():
            self.write(name, value)
        self.write("CONTEXT.toml", "\n".join(
            f'[[structured_indexes]]\npath = "{name}"\nrow_count = 2\n' for name in samples
        ))
        self.assertEqual([2] * 4, [finding["actual"] for finding in check_indexes(self.root)])
        self.assertFalse(any(finding["error"] for finding in check_indexes(self.root)))

    def test_invalid_shape_count_path_and_row(self):
        self.write("row.csv", "id,label\n1,item\n")
        self.write("bad.tsv", "id\tlabel\n1\n")
        entries = [{"path": "row.csv", "row_count": 2}, {"path": "bad.tsv", "row_count": 1},
                   {"path": "../escape.md", "row_count": 1}, {"path": "absent.csv", "row_count": True}]
        findings = check_indexes(self.root, {"structured_indexes": entries})
        self.assertEqual(1, findings[0]["actual"])
        for keyword, finding in zip(("expected", "width", "escapes", "non-negative"), findings):
            self.assertIn(keyword, finding["error"])

    def test_legacy_structured_files_can_declare_expected_rows(self):
        self.write("items.jsonl", json.dumps({"id": 1}) + "\n")
        findings = check_indexes(self.root, {"structured_files": [
            {"path": "legacy.json"},
            {"path": "items.jsonl", "format": "jsonl", "expected_rows": 1},
        ]})
        self.assertEqual([{"path": "items.jsonl", "expected": 1, "actual": 1, "error": None}], findings)
