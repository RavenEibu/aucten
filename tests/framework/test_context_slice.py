import argparse
import hashlib
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from tools.wayslate import slice_cmd
from tools.context_slice import BudgetExceededError, SliceError, outline_file, parse_sections, slice_lines, slice_sections

SAMPLE = """---
task: demo-slice
title: Long Capsule Demo
status: active
snapshot: 2026-12-17
---

# Long Capsule

Intro line.

## GOAL

Ship deterministic slicing without silent truncation.

```sh
# Not a heading inside fenced code
echo "hello"
```

## CURRENT

Summary of current state.

### Notes

Current notes body.

## NEXT

### Notes

Next notes body.

~~~python
# Also not a heading
x = 1
~~~
"""


class ContextSliceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.doc = self.root / "capsule.md"
        self.doc.write_text(SAMPLE, encoding="utf-8")

    def test_parse_ignores_frontmatter_and_fences(self):
        sections = parse_sections(SAMPLE)
        titles = [s["title"] for s in sections]
        self.assertEqual(titles, ["Long Capsule", "GOAL", "CURRENT", "Notes", "NEXT", "Notes"])
        self.assertEqual(sections[3]["path"], "Long Capsule > CURRENT > Notes")
        self.assertEqual(sections[5]["path"], "Long Capsule > NEXT > Notes")

    def test_outline_and_literal_section_slicing(self):
        out = outline_file(self.doc)
        self.assertEqual(out["mode"], "outline")
        self.assertEqual(len(out["outline"]), 6)

        sliced = slice_sections(self.doc, ["goal"])
        sec = sliced["sections"][0]
        self.assertEqual(sec["title"], "GOAL")
        self.assertIn("Ship deterministic slicing", sec["content"])
        self.assertIn("# Not a heading inside fenced code", sec["content"])
        self.assertEqual(sec["sha256"], hashlib.sha256(sec["content"].encode("utf-8")).hexdigest())

    def test_shallow_section_excludes_children(self):
        full = slice_sections(self.doc, ["CURRENT"], shallow=False)["sections"][0]
        shallow = slice_sections(self.doc, ["CURRENT"], shallow=True)["sections"][0]
        self.assertIn("### Notes", full["content"])
        self.assertNotIn("### Notes", shallow["content"])
        self.assertIn("Summary of current state.", shallow["content"])

    def test_ambiguous_section_fails_closed_and_path_or_index_resolves(self):
        with self.assertRaises(SliceError) as ctx:
            slice_sections(self.doc, ["Notes"])
        self.assertEqual(ctx.exception.code, "SECTION_AMBIGUOUS")

        by_path = slice_sections(self.doc, ["Long Capsule > NEXT > Notes"])["sections"][0]
        self.assertIn("Next notes body.", by_path["content"])

        by_index = slice_sections(self.doc, ["#4"])["sections"][0]
        self.assertIn("Current notes body.", by_index["content"])

    def test_budget_refuses_silent_truncation(self):
        with self.assertRaises(BudgetExceededError) as ctx:
            slice_sections(self.doc, ["Long Capsule"], max_bytes=40)
        self.assertEqual(ctx.exception.code, "SLICE_BUDGET_EXCEEDED")
        self.assertTrue(len(ctx.exception.details["sub_outline"]) >= 4)

    def test_line_range_slice(self):
        res = slice_lines(self.doc, "8:10")
        self.assertEqual(res["start_line"], 8)
        self.assertEqual(res["end_line"], 10)
        self.assertIn("# Long Capsule", res["content"])
        self.assertIn("Intro line.", res["content"])

        with self.assertRaises(SliceError):
            slice_lines(self.doc, "10:5")
        with self.assertRaises(SliceError):
            slice_lines(self.doc, "1:999")

    def test_cli_integration(self):
        parser = argparse.ArgumentParser()
        slice_cmd.register(parser.add_subparsers())

        args = parser.parse_args(["slice", str(self.doc), "--outline", "--json"])
        with redirect_stdout(io.StringIO()) as out:
            self.assertEqual(args.run(args), 0)
        self.assertEqual(len(json.loads(out.getvalue())["outline"]), 6)

        args = parser.parse_args(["slice", str(self.doc), "--section", "GOAL", "--section", "#6", "--json"])
        with redirect_stdout(io.StringIO()) as out:
            self.assertEqual(args.run(args), 0)
        data = json.loads(out.getvalue())
        self.assertEqual([s["title"] for s in data["sections"]], ["GOAL", "Notes"])

        args = parser.parse_args(["slice", str(self.doc), "--section", "Long Capsule", "--max-bytes", "20"])
        with redirect_stderr(io.StringIO()) as err:
            self.assertEqual(args.run(args), 3)
        self.assertIn("SLICE_BUDGET_EXCEEDED", err.getvalue())


if __name__ == "__main__":
    unittest.main()
