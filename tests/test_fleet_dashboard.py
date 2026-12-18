import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import fleet_dashboard as fleet


@unittest.skipUnless(shutil.which("git"), "Git is required")
class FleetDashboardTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.repo = self.root / "repos" / "group" / "registered"
        self.repo.mkdir(parents=True)
        self.git("init", "-q", "-b", "main")
        self.git("commit", "--allow-empty", "-qm", "Initial commit")
        self.registry = self.root / "projects.toml"
        self.registry.write_text(
            'git_root = "repos"\n[[project]]\nid = "item"\nlabel = "Item"\ngroup = "group"\n'
            'status = "active"\npath = "group/registered"\ntruth = ["ref:source"]\nentry = "START.md"\n',
            encoding="utf-8",
        )

    def git(self, *args):
        return subprocess.run(
            ["git", "-C", str(self.repo), "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", *args],
            check=True, capture_output=True, text=True,
        ).stdout.strip()

    def test_clean_then_dirty_without_git_index_or_ref_writes(self):
        clean = fleet.dashboard(self.registry, check=True)
        self.assertTrue(clean["coverage"]["ok"])
        row = clean["projects"][0]
        self.assertEqual("ROUTE_WORK", row["classification"])
        self.assertEqual(self.git("rev-parse", "HEAD"), row["head"])
        self.assertIsNone(row["ahead"])
        (self.repo / "untracked.txt").touch()
        self.git("add", "untracked.txt")
        index = self.repo / ".git" / "index"
        before = (index.read_bytes(), index.stat().st_mtime_ns)
        dirty = fleet.dashboard(self.registry)["projects"][0]
        self.assertTrue(dirty["dirty"])
        self.assertEqual("RECONCILE_DRIFT", dirty["classification"])
        self.assertEqual(before, (index.read_bytes(), index.stat().st_mtime_ns))
        self.assertEqual(row["head"], self.git("rev-parse", "HEAD"))

    def test_ahead_behind_and_detached(self):
        self.git("branch", "tracking")
        self.git("branch", "--set-upstream-to=tracking", "main")
        self.git("commit", "--allow-empty", "-qm", "Ahead")
        self.git("switch", "tracking")
        self.git("commit", "--allow-empty", "-qm", "Behind")
        self.git("switch", "main")
        row = fleet.inspect_repo(self.repo)
        self.assertEqual((1, 1), (row["ahead"], row["behind"]))
        self.assertEqual("RECONCILE_DRIFT", row["classification"])
        self.git("switch", "--detach")
        self.assertIsNone(fleet.inspect_repo(self.repo)["branch"])

    def test_verify_missing_and_unregistered_worktree(self):
        missing = self.repo
        unregistered = missing.with_name("unregistered")
        missing.rename(unregistered)
        report = fleet.dashboard(self.registry, check=True)
        self.assertEqual("VERIFY_MISSING", report["projects"][0]["classification"])
        self.assertEqual([str(missing)], report["coverage"]["missing"])
        self.assertEqual([str(unregistered)], report["coverage"]["unregistered"])
        self.assertFalse(report["coverage"]["ok"])

    def test_nested_directory_is_not_a_worktree_root(self):
        inner = self.repo / "inner"
        inner.mkdir()
        self.assertEqual("VERIFY_MISSING", fleet.inspect_repo(inner)["classification"])

    def test_coverage_recognizes_linked_worktrees_and_bare_repositories(self):
        linked = self.repo.with_name("linked")
        bare = self.repo.with_name("bare.git")
        fake = self.repo.with_name("fake")
        (fake / ".git").mkdir(parents=True)
        self.git("worktree", "add", "-qb", "linked", str(linked))
        self.git("clone", "-q", "--bare", str(self.repo), str(bare))
        report = fleet.dashboard(self.registry, check=True)
        self.assertEqual(sorted([str(linked), str(bare)]), report["coverage"]["unregistered"])
        self.assertEqual("ROUTE_WORK", fleet.inspect_repo(bare)["classification"])
        self.assertIsNone(fleet.inspect_repo(bare)["dirty"])
