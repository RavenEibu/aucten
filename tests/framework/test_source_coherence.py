import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("source_coherence", ROOT / "tools/source_coherence.py")
sc = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(sc)


def git(repo: Path, *args: str) -> str:
    proc = subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        capture_output=True,
        text=True,
    )
    return proc.stdout.strip()


class SourceCoherenceTests(unittest.TestCase):
    def make_repo(self) -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        repo = Path(tmp.name)
        git(repo, "init")
        git(repo, "config", "user.email", "test@example.invalid")
        git(repo, "config", "user.name", "Test User")
        (repo / "README.md").write_text("base\n", encoding="utf-8")
        git(repo, "add", "README.md")
        git(repo, "commit", "-m", "base")
        return repo

    def configure_split_origin(self, repo: Path) -> None:
        git(repo, "remote", "add", "origin", "ssh://mirror.example.invalid/repo.git")
        git(repo, "remote", "set-url", "--push", "origin", "ssh://authority.example.invalid/repo.git")

    def test_split_fetch_push_is_observed_not_normalized(self):
        repo = self.make_repo()
        self.configure_split_origin(repo)
        snap = sc.inspect_repository(repo)
        self.assertEqual(snap["remote"]["topology"], "SPLIT_FETCH_PUSH")
        self.assertEqual(snap["remote"]["effective_fetch_urls"], ["ssh://mirror.example.invalid/repo.git"])
        self.assertEqual(snap["remote"]["effective_push_urls"], ["ssh://authority.example.invalid/repo.git"])
        self.assertIn("FETCH_TRANSPORT_DIFFERS_FROM_PUSH_SURFACE", snap["observations"])

    def test_remote_mutation_requires_explicit_surface_role(self):
        repo = self.make_repo()
        self.configure_split_origin(repo)
        snap = sc.inspect_repository(repo)
        blocked = sc.plan_action(snap, "DELETE_REMOTE_REF")
        self.assertEqual(blocked["status"], "BLOCK")
        self.assertIn("EXPLICIT_REMOTE_ROLE_REQUIRED", blocked["reasons"])

        push = sc.plan_action(snap, "DELETE_REMOTE_REF", target_role="PUSH_SURFACE")
        self.assertEqual(push["status"], "PASS")
        self.assertEqual(push["target_urls"], ["ssh://authority.example.invalid/repo.git"])
        self.assertFalse(push["authorization_granted"])

        fetch = sc.plan_action(snap, "DELETE_REMOTE_REF", target_role="FETCH_SURFACE")
        self.assertEqual(fetch["status"], "PASS")
        self.assertEqual(fetch["target_urls"], ["ssh://mirror.example.invalid/repo.git"])

    def test_dirty_checkout_blocks_destructive_local_reconciliation(self):
        repo = self.make_repo()
        self.configure_split_origin(repo)
        (repo / "README.md").write_text("local material delta\n", encoding="utf-8")
        (repo / "untracked.txt").write_text("evidence\n", encoding="utf-8")
        snap = sc.inspect_repository(repo)
        self.assertEqual(snap["worktree"]["state"], "DIRTY")
        self.assertEqual(snap["worktree"]["tracked_dirty"], 1)
        self.assertEqual(snap["worktree"]["untracked"], 1)
        plan = sc.plan_action(snap, "DESTRUCTIVE_LOCAL_RECONCILE")
        self.assertEqual(plan["status"], "BLOCK")
        self.assertIn("PRESERVE_LOCAL_DELTA_BEFORE_DESTRUCTIVE_RECONCILIATION", plan["reasons"])

    def test_missing_upstream_stays_unresolved(self):
        repo = self.make_repo()
        self.configure_split_origin(repo)
        snap = sc.inspect_repository(repo)
        self.assertIsNone(snap["remote"]["upstream"])
        self.assertIn("UPSTREAM_UNRESOLVED", snap["observations"])
        plan = sc.plan_action(snap, "DESTRUCTIVE_LOCAL_RECONCILE")
        self.assertEqual(plan["status"], "BLOCK")
        self.assertIn("UPSTREAM_UNRESOLVED", plan["reasons"])

    def test_url_rewrite_is_observed(self):
        repo = self.make_repo()
        self.configure_split_origin(repo)
        git(repo, "config", "url.ssh://actual.example.invalid/.insteadOf", "mirror:")
        snap = sc.inspect_repository(repo)
        self.assertIn("URL_REWRITE_CONFIG_PRESENT", snap["observations"])
        self.assertTrue(any("insteadof" in row.lower() for row in snap["remote"]["url_rewrites"]))

    def test_explicit_endpoint_is_separate_from_remote_name(self):
        repo = self.make_repo()
        snap = sc.inspect_repository(repo)
        plan = sc.plan_action(
            snap,
            "DELETE_REMOTE_REF",
            target_role="EXPLICIT_ENDPOINT",
            explicit_url="ssh://mirror.example.invalid/repo.git",
        )
        self.assertEqual(plan["status"], "PASS")
        self.assertEqual(plan["target_urls"], ["ssh://mirror.example.invalid/repo.git"])

    def test_fetch_without_remote_fails_closed(self):
        repo = self.make_repo()
        snap = sc.inspect_repository(repo)
        plan = sc.plan_action(snap, "FETCH")
        self.assertEqual(plan["status"], "BLOCK")
        self.assertIn("REMOTE_MISSING", plan["reasons"])


if __name__ == "__main__":
    unittest.main()
