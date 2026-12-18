"""0.1.1: revocation of the work scope — real processes, real git CAS, deterministic fake agent.

Covers: new processes blocked, context preserved, safe status, re-enable only by the enrolled local
identity, operations started before the revocation, drain of in-flight sections, concurrent writers,
pending reconciliation, exit codes 3/4 unchanged and no leakage of model text.
"""
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import uuid
from pathlib import Path

if os.name != "posix":
    raise unittest.SkipTest("GenX host storage requires POSIX fcntl, pwd and owner permissions")

ROOT = Path(__file__).resolve().parents[2] / "clients/genx"
GENX = ROOT / "genx"
TOOLS = str(ROOT.parents[1] / "tools")
sys.path.insert(0, str(ROOT))
sys.path.insert(0, TOOLS)
from genx_core import host_store  # noqa: E402

ECHO = json.dumps([sys.executable, "-I", "-c", "import sys;print(sys.argv[1])", "{prompt}"])
SLOW = json.dumps([sys.executable, "-I", "-c", "import sys,time;time.sleep(2);print(sys.argv[1])", "{prompt}"])


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.home = Path(t.name) / "home"
        self.canary = "CANARY-" + uuid.uuid4().hex
        self.secret = "LEDGER-" + uuid.uuid4().hex
        self.assertEqual(0, self.genx("init", "--scope", "sandbox-r").returncode)
        self.assertEqual(0, self.genx("note", "--decision", self.secret).returncode)

    def env(self, agent=ECHO, extra=None):
        e = {"PATH": os.environ["PATH"], "HOME": str(self.home.parent), "GENX_HOME": str(self.home),
             "GENX_AGENT_ARGV": agent}
        e.update(extra or {})
        return e

    def genx(self, *args, agent=ECHO, extra=None, stdin=None):
        return subprocess.run([sys.executable, str(GENX), *args], env=self.env(agent, extra), capture_output=True,
                              text=True, timeout=90, stdin=subprocess.DEVNULL if stdin is None else None, input=stdin)

    def head(self):
        repo = self.home / "store.git"
        return subprocess.check_output(["git", "-C", str(repo), "rev-parse",
                                        "refs/genx/work/sandbox-r/working"]).decode().strip()

    def entries(self):
        repo = self.home / "store.git"
        blob = subprocess.check_output(["git", "-C", str(repo), "cat-file", "blob", self.head() + ":content"])
        return [e["text"] for e in json.loads(blob)["entries"]]

    def grants(self):
        return json.loads((self.home / "grants.json").read_text())

    def assertNoLeak(self, *procs):
        for p in procs:
            self.assertNotIn(self.canary, p.stdout + p.stderr)
            self.assertNotIn(self.secret, p.stdout + p.stderr)


class RevocationBasics(Base):
    def test_revoked_scope_blocks_new_processes_without_leaking_context(self):
        r = self.genx("grant", "work", "off")
        self.assertEqual(0, r.returncode, r.stderr)
        self.assertIn("drained", r.stdout)
        for args in (("ask", self.canary), ("note", "--decision", self.canary), ("reconcile",), ("chat",)):
            p = self.genx(*args, stdin="" if args[0] == "chat" else None)
            self.assertEqual(2, p.returncode, (args, p.stderr))
            self.assertEqual("", p.stdout, args)
            self.assertIn("WORK_SCOPE_REVOKED", p.stderr)
            self.assertNoLeak(p)
        st = self.genx("status")
        self.assertEqual(0, st.returncode, st.stderr)
        self.assertIn("work=off", st.stdout)
        self.assertIn("protected", st.stdout)
        self.assertNotIn("working@", st.stdout)   # no revision, no entries: the store is not touched
        self.assertNoLeak(st)

    def test_context_is_kept_and_recovered_after_restore(self):
        before_head, before_entries, before_grants = self.head(), self.entries(), self.grants()
        self.genx("grant", "work", "off")
        self.assertEqual(before_head, self.head())                       # nothing purged or edited
        g = self.grants()
        for k in ("operator", "uid", "scopes", "seat"):
            self.assertEqual(before_grants[k], g[k])
        self.assertIs(False, g["work"])
        on = self.genx("grant", "work", "on")
        self.assertEqual(0, on.returncode, on.stderr)
        self.assertEqual(before_entries, self.entries())
        p = self.genx("ask", "what is recorded")
        self.assertEqual(0, p.returncode, p.stderr)
        self.assertIn(self.secret, p.stdout)                             # context recovered in a new process
        self.assertIn("work=on", self.genx("status").stdout)

    def test_grant_status_is_safe_and_idempotent(self):
        for _ in range(2):
            self.assertEqual(0, self.genx("grant", "work", "off").returncode)
        s = self.genx("grant", "status")
        self.assertEqual(0, s.returncode, s.stderr)
        self.assertIn("work=off", s.stdout)
        self.assertIn("work_changed_at=", s.stdout)
        self.assertNotIn(self.secret, s.stdout)
        self.assertNotIn("working@", s.stdout)
        for _ in range(2):
            self.assertEqual(0, self.genx("grant", "work", "on").returncode)
        self.assertIn("work=on", self.genx("grant", "status").stdout)
        self.assertEqual(2, self.genx("grant", "work").returncode)

    def test_seat_grant_still_works_and_is_independent(self):
        self.assertEqual(0, self.genx("grant", "seat", "off").returncode)
        self.assertIs(True, self.grants()["work"])
        self.assertEqual(0, self.genx("ask", "q").returncode)           # work still on
        self.genx("grant", "seat", "on")
        self.genx("grant", "work", "off")
        self.assertIs(True, self.grants()["seat"])

    def test_0_1_0_state_without_work_key_keeps_working_and_can_be_revoked(self):
        g = self.grants()
        del g["work"]
        (self.home / "grants.json").write_text(json.dumps(g))
        self.assertEqual(0, self.genx("ask", "q").returncode)           # absent key means granted
        self.assertEqual(0, self.genx("grant", "work", "off").returncode)
        self.assertEqual(2, self.genx("ask", "q").returncode)

    def test_only_the_enrolled_local_identity_can_reenable(self):
        self.genx("grant", "work", "off")
        g = self.grants()
        g["uid"] += 1                                                    # state enrolled for another account
        (self.home / "grants.json").write_text(json.dumps(g))
        p = self.genx("grant", "work", "on")
        self.assertEqual(2, p.returncode)
        self.assertIn("OPERATOR_IDENTITY_MISMATCH", p.stderr)
        self.assertIs(False, self.grants()["work"])                      # still revoked
        g["uid"] -= 1
        (self.home / "grants.json").write_text(json.dumps(g))
        os.chmod(self.home, 0o755)                                       # state no longer private
        p = self.genx("grant", "work", "on")
        self.assertEqual(2, p.returncode)
        self.assertIs(False, self.grants()["work"])
        os.chmod(self.home, 0o700)
        self.assertEqual(0, self.genx("grant", "work", "on").returncode)


class InFlight(Base):
    def test_operation_started_before_revocation_cannot_publish_or_write(self):
        before = self.entries()
        p = subprocess.Popen([sys.executable, str(GENX), "ask", "--decision", "late " + self.canary, self.canary],
                             env=self.env(SLOW), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                             stdin=subprocess.DEVNULL)
        time.sleep(0.8)                                                  # the agent is running
        off = self.genx("grant", "work", "off")
        self.assertEqual(0, off.returncode, off.stderr)
        head_at_revoke = self.head()
        out, err = p.communicate(timeout=60)
        self.assertEqual(3, p.returncode, err)                           # blocked checkpoint: code unchanged
        self.assertEqual("", out)
        self.assertIn("REVOKED", err)
        self.assertNotIn(self.canary, out + err)
        self.assertEqual(head_at_revoke, self.head())                    # no write confirmed after the revocation
        self.assertEqual(before, self.entries())

    def _turn_in_process(self, hook_name):
        """Run one controlled turn in this process with a store that revokes at a precise moment."""
        os.environ.update({"GENX_HOME": str(self.home), "GENX_AGENT_ARGV": ECHO})
        from genx_core import cli
        ctx = cli.Ctx("sandbox-r")
        real = ctx.store
        home = self.home

        class Hooked(host_store.HostStore):
            fired = False

            def revoke(self):
                if not Hooked.fired:
                    Hooked.fired = True
                    host_store.set_grant(home, "work", False, drain_seconds=3)

            def authorize(self, r, operator, op):
                ok = super().authorize(r, operator, op)
                if hook_name == "after_authorize" and ok and r.key == "working":
                    self.revoke()
                return ok

            def read_at(self, r, revision):
                value = super().read_at(r, revision)
                if hook_name == "after_readback" and r.key == "working":
                    self.revoke()
                return value

        ctx.store = Hooked(self.home, real.rc)
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            result = cli.controlled_turn(ctx, agent_argv=cli.model_argv(self.canary), work_texts={"decision": ["hook"]},
                                         seat_texts=[], prompt_revision=None)
        return result, cli.exit_code(result), out.getvalue(), err.getvalue()

    def test_revocation_between_authorization_and_commit_refuses_the_write(self):
        before_head = self.head()
        result, code, out, err = self._turn_in_process("after_authorize")
        self.assertFalse(result["published"])
        self.assertEqual(3, code)
        self.assertEqual("", out)
        self.assertNotIn(self.canary, out + err + json.dumps(result, default=str))
        self.assertEqual(before_head, self.head())                       # the CAS never moved the ref

    def test_revocation_after_readback_withholds_text_and_never_reports_partial(self):
        result, code, out, err = self._turn_in_process("after_readback")
        self.assertFalse(result["published"])
        self.assertTrue(result.get("_revoked"))
        self.assertEqual(3, code)                                        # withheld, not 4: nothing was displayed
        self.assertEqual("", out)
        self.assertIn("REVOKED", err)
        self.assertNotIn(self.canary, out + err + json.dumps(result, default=str))
        self.assertIn("hook", self.entries())                            # committed before the revocation: kept, not shown

    def test_revocation_drains_a_critical_section_already_running(self):
        holder = subprocess.Popen([sys.executable, "-c",
                                   "import sys,time;sys.path[:0]=[sys.argv[1],sys.argv[2]];"
                                   "from genx_core import host_store;from pathlib import Path\n"
                                   "with host_store.op_guard(Path(sys.argv[3])):\n print('held',flush=True);time.sleep(2)",
                                   str(ROOT), TOOLS, str(self.home)], stdout=subprocess.PIPE, text=True)
        self.assertEqual("held", holder.stdout.readline().strip())
        t0 = time.monotonic()
        off = self.genx("grant", "work", "off")
        waited = time.monotonic() - t0
        holder.wait(timeout=10)
        holder.stdout.close()
        self.assertEqual(0, off.returncode, off.stderr)
        self.assertGreater(waited, 1.0)                                  # waited for the section to finish
        self.assertIn("drained", off.stdout)

    def test_drain_timeout_is_reported_but_the_revocation_is_already_effective(self):
        holder = subprocess.Popen([sys.executable, "-c",
                                   "import sys,time;sys.path[:0]=[sys.argv[1],sys.argv[2]];"
                                   "from genx_core import host_store;from pathlib import Path\n"
                                   "with host_store.op_guard(Path(sys.argv[3])):\n print('held',flush=True);time.sleep(3)",
                                   str(ROOT), TOOLS, str(self.home)], stdout=subprocess.PIPE, text=True)
        self.assertEqual("held", holder.stdout.readline().strip())
        off = self.genx("grant", "work", "off", extra={"GENX_DRAIN_SECONDS": "0.5"})
        self.assertEqual(0, off.returncode, off.stderr)
        self.assertIn("WARNING", off.stdout)
        self.assertIs(False, self.grants()["work"])                      # effective immediately for new checks
        self.assertEqual(2, self.genx("ask", "q").returncode)
        holder.wait(timeout=10)
        holder.stdout.close()


class Concurrency(Base):
    def test_writers_racing_a_revocation_never_commit_or_publish_after_it_returns(self):
        results, stop = [], threading.Event()
        lock = threading.Lock()

        def writer(i):
            n = 0
            while not stop.is_set() and n < 400:
                p = subprocess.run([sys.executable, str(GENX), "note", "--decision", f"w{i}-{n}"], env=self.env(),
                                   capture_output=True, text=True, timeout=90, stdin=subprocess.DEVNULL)
                with lock:
                    results.append((i, n, p.returncode, time.monotonic_ns(), p.stdout, p.stderr))
                n += 1

        threads = [threading.Thread(target=writer, args=(i,)) for i in range(4)]
        for t in threads:
            t.start()
        time.sleep(1.5)                                                  # writers are mid-flight
        off = self.genx("grant", "work", "off")
        revoked_at = time.monotonic_ns()
        head_after = self.head()
        self.assertEqual(0, off.returncode, off.stderr)
        time.sleep(2.0)                                                  # keep hammering after the revocation
        stop.set()
        for t in threads:
            t.join(timeout=120)
        self.assertEqual(head_after, self.head())                        # nothing moved the ref after the revocation
        codes = {r[2] for r in results}
        self.assertLessEqual(codes, {0, 2, 3}, codes)                    # only the documented codes
        for i, n, rc, finished, out, err in results:
            self.assertNotIn(self.canary, out + err)
            if rc == 0:
                self.assertIn(f"w{i}-{n}", self.entries())               # every confirmed turn has its record
            if rc in (2, 3):
                self.assertEqual("", out)                                # refused or withheld: nothing displayed
        late = [r for r in results if r[3] > revoked_at + 1.2 * 10 ** 9]  # necessarily started after: must be refused
        self.assertTrue(late)
        self.assertTrue(all(r[2] == 2 for r in late), [r[2] for r in late])
        self.assertTrue(any(r[2] == 0 for r in results))                 # real traffic before the revocation

    def test_concurrent_grant_changes_keep_grants_json_valid(self):
        ps = [subprocess.Popen([sys.executable, str(GENX), "grant", w, s], env=self.env(), stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
              for w, s in [("work", "off"), ("seat", "off"), ("work", "on"), ("seat", "on")] * 3]
        for p in ps:
            self.assertEqual(0, p.wait(timeout=60))
        g = self.grants()                                                # parses: no torn write
        self.assertIsInstance(g["work"], bool)
        self.assertIsInstance(g["seat"], bool)
        self.assertEqual(os.geteuid(), g["uid"])
        self.assertEqual(["sandbox-r"], g["scopes"])
        self.assertEqual([], [p.name for p in self.home.iterdir() if ".tmp." in p.name])   # no stray temp files


class StoreLevel(Base):
    def store(self):
        import response_checkpoint as rc
        return host_store.HostStore(self.home, rc), rc

    def test_authenticate_and_every_work_read_refuse_while_revoked(self):
        st, rc = self.store()
        acc, wrk, seat = st.resources("sandbox-r")
        binding = rc.TaskBinding("sandbox", st.operator, acc, wrk, None)
        self.assertTrue(st.authenticate(binding))
        host_store.set_grant(self.home, "work", False)
        self.assertFalse(st.authenticate(binding))
        for fn in (lambda: st.read(wrk), lambda: st.read(acc), lambda: st.read_at(wrk, "0" * 40),
                   lambda: st.is_ancestor(wrk, "0" * 40)):
            with self.assertRaises(host_store.HostError) as ctx:
                fn()
            self.assertEqual("WORK_SCOPE_REVOKED", str(ctx.exception))
        self.assertFalse(st.authorize(wrk, st.operator, "op-xxxxxxxx"))
        host_store.set_grant(self.home, "work", True)
        self.assertTrue(st.authenticate(binding))

    def test_commit_is_inside_the_critical_section_a_revocation_drains(self):
        import fcntl
        st, rc = self.store()
        _, wrk, _ = st.resources("sandbox-r")
        snap = st.read(wrk)
        fd = os.open(self.home / "ops.lock", os.O_RDWR | os.O_CREAT, 0o600)
        fcntl.flock(fd, fcntl.LOCK_EX)                                   # a drain is in progress
        done = threading.Event()
        worker = threading.Thread(target=lambda: (st.write_cas(snap, b'{"v":1,"entries":[]}', "op-lock-test1", st.operator),
                                                  done.set()))
        worker.start()
        time.sleep(0.6)
        self.assertFalse(done.is_set())                                  # the commit waits for the lock
        fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)
        worker.join(timeout=10)
        self.assertTrue(done.is_set())

    def test_concurrent_read_modify_write_of_grants_loses_no_update(self):
        def hammer(key):
            for i in range(150):
                host_store.set_grant(self.home, key, i % 2 == 0, drain_seconds=2)  # last iteration (149) sets False

        threads = [threading.Thread(target=hammer, args=(k,)) for k in ("work", "seat")]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=120)
        g = self.grants()
        self.assertEqual((False, False), (g["work"], g["seat"]))        # a lost update would leave one True


class Pending(Base):
    def test_pending_reconciliation_survives_revocation_and_is_finished_after_restore(self):
        self.genx("grant", "seat", "off")
        p = self.genx("ask", "--decision", "P1", "--prefer", "pref-one", self.canary)
        self.assertEqual(3, p.returncode)
        self.assertNotIn(self.canary, p.stdout + p.stderr)
        self.assertIn("pending_reconcile=yes", self.genx("status").stdout)
        self.genx("grant", "work", "off")
        r = self.genx("reconcile")
        self.assertEqual(2, r.returncode)
        self.assertEqual("", r.stdout)
        self.assertTrue((self.home / "reconcile.json").exists())         # journal untouched
        self.assertIn("pending_reconcile=yes", self.genx("status").stdout)
        self.genx("grant", "work", "on")
        self.genx("grant", "seat", "on")
        done = self.genx("reconcile")
        self.assertEqual(0, done.returncode, done.stderr)
        self.assertFalse((self.home / "reconcile.json").exists())
        self.assertEqual(1, self.genx("ask", "preferences").stdout.count("pref-one"))
        self.assertEqual(1, self.entries().count("P1"))                  # no duplicate work record


class Chat(Base):
    def test_chat_session_survives_a_revocation_from_another_terminal(self):
        p = subprocess.Popen([sys.executable, str(GENX), "chat"], env=self.env(), stdin=subprocess.PIPE,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        p.stdin.write("first one\n")
        p.stdin.flush()
        time.sleep(1.5)
        self.genx("grant", "work", "off")
        p.stdin.write(f"second {self.canary}\n")
        p.stdin.flush()
        time.sleep(1.0)
        self.genx("grant", "work", "on")
        out, err = p.communicate("third three\n", timeout=60)
        self.assertEqual(0, p.returncode, err)
        self.assertIn("first one", out)
        self.assertIn("third three", out)
        self.assertNotIn("second", out)                                 # the revoked turn showed nothing
        self.assertNotIn(self.canary, out + err)
        self.assertIn("WORK_SCOPE_REVOKED", err)


if __name__ == "__main__":
    unittest.main()
