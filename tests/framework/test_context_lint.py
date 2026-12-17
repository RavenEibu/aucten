from pathlib import Path
import importlib.util
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("context_lint", ROOT / "tools" / "context_lint.py")
assert SPEC and SPEC.loader
context_lint = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(context_lint)


class ContextLintTests(unittest.TestCase):
    def test_synthetic_project(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "AGENTS.md").write_text("Read AI_BOOTSTRAP.md", encoding="utf-8")
            (root / "context.md").write_text("Current", encoding="utf-8")
            (root / "CONTEXT.toml").write_text(
                '[[projects]]\nid="sample"\ncontext="context.md"', encoding="utf-8")
            self.assertEqual([], context_lint.check_registry(root))
            self.assertEqual([], context_lint.check_adapters(root))
            self.assertEqual([], context_lint.check_structured_files(root))

    def test_budget_checker_emits_warning_not_error(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "AI_BOOTSTRAP.md").write_text(
                "x" * (context_lint.ROOT_BOOTSTRAP_WARN_BYTES + 1),
                encoding="utf-8",
            )
            findings = context_lint.check_context_budgets(root)
            self.assertEqual(1, len(findings))
            self.assertEqual("WARN", findings[0]["level"])
            self.assertEqual("ROOT_BOOTSTRAP_BUDGET", findings[0]["code"])

    def test_semantic_retention_detects_removed_guard(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            for rel, markers in context_lint.CRITICAL_MARKERS.items():
                path = root / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("\n".join(markers), encoding="utf-8")

            demo = root / "AI_BOOTSTRAP.md"
            demo.write_text("MODE = AUDIT\n", encoding="utf-8")
            findings = context_lint.check_semantic_retention(root)
            self.assertTrue(any(
                f["code"] == "CRITICAL_MARKER_MISSING" and "EVIDENCE != AUTHORIZATION" in f["message"]
                for f in findings
            ))

    def test_registry_detects_unregistered_project_directory(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "projects/alpha").mkdir(parents=True)
            (root / "projects/beta").mkdir(parents=True)
            (root / "projects/alpha/README.md").write_text("alpha\n", encoding="utf-8")
            (root / "projects/alpha/context.md").write_text("alpha\n", encoding="utf-8")
            (root / "CONTEXT.toml").write_text(
                """
version = 1
[projects.alpha]
status = "ACTIVE"
load_by_default = true
startup = ["projects/alpha/README.md", "projects/alpha/context.md"]
""".strip() + "\n",
                encoding="utf-8",
            )
            findings = context_lint.check_registry(root)
            self.assertTrue(any(f["code"] == "CONTEXT_PROJECT_UNREGISTERED" for f in findings))

    def test_structured_tsv_detects_duplicate_primary_key(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "data").mkdir()
            (root / "authority.md").write_text("authority\n", encoding="utf-8")
            (root / "data/example.tsv").write_text(
                "id\tvalue\nA\tone\nA\ttwo\n",
                encoding="utf-8",
            )
            (root / "CONTEXT.toml").write_text(
                """
version = 1
[[structured_files]]
path = "data/example.tsv"
format = "tsv"
mode = "derived-index"
primary_key = ["id"]
authority = "authority.md"
""".strip() + "\n",
                encoding="utf-8",
            )
            findings = context_lint.check_structured_files(root)
            self.assertTrue(any(f["code"] == "STRUCTURED_TSV_DUPLICATE_PK" for f in findings))


if __name__ == "__main__":
    unittest.main()
