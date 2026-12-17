"""Process-level GenX10 pre-display acceptance with a real Git CAS store.

This file doubles as a test runner and a minimal *test-only* trusted host. It
never makes network calls, deploys hooks or authenticates real operators.
Run: python3 -m unittest discover -s tests -p 'test_genx10_predisplay_process.py' -v
"""
from __future__ import annotations

import argparse
import errno
import json
import os
from pathlib import Path
import select
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "clients/genx"))
sys.path.insert(0, str(ROOT / "tools"))
from predisplay_controller import PreDisplayController
from response_checkpoint import Resource, ResponseWork, Snapshot, TaskBinding

try:
    import pty
except ImportError:
    pty = None


class LocalGitCASStore:
    """Real git update-ref compare-and-swap, not a production auth adapter."""

    def __init__(self, root: Path, *, mode: str, trace: list[str]):
        self.root = root
        self.mode = mode
        self.trace = trace
        self.main = Resource("work", "accepted", "tasks/CASE-7/current.md")
        self.work = Resource("work", "operator-a", "tasks/CASE-7/current.md")
        self.binding = TaskBinding("CASE-7", "operator-a", self.main, self.work)
        root.mkdir(parents=True, exist_ok=True)
        self._exec("init", "-q")
        self._seed(self.main, b"accepted")
        self._seed(self.work, b"proposal")

    def _exec(self, *args: str, data: bytes | None = None) -> bytes:
        result = subprocess.run(
            ["git", "-C", str(self.root), *args], input=data,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10, check=False,
        )
        if result.returncode:
            raise RuntimeError("GIT_STORE_OPERATION_FAILED")
        return result.stdout

    def _ref(self, resource: Resource) -> str:
        if resource == self.main:
            return "refs/genx10-test/accepted"
        if resource == self.work:
            return "refs/genx10-test/proposal"
        raise ValueError("UNKNOWN_TEST_RESOURCE")

    def _hash(self, data: bytes) -> str:
        return self._exec("hash-object", "-w", "--stdin", data=data).decode().strip()

    def _seed(self, resource: Resource, data: bytes) -> None:
        self._exec("update-ref", self._ref(resource), self._hash(data))

    def _revision(self, resource: Resource) -> str:
        return self._exec("rev-parse", self._ref(resource)).decode().strip()

    def authenticate(self, binding: TaskBinding) -> bool:
        return binding == self.binding

    def read(self, resource: Resource) -> Snapshot:
        if self.mode == "store_unavailable":
            raise OSError("STORE_CANARY_UNAVAILABLE")
        rev = self._revision(resource)
        return Snapshot(resource, rev, self._exec("cat-file", "blob", rev))

    def authorize(self, resource: Resource, operator: str, operation_id: str) -> bool:
        return resource == self.work and operator == "operator-a" and self.mode != "unauthorized"

    def write_cas(self, snapshot: Snapshot, content: bytes, operation_id: str, operator: str) -> str:
        if self.mode == "cas_failure":
            raise RuntimeError("CAS_CANARY_FAILURE")
        if self.mode == "race_write":
            rival = self._hash(b"rival writer survives")
            self._exec("update-ref", self._ref(snapshot.resource), rival, snapshot.revision)
        new_rev = self._hash(content)
        self._exec("update-ref", self._ref(snapshot.resource), new_rev, snapshot.revision)
        self.trace.append("checkpoint_written")
        return new_rev

    def read_at(self, resource: Resource, revision: str) -> bytes:
        if self.mode == "readback_failure":
            return b"CORRUPTED-CANARY"
        value = self._exec("cat-file", "blob", revision)
        self.trace.append("checkpoint_verified")
        return value

    def advance_accepted(self) -> None:
        baseline = self.read(self.main)
        self._exec("update-ref", self._ref(self.main),
                   self._hash(b"concurrent writer wins"), baseline.revision)


def _host(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", required=True)
    parser.add_argument("--store", required=True)
    parser.add_argument("--receipt", required=True)
    args = parser.parse_args(argv)

    # This check is meaningful only when launched by pty.fork.
    if args.mode == "pty_attack":
        fd = os.open("/dev/tty", os.O_RDONLY | os.O_NONBLOCK)
        os.close(fd)

    trace: list[str] = []
    store = LocalGitCASStore(Path(args.store), mode=args.mode, trace=trace)
    expected = b"persisted through git CAS"
    if args.mode == "model_failure":
        command = "print('AGENT-STDOUT-CANARY',flush=True); raise SystemExit(9)"
    elif args.mode == "timeout":
        command = "import time;print('AGENT-STDOUT-CANARY',flush=True);time.sleep(3)"
    elif args.mode == "pty_attack":
        command = ("import os;fd=os.open('/dev/tty',os.O_WRONLY);"
                   "os.write(fd,b'PTY-OUTPUT-CANARY');os.close(fd);"
                   "print('AGENT-STDOUT-CANARY')")
    else:
        command = "print('AGENT-STDOUT-CANARY')"

    def host_parse(raw: str, _session) -> ResponseWork:
        trace.append("agent_done")
        if args.mode == "conflict":
            store.advance_accepted()
        return ResponseWork(raw, proposed_work=None if args.mode == "missing_payload" else expected)

    def trusted_publish(text: str) -> None:
        # Read actual Git ref independently before any byte is user-visible.
        snapshot = store.read(store.work)
        if snapshot.content != expected:
            raise RuntimeError("PUBLISH_BEFORE_DURABLE_CHECKPOINT")
        trace.append("publish")
        sys.stdout.write(text)
        sys.stdout.flush()

    result = PreDisplayController(trusted_publish).run_turn(
        store=store,
        binding=store.binding,
        operation_id="host-process-operation-001",
        agent_argv=[sys.executable, "-c", command],
        extract_work=host_parse,
        trusted_events=lambda: ["work"],
        timeout_seconds=0.2 if args.mode == "timeout" else 6,
        max_output_bytes=64 * 1024,
    )
    # Receipt is private test evidence, not a copy of model stdout.
    report = {"result": result, "trace": trace}
    Path(args.receipt).write_text(json.dumps(report, sort_keys=True), encoding="utf-8")
    return 0


@unittest.skipUnless(os.name == "posix" and shutil.which("git"), "POSIX Git required")
class RealProcessAcceptance(unittest.TestCase):
    def invoke(self, root: Path, mode: str):
        receipt = root / "receipt.json"
        store = root / "store"
        result = subprocess.run(
            [sys.executable, str(Path(__file__).resolve()),
             "--host", "--mode", mode, "--store", str(store),
             "--receipt", str(receipt)],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, check=False, timeout=12,
        )
        self.assertEqual(0, result.returncode, result.stderr.decode("utf-8", errors="replace"))
        self.assertTrue(receipt.exists())
        return result.stdout, json.loads(receipt.read_text(encoding="utf-8")), store

    def test_success_publishes_only_after_real_git_readback(self):
        with tempfile.TemporaryDirectory() as directory:
            output, report, store = self.invoke(Path(directory), "success")
            self.assertEqual(b"AGENT-STDOUT-CANARY\n", output)
            self.assertTrue(report["result"]["published"])
            trace = report["trace"]
            self.assertLess(trace.index("agent_done"), trace.index("checkpoint_written"))
            self.assertLess(trace.index("checkpoint_written"), trace.index("checkpoint_verified"))
            self.assertLess(trace.index("checkpoint_verified"), trace.index("publish"))
            sha = subprocess.check_output(
                ["git", "-C", str(store), "rev-parse", "refs/genx10-test/proposal"],
                stderr=subprocess.DEVNULL,
            ).decode().strip()
            data = subprocess.check_output(
                ["git", "-C", str(store), "cat-file", "blob", sha],
                stderr=subprocess.DEVNULL,
            )
            self.assertEqual(b"persisted through git CAS", data)

    def test_blocked_cases_never_emit_original_answer_or_receipt_canary(self):
        failures = ("conflict", "cas_failure", "readback_failure", "unauthorized",
                    "race_write", "store_unavailable", "missing_payload",
                    "model_failure", "timeout")
        for mode in failures:
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as directory:
                output, report, store = self.invoke(Path(directory), mode)
                self.assertFalse(report["result"]["published"])
                self.assertEqual(b"", output)
                self.assertNotIn("AGENT-STDOUT-CANARY", str(report))
                self.assertNotIn("CAS_CANARY_FAILURE", str(report))
                self.assertNotIn("STORE_CANARY_UNAVAILABLE", str(report))
                self.assertNotIn("CORRUPTED-CANARY", str(report))
                self.assertNotIn("publish", report["trace"])

    @unittest.skipIf(pty is None, "PTY unsupported")
    def test_child_cannot_write_to_real_host_controlling_terminal(self):
        # pty.fork gives the host its *own controlling terminal*, unlike a
        # capture_output-only subprocess test. The agent must not inherit it.
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            receipt = root / "receipt.json"
            pid, master = pty.fork()
            if pid == 0:
                os.execv(sys.executable, [
                    sys.executable, str(Path(__file__).resolve()), "--host",
                    "--mode", "pty_attack", "--store", str(root / "store"),
                    "--receipt", str(receipt),
                ])
            output = bytearray()
            try:
                deadline = time.monotonic() + 12
                while time.monotonic() < deadline:
                    readable, _, _ = select.select([master], [], [], 0.3)
                    if not readable:
                        continue
                    try:
                        data = os.read(master, 8192)
                    except OSError as err:
                        if err.errno == errno.EIO:
                            break
                        raise
                    if not data:
                        break
                    output.extend(data)
            finally:
                os.close(master)
                status_pid, status = os.waitpid(pid, os.WNOHANG)
                # EOF on PTY master may race the child process reaping.
                for _ in range(20):
                    if status_pid != 0:
                        break
                    time.sleep(0.05)
                    status_pid, status = os.waitpid(pid, os.WNOHANG)
                if status_pid == 0:
                    os.kill(pid, signal.SIGKILL)
                    os.waitpid(pid, 0)
                    self.fail("PTY child did not terminate promptly")
                self.assertTrue(os.WIFEXITED(status))
                self.assertEqual(0, os.WEXITSTATUS(status))
            self.assertEqual(b"", bytes(output))
            report = json.loads(receipt.read_text(encoding="utf-8"))
            self.assertFalse(report["result"]["published"])
            self.assertNotIn("PTY-OUTPUT-CANARY", str(report))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--host":
        raise SystemExit(_host(sys.argv[2:]))
    unittest.main()
