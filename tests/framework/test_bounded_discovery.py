import tempfile
import unittest
from pathlib import Path

from tools.bounded_discovery import discover


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "approved"
        self.root.mkdir()

    def test_approved_only_and_link_loop(self):
        outside = self.root.parent / "other"
        outside.mkdir()
        (outside / "CONTEXT.toml").touch()
        for name, target in (("loop", self.root), ("escape", outside)):
            try:
                (self.root / name).symlink_to(target, target_is_directory=True)
            except OSError:
                self.skipTest("symlinks unavailable")
        result = discover(self.root)
        self.assertEqual(result["state"], "UNKNOWN")
        self.assertEqual(result["candidates"], [])
        for root in ("", self.root / "..", self.root / "escape", self.root / "loop"):
            with self.assertRaises(ValueError):
                discover(root)

    def test_limits_are_hard_and_absence_is_unknown(self):
        for name in ("z", "a"):
            child = self.root / name
            child.mkdir()
            (child / "AI_BOOTSTRAP.md").touch()
        for limits in ({"max_depth": 0}, {"max_files": 1}, {"max_files": 3}):
            result = discover(self.root, **limits)
            self.assertEqual(result["state"], "TRUNCATED")
            self.assertEqual(result["unobserved"], "UNKNOWN")
            self.assertLessEqual(result["visited"], limits.get("max_files", 1000))
        self.assertEqual([c["path"] for c in discover(self.root)["candidates"]], ["a", "z"])
        for limits in ({"max_depth": -1}, {"max_files": 0}, {"max_files": 100001}):
            with self.assertRaises(ValueError):
                discover(self.root, **limits)

    def test_oversized_directory_exhausts_global_budget(self):
        for name in ("a", "b"):
            child = self.root / name
            child.mkdir()
            for marker in ("CONTEXT.toml", "AI_BOOTSTRAP.md"):
                (child / marker).touch()
        result = discover(self.root, max_files=3)
        self.assertEqual(result["visited"], 3)
        self.assertEqual(result["candidates"], [])
        self.assertEqual(result["state"], "TRUNCATED")

    def test_git_identity_without_vcs_traversal(self):
        git = self.root / ".git"
        refs = git / "refs" / "heads"
        refs.mkdir(parents=True)
        (refs / "CONTEXT.toml").touch()
        (refs / "main").write_bytes(b"a" * 40)
        head = git / "HEAD"
        head.write_bytes(b"ref: refs/heads/main\n")
        result = discover(self.root)
        self.assertEqual(result["visited"], 1)
        self.assertEqual(result["candidates"], [{"path": ".", "markers": [".git"], "commit": "a"*40}])
        for body in (b"ref: refs/../../outside", b"a"*513):
            head.write_bytes(body)
            self.assertEqual(discover(self.root)["candidates"][0]["commit"], "UNKNOWN")
        self.assertEqual(list(self.root.iterdir()), [git])
