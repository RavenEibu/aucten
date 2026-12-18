import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from storage_connector import validate_connector_manifest


def manifest(**settings):
    return {
        "schema_version": "wayslate-storage-connector/v1",
        "connector_id": "storage",
        "backend_type": "git",
        "root_locator": "storage",
        "approval_mode": "git_pr",
        "capabilities": dict.fromkeys(("versioning", "atomic_cas", "offline_cache",
                                      "branch_review", "binary_attachments"), False),
        "auth": {"mode": "none"},
        **settings,
    }


class StorageBoundaryTests(unittest.TestCase):
    def test_default_and_invalid_boundary(self):
        self.assertEqual([], validate_connector_manifest(manifest()))
        for invalid in ("unknown", None, ["LOCAL_ONLY"]):
            self.assertTrue(any("invalid storage_boundary" in error for error in
                                validate_connector_manifest(manifest(storage_boundary=invalid))))

    def test_cloud_only_denies_cache_and_local_backends(self):
        config = manifest(storage_boundary="CLOUD_ONLY", root_locator="https://example.invalid/storage")
        self.assertEqual([], validate_connector_manifest(config))
        config["local_cache_dir"] = ""
        config["capabilities"]["offline_cache"] = True
        for backend in ("local_fs", "obsidian_vault"):
            config["backend_type"] = backend
            self.assertEqual(3, len(validate_connector_manifest(config)))

    def test_local_only_denies_remote_locators_and_push(self):
        config = manifest(storage_boundary="LOCAL_ONLY")
        self.assertEqual([], validate_connector_manifest(config))
        self.assertTrue(validate_connector_manifest(config, push_target="ref:remote"))
        for locator in ("https://example.invalid/repo", "git@example.invalid:repo", "//host/share",
                        "file://host/share", r"\\host\share"):
            with self.subTest(locator=locator):
                self.assertTrue(validate_connector_manifest({**config, "root_locator": locator}))
        self.assertTrue(validate_connector_manifest({**config, "backend_type": "s3_compatible"}))
        self.assertEqual([], validate_connector_manifest({**config, "root_locator": r"C:\store"}))

    def test_removable_detection_can_flag_root_and_cache_independently(self):
        config = manifest(storage_boundary="NO_REMOVABLE_MEDIA", local_cache_dir="cache")
        observed = []

        def detector(candidate):
            observed.append(candidate)
            return candidate.name == "cache"

        errors = validate_connector_manifest(config, removable_detector=detector)
        self.assertEqual([Path("storage"), Path("cache")], observed)
        self.assertEqual(["NO_REMOVABLE_MEDIA forbids local_cache_dir on removable media"], errors)
        config["root_locator"] = "https://example.invalid/repo"
        observed.clear()
        validate_connector_manifest(config, removable_detector=detector)
        self.assertEqual([Path("cache")], observed)


class SeatWalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = ROOT / "modules" / "private-state" / "seat_state.py"
        spec = importlib.util.spec_from_file_location("seat_wal_reducer", path)
        cls.reducer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.reducer)

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.snapshot = self.root / "seat" / "state.json"
        self.snapshot.parent.mkdir()
        self.state = {"state_version": 0}
        self.snapshot.write_text(json.dumps(self.state), encoding="utf-8")
        self.delta = {"base_state_version": 0, "event_id": "event-1", "materiality": "MATERIAL",
                      "operations": [{"op": "SET_NEXT_ACTION", "key": None, "value": "Continue"}],
                      "observed_at": "2026-01-01T00:00:00Z"}

        def runtime(*args):
            return {}, self.snapshot, self.reducer.event_directory(self.snapshot), self.reducer.read_json(self.snapshot)

        for name, replacement in (("load_runtime", runtime), ("load_validator", lambda *args: None),
                                  ("validate_delta_for_state", lambda *args: None), ("validate", lambda *args: None)):
            patcher = patch.object(self.reducer, name, replacement)
            patcher.start()
            self.addCleanup(patcher.stop)

    def test_append_first_and_recovery_in_wal(self):
        status, state = self.reducer.apply_delta(self.root, self.delta, stop_after_event=True)
        self.assertEqual(("EVENT_COMMITTED", self.state), (status, state))
        wal = self.snapshot.parent / "wal"
        path = self.reducer.event_path(wal, 1, "event-1")
        original = path.read_bytes()
        self.assertEqual(self.state, self.reducer.read_json(self.snapshot))
        self.assertEqual(1, self.reducer.recover(self.root)["state_version"])
        self.assertEqual(original, path.read_bytes())
        self.assertFalse((self.snapshot.parent / "events").exists())

    def test_populated_legacy_log_stays_authoritative_and_split_log_fails(self):
        events = self.snapshot.parent / "events"
        events.mkdir()
        pending = self.reducer.apply_operations(self.state, self.delta)
        record = dict(record_version=1, event_id="event-1", base_state_version=0, new_state_version=1,
                      delta=self.delta, before_hash=self.reducer.digest(self.state),
                      after_hash=self.reducer.digest(pending))
        self.reducer.append_event(self.reducer.event_path(events, 1, "event-1"), record)
        next_delta = {**self.delta, "event_id": "event-2", "base_state_version": 1}
        self.assertEqual(2, self.reducer.apply_delta(self.root, next_delta)[1]["state_version"])
        self.assertEqual(2, len(list(events.glob("*.json"))))
        wal = self.snapshot.parent / "wal"
        self.assertFalse(wal.exists())
        self.reducer.append_event(self.reducer.event_path(wal, 1, "event-1"), record)
        with self.assertRaisesRegex(self.reducer.SeatStateError, "both events and wal"):
            self.reducer.recover(self.root)

    def test_file_localhost_url_treated_as_local_for_boundary(self):
        errors = validate_connector_manifest(
            manifest(
                root_locator="file://localhost/media/usb/repo",
                storage_boundary="NO_REMOVABLE_MEDIA",
            ),
            removable_detector=lambda p: "usb" in str(p),
        )
        self.assertTrue(errors)
