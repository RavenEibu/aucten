"""GX-048-050 / GX-123-128 (local GAPs): offline checkpoints, corruption, retention.

Everything runs against temp fixtures; no network is contacted (sockets are
blocked in the offline tests) and nothing outside the temp dirs is mutated.
"""
import json
import os
import shutil
import socket
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
TOOLS = ROOT / "modules/private-state"
sys.path.insert(0, str(TOOLS))

import local_state  # noqa: E402
import seat_state  # noqa: E402
from . import test_single_seat_framework  # noqa: E402


def _no_network(*_a, **_k):
    raise AssertionError("network access attempted during offline test")


class _SeatFixture(unittest.TestCase):
    """Reuse the single-seat fixture builder without re-running its tests."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        shutil.copytree(Path(__file__).with_name("fixtures"), self.root / "framework/contracts")
        (self.root / "CONTEXT.toml").write_text("version = 1\n", encoding="utf-8")
        (self.root / "framework/state").mkdir(parents=True, exist_ok=True)
        (self.root / "projects/example-project").mkdir(parents=True, exist_ok=True)
        test_single_seat_framework.SingleSeatFrameworkTests._write_fixture(self)
        self.state_path = self.root / "framework/state/seat-context.json"
        self.event_dir = self.root / "framework/state/events"

    def tearDown(self):
        self.temp.cleanup()

    delta = test_single_seat_framework.SingleSeatFrameworkTests.delta

    def events(self):
        return sorted(self.event_dir.glob("*.json"))

    def snapshot_files(self):
        return {p.name: p.read_bytes() for p in self.events()}


class OfflineCheckpointTests(_SeatFixture):
    def test_offline_checkpoints_persist_and_chain_without_network(self):
        with patch.object(socket.socket, "connect", _no_network), \
                patch.object(socket, "create_connection", _no_network):
            s1, st1 = seat_state.apply_delta(self.root, self.delta(event_id="off-1", base=0))
            s2, st2 = seat_state.apply_delta(self.root, self.delta(event_id="off-2", base=1))
        self.assertEqual((s1, s2), ("COMMITTED", "COMMITTED"))
        self.assertEqual(st2["state_version"], 2)
        self.assertEqual(len(self.events()), 2)
        on_disk = json.loads(self.state_path.read_text())
        self.assertEqual(on_disk["state_version"], 2)

    def test_unpublished_event_not_lost_when_session_dies_before_materialization(self):
        status, _ = seat_state.apply_delta(self.root, self.delta(event_id="pending"), stop_after_event=True)
        self.assertEqual(status, "EVENT_COMMITTED")
        before = self.snapshot_files()
        self.assertEqual(json.loads(self.state_path.read_text())["state_version"], 0)
        with patch.object(socket.socket, "connect", _no_network):
            state = seat_state.recover(self.root)
        self.assertEqual(state["state_version"], 1)
        self.assertEqual(self.snapshot_files(), before, "recovery must not alter or delete events")

    def test_recovery_is_idempotent(self):
        seat_state.apply_delta(self.root, self.delta(event_id="idem"), stop_after_event=True)
        first = seat_state.recover(self.root)
        second = seat_state.recover(self.root)
        self.assertEqual(first, second)
        self.assertEqual(len(self.events()), 1)

    def test_offline_replay_after_reconnect_reconciles_without_loss(self):
        # A stale writer (reconnected with old base) is rejected; the offline
        # work already committed stays intact and the retry on top succeeds.
        seat_state.apply_delta(self.root, self.delta(event_id="offline-work", base=0))
        with self.assertRaisesRegex(seat_state.SeatStateError, "STALE_WRITE"):
            seat_state.apply_delta(self.root, self.delta(event_id="remote-work", base=0))
        self.assertEqual(len(self.events()), 1)
        _, state = seat_state.apply_delta(self.root, self.delta(event_id="remote-work", base=1))
        self.assertEqual(state["state_version"], 2)
        self.assertEqual(len(self.events()), 2)

    def test_same_event_replayed_is_not_duplicated(self):
        seat_state.apply_delta(self.root, self.delta(event_id="dup"), stop_after_event=True)
        # apply_delta recovers first, so the replay is a stale write, never a 2nd event.
        with self.assertRaisesRegex(seat_state.SeatStateError, "STALE_WRITE"):
            seat_state.apply_delta(self.root, self.delta(event_id="dup"), stop_after_event=True)
        self.assertEqual(len(self.events()), 1)
        self.assertEqual(seat_state.recover(self.root)["state_version"], 1)


class CorruptionFailClosedTests(_SeatFixture):
    def _commit_two_pending(self):
        seat_state.apply_delta(self.root, self.delta(event_id="e1", base=0), stop_after_event=True)
        seat_state.recover(self.root)
        seat_state.apply_delta(self.root, self.delta(event_id="e2", base=1), stop_after_event=True)

    def _assert_fail_closed(self, pattern):
        state_before = self.state_path.read_bytes()
        events_before = self.snapshot_files()
        with self.assertRaisesRegex(seat_state.SeatStateError, pattern):
            seat_state.recover(self.root)
        self.assertEqual(self.state_path.read_bytes(), state_before, "state mutated despite failure")
        self.assertEqual(self.snapshot_files(), events_before, "events deleted/changed despite failure")

    def test_tampered_after_hash_is_detected(self):
        seat_state.apply_delta(self.root, self.delta(event_id="t"), stop_after_event=True)
        path = self.events()[0]
        rec = json.loads(path.read_text())
        rec["after_hash"] = "sha256:" + "0" * 64
        path.write_text(json.dumps(rec), encoding="utf-8")
        self._assert_fail_closed("after_hash mismatch")

    def test_tampered_before_hash_is_detected(self):
        seat_state.apply_delta(self.root, self.delta(event_id="t"), stop_after_event=True)
        path = self.events()[0]
        rec = json.loads(path.read_text())
        rec["before_hash"] = "sha256:" + "f" * 64
        path.write_text(json.dumps(rec), encoding="utf-8")
        self._assert_fail_closed("before_hash mismatch")

    def test_unparseable_event_is_detected(self):
        seat_state.apply_delta(self.root, self.delta(event_id="t"), stop_after_event=True)
        self.events()[0].write_text("{not json", encoding="utf-8")
        self._assert_fail_closed("cannot read JSON")

    def test_event_gap_is_detected(self):
        self._commit_two_pending()
        # Remove nothing: instead rewrite pending event to claim version 3 (gap).
        path = self.events()[-1]
        rec = json.loads(path.read_text())
        rec["new_state_version"] = 3
        path.write_text(json.dumps(rec), encoding="utf-8")
        self._assert_fail_closed("event gap")

    def test_divergent_events_claiming_same_version_are_detected(self):
        seat_state.apply_delta(self.root, self.delta(event_id="a"), stop_after_event=True)
        src = self.events()[0]
        twin = src.with_name("00000000000000000001-zzzzzzzzzzzzzzzz.json")
        rec = json.loads(src.read_text())
        rec["event_id"] = "b"
        twin.write_text(json.dumps(rec), encoding="utf-8")
        events_before = self.snapshot_files()
        state_before = self.state_path.read_bytes()
        with self.assertRaisesRegex(seat_state.SeatStateError, "multiple immutable events claim state version 1"):
            seat_state.recover(self.root)
        # Strictly fail-closed: duplicates are detected before any state is
        # applied, so state is byte-identical and both events are retained.
        self.assertEqual(self.state_path.read_bytes(), state_before)
        self.assertEqual(self.snapshot_files(), events_before)

    def test_event_collision_with_different_content_is_rejected(self):
        seat_state.apply_delta(self.root, self.delta(event_id="same"), stop_after_event=True)
        path = self.events()[0]
        rec = json.loads(path.read_text())
        rec["delta"]["summary"] = "tampered"
        path.write_text(json.dumps(rec), encoding="utf-8")
        before = self.snapshot_files()
        with self.assertRaises(seat_state.SeatStateError):
            seat_state.apply_delta(self.root, self.delta(event_id="same"), stop_after_event=True)
        self.assertEqual(self.snapshot_files(), before)

    def test_corrupt_current_state_fails_closed_and_keeps_events(self):
        seat_state.apply_delta(self.root, self.delta(event_id="ok"))
        events_before = self.snapshot_files()
        self.state_path.write_text("{corrupt", encoding="utf-8")
        with self.assertRaisesRegex(seat_state.SeatStateError, "cannot read JSON"):
            seat_state.recover(self.root)
        self.assertEqual(self.snapshot_files(), events_before)

    def test_state_for_other_seat_is_rejected(self):
        state = json.loads(self.state_path.read_text())
        state["seat_id"] = "intruder"
        self.state_path.write_text(json.dumps(state), encoding="utf-8")
        with self.assertRaises(seat_state.SeatStateError):
            seat_state.recover(self.root)

    def test_cli_recover_reports_fail_nonzero_on_corruption(self):
        seat_state.apply_delta(self.root, self.delta(event_id="t"), stop_after_event=True)
        path = self.events()[0]
        rec = json.loads(path.read_text())
        rec["after_hash"] = "sha256:" + "1" * 64
        path.write_text(json.dumps(rec), encoding="utf-8")
        proc = subprocess.run(
            [sys.executable, str(TOOLS / "seat_state.py"), "--root", str(self.root), "--recover", "--json"],
            text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False,
        )
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(json.loads(proc.stdout)["status"], "FAIL")
        self.assertTrue(path.exists())


class RetentionTests(_SeatFixture):
    def test_events_retained_after_materialization_and_recovery(self):
        for i in range(4):
            seat_state.apply_delta(self.root, self.delta(event_id=f"r{i}", base=i))
        seat_state.recover(self.root)
        self.assertEqual(len(self.events()), 4)

    def test_no_source_deletes_events(self):
        # Static guard: the reducer has no automatic deletion path for events.
        src = (TOOLS / "seat_state.py").read_text(encoding="utf-8")
        for needle in ("rmtree", ".unlink(", "os.remove", "os.unlink"):
            for line in src.splitlines():
                if needle in line:
                    # only the temp-file cleanup in atomic_write_json is allowed
                    self.assertIn("temp", line, f"unexpected deletion: {line.strip()}")


def _git(repo, *args):
    return subprocess.run(
        ["git", "-C", str(repo), "-c", "user.email=t@example.invalid", "-c", "user.name=t",
         "-c", "commit.gpgsign=false", *args],
        text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True,
    ).stdout.strip()


def _rmtree(path: Path) -> None:
    if not path.exists():
        return
    def _on_err(func, target, _exc):
        os.chmod(target, stat.S_IWRITE | stat.S_IREAD)
        func(target)

    if sys.version_info >= (3, 12):
        shutil.rmtree(path, onexc=_on_err)
    else:
        shutil.rmtree(path, onerror=_on_err)


class LocalGitDivergenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        base = Path(self.temp.name)
        self.remote = base / "remote.git"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(self.remote)], check=True)
        self.repo = base / "work"
        subprocess.run(["git", "clone", "-q", str(self.remote), str(self.repo)], check=True,
                       stderr=subprocess.DEVNULL)
        _git(self.repo, "checkout", "-q", "-B", "main")
        (self.repo / "a.txt").write_text("1\n")
        _git(self.repo, "add", "a.txt")
        _git(self.repo, "commit", "-q", "-m", "base")
        _git(self.repo, "push", "-q", "-u", "origin", "main")
        self.other = base / "other"
        subprocess.run(["git", "clone", "-q", str(self.remote), str(self.other)], check=True,
                       stderr=subprocess.DEVNULL)

    def tearDown(self):
        _rmtree(Path(self.temp.name))
        self.temp.cleanup()

    def test_offline_unpublished_commit_and_dirty_work_are_reported_not_lost(self):
        (self.repo / "b.txt").write_text("unpublished\n")
        _git(self.repo, "add", "b.txt")
        _git(self.repo, "commit", "-q", "-m", "offline work")
        (self.repo / "scratch.txt").write_text("wip\n")
        _rmtree(self.remote)  # connection lost: remote unreachable
        item = local_state.inspect_repo(self.repo, verify_remote=False)
        self.assertEqual(item["freshness"], "OFFLINE_LAST_KNOWN")
        self.assertTrue(item["dirty"])
        self.assertEqual(item["local_vs_upstream_ref"], {"ahead": 1, "behind": 0})
        self.assertTrue((self.repo / "b.txt").exists())
        self.assertTrue((self.repo / "scratch.txt").exists())

    def test_unreachable_remote_is_pending_validation_not_verified(self):
        _rmtree(self.remote)
        item = local_state.inspect_repo(self.repo, verify_remote=True)
        self.assertEqual(item["freshness"], "PENDING_VALIDATION")
        self.assertIn("remote_check_error", item)
        self.assertNotIn("remote_relation", item)

    def test_divergence_is_detected_and_never_resolved_automatically(self):
        (self.other / "c.txt").write_text("remote side\n")
        _git(self.other, "add", "c.txt")
        _git(self.other, "commit", "-q", "-m", "remote change")
        _git(self.other, "push", "-q", "origin", "main")
        (self.repo / "b.txt").write_text("local side\n")
        _git(self.repo, "add", "b.txt")
        _git(self.repo, "commit", "-q", "-m", "local change")
        head = _git(self.repo, "rev-parse", "HEAD")
        _git(self.repo, "fetch", "-q", "origin")
        item = local_state.inspect_repo(self.repo, verify_remote=True)
        self.assertEqual(item["freshness"], "ONLINE_VERIFIED")
        self.assertEqual(item["remote_relation"], {"ahead": 1, "behind": 1})
        self.assertEqual(_git(self.repo, "rev-parse", "HEAD"), head)  # read-only
        self.assertTrue((self.repo / "b.txt").exists())

    def test_remote_object_not_local_is_flagged(self):
        (self.other / "c.txt").write_text("x\n")
        _git(self.other, "add", "c.txt")
        _git(self.other, "commit", "-q", "-m", "remote only")
        _git(self.other, "push", "-q", "origin", "main")
        item = local_state.inspect_repo(self.repo, verify_remote=True)
        self.assertEqual(item["remote_relation"], "DIFFERENT_REMOTE_OBJECT_NOT_LOCAL")

    def test_reconnect_with_match_after_publish(self):
        (self.repo / "b.txt").write_text("x\n")
        _git(self.repo, "add", "b.txt")
        _git(self.repo, "commit", "-q", "-m", "w")
        _git(self.repo, "push", "-q", "origin", "main")
        item = local_state.inspect_repo(self.repo, verify_remote=True)
        self.assertEqual(item["remote_relation"], "MATCH")


if __name__ == "__main__":
    unittest.main()
