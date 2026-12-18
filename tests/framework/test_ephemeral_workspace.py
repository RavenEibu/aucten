import argparse
import hashlib
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from wayslate import clean


class EphemeralWorkspace(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.dict(os.environ, WAYSLATE_HOME=str(root), WAYSLATE_HUMAN="owner"))
        self.source = root / "ephemeral/owner/item"
        self.destination = root / "promoted/owner/item"
        self.source.parent.mkdir(parents=True)
        self.source.write_bytes(b"data")
        self.path = root / ".wayslate-state/ephemeral.json"
        self.path.parent.mkdir()
        self.entry = dict(path="item", sha256=hashlib.sha256(b"data").hexdigest(), disposition="DELETE_NOW")
        self.manifest = dict(version=1, owner="owner", entries=[self.entry])
        self.parser = argparse.ArgumentParser()
        clean.register(self.parser.add_subparsers())

    def invoke(self, flag="--apply"):
        self.path.write_text(json.dumps(self.manifest))
        args = self.parser.parse_args(["clean", flag])
        with redirect_stdout(io.StringIO()) as output:
            self.assertEqual(args.run(args), 0)
        return json.loads(output.getvalue())

    def test_plan_never_deletes(self):
        self.assertEqual(self.invoke("--plan"), [self.entry])
        self.assertTrue(self.source.exists())

    def test_active_retained(self):
        self.entry["disposition"] = "RETAIN_ACTIVE"
        self.invoke()
        self.assertTrue(self.source.exists())

    def test_delete_only_exact_file(self):
        sibling = self.source.with_name("item-extra")
        sibling.write_bytes(b"data")
        self.invoke()
        self.assertFalse(self.source.exists())
        self.assertTrue(sibling.exists())

    def test_promote_with_readback(self):
        self.entry["disposition"] = "PROMOTE_THEN_DELETE"
        self.invoke()
        self.assertEqual(self.destination.read_bytes(), b"data")
        self.assertFalse(self.source.exists())

    def test_failed_readback_and_conflict(self):
        self.entry["disposition"] = "PROMOTE_THEN_DELETE"
        original = Path.read_bytes
        with patch.object(Path, "read_bytes", lambda path: b"bad" if path.resolve() == self.destination.resolve() else original(path)):
            with self.assertRaisesRegex(ValueError, "changed"):
                self.invoke()
        self.assertTrue(self.source.exists())
        self.destination.write_bytes(b"other")
        with self.assertRaisesRegex(ValueError, "unknown"):
            self.invoke()
        self.assertEqual(self.destination.read_bytes(), b"other")
        self.assertTrue(self.source.exists())

    def test_unknown_stops_whole_plan(self):
        self.source.with_name("extra").write_bytes(b"data")
        self.manifest["entries"].append(dict(self.entry, path="extra", disposition="UNKNOWN_DO_NOT_DELETE"))
        with self.assertRaisesRegex(ValueError, "unknown"):
            self.invoke()
        self.assertTrue(self.source.exists())

    def test_changed_or_wrong_owner(self):
        self.source.write_bytes(b"new")
        self.assertEqual(self.invoke("--plan")[0]["disposition"], "UNKNOWN_DO_NOT_DELETE")
        self.manifest["owner"] = "other"
        with self.assertRaisesRegex(ValueError, "owner"):
            self.invoke()
        self.assertTrue(self.source.exists())

    def test_escapes_and_aliases(self):
        self.source.with_name("link").symlink_to(self.source)
        for value in ("../owner/item", "link", str(self.source), "./item"):
            self.entry["path"] = value
            with self.assertRaisesRegex(ValueError, "unknown"):
                self.invoke()
        self.assertTrue(self.source.exists())
