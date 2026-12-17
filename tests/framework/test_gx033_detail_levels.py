"""GX-033: 3-level output detail. Pure unit tests (no model, no external tools checkout needed) + static CLI wiring checks."""
import ast
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "clients/genx"
sys.path.insert(0, str(ROOT))
from genx_core import detail as d  # noqa: E402

CLI = ROOT / "genx_core" / "cli.py"
FIELDS = dict(status="TASK_CONTEXT_FRESHNESS_UNVERIFIED", reason="SOME_REASON", scope="sandbox-t",
              operator="op", pending="seat", receipts="work@abcd1234", done="work@abcd1234")


class ParseResolve(unittest.TestCase):
    def test_names_and_numbers(self):
        for v, lvl in [("1", 1), ("concise", 1), ("2", 2), ("normal", 2), ("3", 3), ("DETAILED", 3), (3, 3)]:
            self.assertEqual(d.parse(v), lvl)

    def test_invalid_rejected(self):
        for bad in ("0", "4", "verbose", "", "none"):
            with self.assertRaises(ValueError):
                d.parse(bad)

    def test_precedence_flag_env_config_default(self):
        self.assertEqual(d.resolve(), d.NORMAL)
        self.assertEqual(d.resolve(None, None, "3"), 3)
        self.assertEqual(d.resolve(None, "1", "3"), 1)
        self.assertEqual(d.resolve("2", "1", "3"), 2)
        self.assertEqual(d.resolve(None, "", "concise"), 1)

    def test_invalid_explicit_setting_is_an_error_not_ignored(self):
        with self.assertRaises(ValueError):
            d.resolve(None, "bogus", "3")

    def test_config_file(self):
        with tempfile.TemporaryDirectory() as t:
            self.assertIsNone(d.read_config(t))
            (Path(t) / "config.json").write_text(json.dumps({"detail": "detailed"}))
            self.assertEqual(d.resolve(None, None, d.read_config(t)), 3)
            (Path(t) / "config.json").write_text("{not json")
            with self.assertRaises(ValueError):
                d.read_config(t)


class Levels(unittest.TestCase):
    def test_ok_three_levels(self):
        kw = dict(FIELDS, checkpoint="persisted", revs="work@abcd1234")
        c, n, x = (d.message(l, "ok", **kw) for l in (1, 2, 3))
        self.assertEqual(c, "[genx] ok")
        self.assertEqual(n, "[genx] checkpoint persisted (work@abcd1234)")
        self.assertTrue(x.startswith(n) and "scope=sandbox-t" in x and "operator=op" in x)
        self.assertLess(len(c), len(n))
        self.assertLess(len(n), len(x))

    def test_failure_lengths_ordered(self):
        for kind in d.FAILURE_KINDS:
            with self.subTest(kind=kind):
                c, n, x = (d.message(l, kind, **FIELDS) for l in (1, 2, 3))
                self.assertLessEqual(len(c), len(n))
                self.assertLess(len(n), len(x))
                self.assertIn("detail:", x)
                self.assertNotIn("detail:", n)
                self.assertIn("reason=SOME_REASON", x)

    def test_default_level_is_unchanged_normal_text(self):
        self.assertIn("Possible causes", d.message(2, "blocked", **FIELDS))
        self.assertEqual(d.DEFAULT, 2)


class ErrorsNeverSuppressed(unittest.TestCase):
    MARKERS = {"partial_publication": "WARNING", "revoked_before_publish": "REVOKED", "revoked_during": "REVOKED",
               "conflict": "CONFLICT", "partial_write": "PARTIAL WRITE", "blocked": "BLOCKED"}

    def test_every_failure_kind_has_marker_at_every_level(self):
        self.assertEqual(set(self.MARKERS), set(d.FAILURE_KINDS))
        for kind, marker in self.MARKERS.items():
            for lvl in (1, 2, 3):
                with self.subTest(kind=kind, level=lvl):
                    msg = d.message(lvl, kind, **FIELDS)
                    self.assertTrue(msg.strip())
                    self.assertIn(marker, msg)
                    if kind != "partial_publication":
                        self.assertIn("WITHHELD", msg)  # withheld is always stated
                    else:
                        self.assertIn("4", msg)  # exit-code / do-not-retry warning survives concise

    def test_blocked_keeps_reason_when_concise(self):
        self.assertIn("SOME_REASON", d.message(1, "blocked", **FIELDS))

    def test_partial_write_keeps_pending_and_reconcile_when_concise(self):
        m = d.message(1, "partial_write", **FIELDS)
        self.assertIn("seat", m)
        self.assertIn("reconcile", m)

    def test_ok_message_never_used_for_failures(self):
        for kind in d.FAILURE_KINDS:
            for lvl in (1, 2, 3):
                self.assertNotEqual(d.message(lvl, kind, **FIELDS), d.message(lvl, "ok", **FIELDS))


class CliWiring(unittest.TestCase):
    """Static: die() and the gated stdout path do not depend on the detail level."""

    def setUp(self):
        self.tree = ast.parse(CLI.read_text())
        self.funcs = {n.name: n for n in ast.walk(self.tree) if isinstance(n, ast.FunctionDef)}

    def names(self, fn):
        return {n.id for n in ast.walk(self.funcs[fn]) if isinstance(n, ast.Name)}

    def test_die_and_publish_ignore_detail(self):
        for fn in ("die", "publish", "controlled_turn", "exit_code", "gate01_guard"):
            self.assertNotIn("_DETAIL", self.names(fn), fn)

    def test_report_uses_detail_module_for_all_outcomes(self):
        src = ast.get_source_segment(CLI.read_text(), self.funcs["report"])
        for kind in ["ok"] + list(d.FAILURE_KINDS):
            self.assertIn(f'"{kind}"', src, kind)
        self.assertNotIn("sys.stdout", src)

    def test_flag_registered_on_turn_commands(self):
        text = CLI.read_text()
        self.assertIn('"--detail"', text)
        self.assertIn("detail_mod.CHOICES", text)
        self.assertIn("detail_mod.resolve(", text)


if __name__ == "__main__":
    unittest.main()
