"""GATE-01 coverage checks: adapters stay tool-less, and the CLI's stdout is only written where it is gated.

Static (AST) checks; no model, no processes.
"""
import ast
import importlib
import pkgutil
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "clients/genx"
CLI = ROOT / "genx_core" / "cli.py"

# Functions allowed to write to stdout. `publish` and `report` carry the model turn (gated by the
# PreDisplayController); the cmd_* handlers only print operator metadata (init/grant/status/reconcile/chat
# banners), never model text. Anything else (turn plumbing, helpers) must stay off stdout.
TURN_WRITERS = {"publish", "report"}
OPERATOR_METADATA = {"cmd_init", "cmd_reconcile", "cmd_grant", "cmd_status", "cmd_chat", "cmd_gate01"}


def adapter_modules():
    sys.path.insert(0, str(ROOT))
    try:
        pkg = importlib.import_module("adapters")
        return [importlib.import_module(f"adapters.{m.name}") for m in pkgutil.iter_modules(pkg.__path__)]
    finally:
        sys.path.remove(str(ROOT))


def _flag_value(argv, flag):
    i = argv.index(flag)
    return argv[i + 1]


class AdapterToollessTest(unittest.TestCase):
    def test_adapters_exist(self):
        self.assertTrue(adapter_modules(), "no adapters found")

    def test_every_adapter_is_toolless(self):
        for mod in adapter_modules():
            with self.subTest(adapter=mod.__name__):
                for attr in ("NAME", "REQUIRED_BINARY"):
                    self.assertIsInstance(getattr(mod, attr, None), str, attr)
                    self.assertTrue(getattr(mod, attr))
                self.assertTrue(callable(getattr(mod, "argv", None)))
                argv = mod.argv("hello")
                self.assertEqual(argv[0], mod.REQUIRED_BINARY)
                if mod.NAME == "codex":
                    self.assertEqual(_flag_value(argv, "--sandbox"), "read-only")
                    self.assertIn("--ignore-user-config", argv)
                    disabled = {argv[i + 1] for i, a in enumerate(argv) if a == "--disable"}
                    self.assertTrue({"shell_tool", "unified_exec", "hooks", "plugins"} <= disabled)
                    self.assertEqual(argv[-1], "hello")
                else:
                    self.assertEqual(_flag_value(argv, "--tools"), "")
                    self.assertEqual(_flag_value(argv, "--setting-sources"), "")


def stdout_writers():
    """(function name, line) for every print() without file= and every sys.stdout.write/writelines."""
    tree = ast.parse(CLI.read_text())
    found = []

    def visit(node, fn):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            fn = node.name
        if isinstance(node, ast.Call):
            f = node.func
            is_print = isinstance(f, ast.Name) and f.id == "print" and not any(k.arg == "file" for k in node.keywords)
            is_write = (isinstance(f, ast.Attribute) and f.attr in ("write", "writelines")
                        and isinstance(f.value, ast.Attribute) and f.value.attr == "stdout"
                        and isinstance(f.value.value, ast.Name) and f.value.value.id == "sys")
            if is_print or is_write:
                found.append((fn, node.lineno))
        for child in ast.iter_child_nodes(node):
            visit(child, fn)

    visit(tree, "<module>")
    return found


class CliStdoutTest(unittest.TestCase):
    def test_stdout_only_in_gated_functions(self):
        writers = stdout_writers()
        self.assertTrue(any(fn == "publish" for fn, _ in writers), "publish() should be the stdout sink")
        bad = [(fn, ln) for fn, ln in writers if fn not in TURN_WRITERS | OPERATOR_METADATA]
        self.assertEqual(bad, [], f"stdout written outside publish()/report()/metadata handlers: {bad}")

    def test_turn_path_does_not_print_model_text(self):
        # the model-turn plumbing must not use the operator-metadata allowance
        for fn, ln in stdout_writers():
            if fn in OPERATOR_METADATA:
                self.assertTrue(fn.startswith("cmd_"), (fn, ln))


if __name__ == "__main__":
    unittest.main()
