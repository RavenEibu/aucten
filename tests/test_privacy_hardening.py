import os
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import context_lint  # noqa: E402
from wayslate import start as start_cmd  # noqa: E402


class TestPrivacyHardening(unittest.TestCase):
    def test_context_lint_warns_on_local_user_paths_across_formats_and_ignores_urls_and_placeholders(self):
        should_warn = [
            ("unix-slash", "Unix path: /home/jdoe/secrets/file.txt\n"),
            ("unix-quoted", 'path = "/home/jdoe"\n'),
            ("mac-slash", "Mac path: /Users/maria/Documents/work\n"),
            ("win-backslash", "Win path: C:\\Users\\Carlos\\Desktop\\plan.md\n"),
            ("win-forwardslash", "Win forward: c:/users/Jdoe/docs\n"),
            ("win-json-escaped", '{"path": "C:\\\\Users\\\\Jane Doe\\\\project"}\n'),
            ("unicode-user", "Home: /home/josé/notes\n"),
        ]
        should_ignore = [
            ("synthetic-unix", "Synthetic: /home/alice/demo and /Users/user/project\n"),
            ("synthetic-win", "Synthetic: C:\\Users\\example\\repo\n"),
            ("url-home", "See https://home/news/latest for updates\n"),
            ("url-double-slash-users", "API: https://example.com//Users/docs\n"),
        ]
        for label, content in should_warn:
            with self.subTest(warn=label), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                (root / "notes.md").write_text(content, encoding="utf-8")
                findings = context_lint.check_local_user_paths(root)
                self.assertEqual(len(findings), 1, f"expected 1 warning for {label}, got {findings}")
                self.assertEqual(findings[0]["level"], "WARN")
                self.assertEqual(findings[0]["code"], "LOCAL_USER_PATH")

        for label, content in should_ignore:
            with self.subTest(ignore=label), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                (root / "notes.md").write_text(content, encoding="utf-8")
                findings = context_lint.check_local_user_paths(root)
                self.assertEqual(findings, [], f"unexpected warning for {label}: {findings}")

    def test_wayslate_check_surfaces_local_user_path_warnings_with_exit_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "AI_BOOTSTRAP.md").write_text(
                "# Bootstrap\n\nMODE = AUDIT\nEVIDENCE != AUTHORIZATION\nSee CONTEXT.toml.\n",
                encoding="utf-8",
            )
            (root / "README.md").write_text("# Demo\n", encoding="utf-8")
            (root / "context.md").write_text("Note: /home/jdoe/private/file.txt\n", encoding="utf-8")
            (root / "CONTEXT.toml").write_text(
                'version = 1\n\n[[projects]]\nid = "demo"\nlabel = "Demo"\nreadme = "README.md"\ncontext = "context.md"\n',
                encoding="utf-8",
            )
            env = dict(os.environ)
            env["PYTHONPATH"] = str(ROOT / "tools")
            proc = subprocess.run(
                [sys.executable, "-m", "wayslate", "check", str(root)],
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn("WARN LOCAL_USER_PATH", proc.stdout)

    def test_link_code_source_omits_path_on_cross_drive_error_instead_of_leaking_absolute_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ctx = root / "app-context"
            ctx.mkdir()
            toml_path = ctx / "CONTEXT.toml"
            toml_path.write_text('version = 1\n\n[[projects]]\nid = "app"\nlabel = "App"\n', encoding="utf-8")
            with mock.patch("wayslate.start.os.path.relpath", side_effect=ValueError("different drives")):
                ok = start_cmd._link_code_source(ctx, "app", Path("/home/jdoe/code/app"))
            self.assertTrue(ok)
            text = toml_path.read_text(encoding="utf-8")
            self.assertNotIn("/home/jdoe", text)
            parsed = tomllib.loads(text)
            self.assertEqual(len(parsed["sources"]), 1)
            self.assertEqual(parsed["sources"][0]["repository"], "app")
            self.assertNotIn("path", parsed["sources"][0])

    def test_historical_survey_uses_distinct_neutral_aliases(self):
        survey = (ROOT / "docs" / "batches" / "survey.md").read_text(encoding="utf-8")
        self.assertIn("`personal-context-repo`", survey)
        self.assertIn("`personal-notes-repo`", survey)
        self.assertIn("`creative-project-context`", survey)
        self.assertIn("`external-team-context`", survey)
        self.assertIn("`university-coursework-archive`", survey)


if __name__ == "__main__":
    unittest.main()
