import argparse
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
from wayslate import thread


class Threads(unittest.TestCase):
    def setUp(self):
        root = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.dict(os.environ, WAYSLATE_HOME=root))
        self.parser = argparse.ArgumentParser()
        thread.register(self.parser.add_subparsers())
        self.key = self.invoke("start", "--title", "initial")["thread_id"]

    def invoke(self, action, *argv, project="project", context="context"):
        args = self.parser.parse_args(["thread", action, "--project", project,
                                       "--work-context", context, *argv])
        with redirect_stdout(io.StringIO()) as output:
            self.assertEqual(args.run(args), 0)
        return json.loads(output.getvalue())

    def test_pause_block_resume(self):
        self.assertEqual(self.invoke("pause", self.key)["status"], "PAUSED")
        self.assertEqual(self.invoke("resume", self.key)["thread_id"], self.key)
        self.assertEqual(self.invoke("block", self.key, "--summary", "waiting")["status"], "BLOCKED")
        self.assertEqual(self.invoke("resume", self.key)["status"], "ACTIVE")

    def test_fork_dependencies_and_join(self):
        child = self.invoke("fork", self.key, "--title", "child", "--depends-on", self.key)
        self.assertEqual(child["dependencies"], [self.key])
        self.assertEqual(child["events"][0]["related"], self.key)
        for target, summary in ((self.key, " "), (child["thread_id"], "self")):
            with self.assertRaises(ValueError):
                self.invoke("join", child["thread_id"], "--target", target, "--summary", summary)
        joined = self.invoke("join", child["thread_id"], "--target", self.key, "--summary", "verified")
        self.assertEqual(joined["status"], "JOINED")
        for item in self.invoke("list"):
            self.assertEqual(item["events"][-1]["summary"], "verified")

    def test_superseded_history(self):
        new = self.invoke("start", "--title", "replacement")
        result = self.invoke("supersede", self.key, "--target", new["thread_id"], "--summary", "updated")
        self.assertEqual(result["status"], "SUPERSEDED")
        with self.assertRaises(ValueError):
            self.invoke("resume", self.key)
        self.assertEqual(len(self.invoke("list")), 2)

    def test_scope(self):
        self.assertEqual(self.invoke("list", project="other"), [])
        self.assertEqual(self.invoke("list", context="other"), [])
        with self.assertRaises(ValueError):
            self.invoke("start", "--title", "other", "--depends-on", self.key, context="other")
