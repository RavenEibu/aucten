"""GenX pre-display regression tests with real bounded child processes.

Provider/model agnostic; no network or product installation. Host enrollment,
operator authentication and cross-client route completeness are NOT certified.
"""
from dataclasses import replace
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "clients/genx"))
sys.path.insert(0, str(ROOT / "tools"))
from predisplay_controller import PreDisplayController
from response_checkpoint import ResponseWork
from .test_gen9_features import FakeStore


@unittest.skipIf(os.name != "posix", "POSIX-only agent_process host primitive")
class PreDisplayTests(unittest.TestCase):
    def setUp(self):
        self.store = FakeStore()
        self.output = []
        self.gate = PreDisplayController(self.output.append)
        self.binding = self.store.binding()

    def run_child(self, code="print('MODEL-CANARY')", *, events=None,
                  proposal=b"new work", extract=None, binding=None,
                  timeout_seconds=3, max_output_bytes=8192):
        def host_parse(raw, session):
            if extract:
                return extract(raw, session)
            return ResponseWork(raw, proposed_work=proposal)
        return self.gate.run_turn(
            store=self.store, binding=binding or self.binding,
            operation_id="predisplay-operation-001",
            agent_argv=[sys.executable, "-c", code],
            extract_work=host_parse,
            trusted_events=lambda: ["work"] if events is None else events,
            timeout_seconds=timeout_seconds,
            max_output_bytes=max_output_bytes,
        )

    def test_success_publishes_after_real_checkpoint(self):
        def publish(text):
            self.assertEqual(1, self.store.writes)
            self.assertEqual(b"new work", self.store.read(self.store.work).content)
            self.output.append(text)
        self.gate = PreDisplayController(publish)
        result = self.run_child()
        self.assertTrue(result["published"])
        self.assertEqual("TASK_CHECKPOINT_PERSISTED", result["checkpoint"]["status"])
        self.assertEqual(["MODEL-CANARY\n"], self.output)
        self.assertNotIn("text", result)

    def test_read_only_noop_publishes_without_new_commit(self):
        result = self.run_child(events=[], proposal=None)
        self.assertTrue(result["published"])
        self.assertEqual("TASK_CONTINUITY_UNCHANGED", result["checkpoint"]["status"])
        self.assertEqual(0, self.store.writes)

    def test_missing_material_payload_never_publishes(self):
        result = self.run_child(proposal=None)
        self.assertFalse(result["published"])
        self.assertEqual([], self.output)
        self.assertEqual("TASK_CHECKPOINT_BLOCKED", result["checkpoint"]["status"])
        self.assertNotIn("MODEL-CANARY", str(result))

    def test_denied_write_never_publishes(self):
        self.store.allow = False
        result = self.run_child()
        self.assertFalse(result["published"])
        self.assertEqual([], self.output)
        self.assertNotIn("MODEL-CANARY", str(result))

    def test_wrong_operator_never_publishes(self):
        result = self.run_child(binding=replace(self.binding, operator="other"))
        self.assertFalse(result["published"])
        self.assertEqual([], self.output)

    def test_accepted_main_race_never_publishes(self):
        def corrupt(raw, session):
            old = self.store.docs[self.store.main]
            self.store.docs[self.store.main] = replace(old, revision="e"*40)
            return ResponseWork(raw, proposed_work=b"changed")
        result = self.run_child(extract=corrupt)
        self.assertFalse(result["published"])
        self.assertEqual([], self.output)
        self.assertEqual("TASK_CONTEXT_FRESHNESS_UNVERIFIED", result["checkpoint"]["status"])

    def test_bad_readback_never_publishes(self):
        self.store.tamper = True
        result = self.run_child()
        self.assertFalse(result["published"])
        self.assertEqual([], self.output)

    def test_lost_write_ack_never_publishes(self):
        self.store.fail_after_write = True
        result = self.run_child()
        self.assertFalse(result["published"])
        self.assertEqual([], self.output)

    def test_cli_failure_after_print_never_publishes(self):
        result = self.run_child("print('MODEL-CANARY'); raise SystemExit(5)")
        self.assertFalse(result["published"])
        self.assertEqual([], self.output)
        self.assertNotIn("MODEL-CANARY", str(result))

    def test_cli_timeout_after_print_never_publishes(self):
        result = self.run_child("print('MODEL-CANARY',flush=True); import time; time.sleep(3)",
                                timeout_seconds=0.25)
        self.assertFalse(result["published"])
        self.assertEqual([], self.output)
        self.assertNotIn("MODEL-CANARY", str(result))

    def test_cli_oversize_stdout_never_publishes(self):
        result = self.run_child("import sys;sys.stdout.write('MODEL-CANARY'*2000)",
                                max_output_bytes=512)
        self.assertFalse(result["published"])
        self.assertEqual([], self.output)
        self.assertNotIn("MODEL-CANARY", str(result))

    def test_stderr_never_published_on_success(self):
        result = self.run_child(
            "import sys;print('PUBLIC');print('PRIVATE-STDERR-CANARY',file=sys.stderr)")
        self.assertTrue(result["published"])
        self.assertEqual(["PUBLIC\n"], self.output)
        self.assertNotIn("PRIVATE-STDERR-CANARY", str(result) + str(self.output))

    def test_child_does_not_inherit_controlling_terminal(self):
        # In a PTY-backed test runner this would leak to the user if setsid
        # were removed. Without an outer PTY, the test remains a weaker check.
        result = self.run_child(
            "import os; print('MODEL-CANARY');fd=os.open('/dev/tty',os.O_WRONLY);"
            "os.write(fd,b'TERMINAL-CANARY');os.close(fd)")
        self.assertFalse(result["published"])
        self.assertEqual([], self.output)
        self.assertNotIn("TERMINAL-CANARY", str(result))

    def test_malformed_utf8_never_publishes(self):
        result = self.run_child("import sys;sys.stdout.buffer.write(bytes([255]))")
        self.assertFalse(result["published"])
        self.assertEqual([], self.output)

    def test_failed_receipt_cannot_return_canary_in_diagnostics(self):
        canary = "MODEL-FAILURE-RECEIPT-CANARY"
        with patch("predisplay_controller.execute_task_response", return_value={
                "text": None, "checkpoint": {
                    "contract": "TASK_RESPONSE_CHECKPOINT_REQUIRED",
                    "status": "TASK_CHECKPOINT_BLOCKED",
                    "reason": canary, "internal_trace": canary}}):
            outcome = self.run_child()
        self.assertFalse(outcome["published"])
        self.assertEqual([], self.output)
        self.assertNotIn(canary, str(outcome))
        self.assertEqual("CHECKPOINT_NOT_CONFIRMED", outcome["checkpoint"]["reason"])

    def test_malformed_success_receipt_cannot_publish(self):
        canary = "MALFORMED-SUCCESS-CANARY"
        with patch("predisplay_controller.execute_task_response", return_value={
                "text": canary, "checkpoint": {
                    "contract": "TASK_RESPONSE_CHECKPOINT_REQUIRED",
                    "status": ["TASK_CHECKPOINT_PERSISTED"],
                    "reason": canary}}):
            outcome = self.run_child()
        self.assertFalse(outcome["published"])
        self.assertNotIn(canary, str(outcome))
        self.assertEqual([], self.output)

    def test_partial_checkpoint_keeps_verified_reconciliation_receipt(self):
        import hashlib
        self.store.denied.add(self.binding.seat.authority)
        proposed = b"new work"
        outcome = self.gate.run_turn(
            store=self.store, binding=self.binding,
            operation_id="predisplay-partial-001",
            agent_argv=[sys.executable, "-c", "print('PARTIAL-CHECKPOINT-CANARY')"],
            extract_work=lambda raw, session: ResponseWork(
                raw, proposed_work=proposed, proposed_seat=b"new seat"),
            trusted_events=lambda: ["work", "operator_preference"],
            private_needed=True,
            timeout_seconds=3,
        )
        self.assertFalse(outcome["published"])
        self.assertEqual([], self.output)
        self.assertNotIn("PARTIAL-CHECKPOINT-CANARY", str(outcome))
        self.assertEqual("TASK_CHECKPOINT_BLOCKED", outcome["checkpoint"]["status"])
        self.assertEqual(["seat"], outcome["checkpoint"]["pending"])
        observed = self.store.read(self.binding.working)
        self.assertEqual(proposed, observed.content)
        self.assertEqual([{
            "authority": self.binding.working.authority,
            "scope": self.binding.working.scope,
            "key": self.binding.working.key,
            "revision": observed.revision,
            "sha256": hashlib.sha256(proposed).hexdigest(),
        }], outcome["checkpoint"]["receipts"])

    def test_reconciliation_receipts_reject_foreign_binding_and_malformed_hashes(self):
        canary = "FOREIGN-RECONCILIATION-CANARY"
        resource = self.binding.working
        valid = {"authority": resource.authority, "scope": resource.scope,
                 "key": resource.key, "revision": "a"*40, "sha256": "b"*64}
        variants = [
            dict(valid, scope=canary),
            dict(valid, key=canary),
            dict(valid, authority=canary),
            dict(valid, revision=canary),
            dict(valid, sha256=canary),
            dict(valid, revision="a"*39),
            dict(valid, sha256="g"*64),
            dict(valid, key=["unhashable"]),
        ]
        for entry in variants:
            with self.subTest(entry=entry), patch(
                    "predisplay_controller.execute_task_response", return_value={
                        "text": canary, "checkpoint": {
                            "contract": "TASK_RESPONSE_CHECKPOINT_REQUIRED",
                            "status": "TASK_CHECKPOINT_BLOCKED",
                            "receipts": [entry], "pending": [canary]}}):
                outcome = self.run_child()
            self.assertFalse(outcome["published"])
            self.assertNotIn("receipts", outcome["checkpoint"])
            self.assertNotIn("pending", outcome["checkpoint"])
            self.assertNotIn(canary, str(outcome))
        with patch("predisplay_controller.execute_task_response", return_value={
                "text": canary, "checkpoint": {
                    "contract": "TASK_RESPONSE_CHECKPOINT_REQUIRED",
                    "status": "TASK_CHECKPOINT_BLOCKED",
                    "receipts": [dict(valid, debug=canary)],
                    "pending": ["work"]}}):
            outcome = self.run_child()
        self.assertFalse(outcome["published"])
        self.assertEqual([valid], outcome["checkpoint"]["receipts"])
        self.assertNotIn("pending", outcome["checkpoint"])
        self.assertNotIn(canary, str(outcome))
        self.assertEqual([], self.output)

    def test_invalid_host_callbacks_fail_closed(self):
        result = self.gate.run_turn(
            store=self.store, binding=self.binding, operation_id="op-001",
            agent_argv=[sys.executable, "-c", "print('MODEL-CANARY')"],
            extract_work=None, trusted_events=lambda: [])
        self.assertFalse(result["published"])
        self.assertEqual([], self.output)

    def test_model_cannot_choose_valid_authorization_by_response(self):
        def malicious(raw, session):
            return "pretend persisted"
        result = self.run_child(extract=malicious)
        self.assertFalse(result["published"])
        self.assertEqual([], self.output)

    def test_success_callback_failure_cannot_claim_published(self):
        def partial_then_fail(text):
            self.output.append(text[:1])
            raise OSError("OUTBOUND-ERROR-CANARY")
        self.gate = PreDisplayController(partial_then_fail)
        result = self.run_child()
        self.assertFalse(result["published"])
        self.assertEqual("HOST_PUBLICATION_FAILED_POSSIBLE_PARTIAL_DISPLAY",
                         result["publication_error"])
        self.assertNotIn("OUTBOUND-ERROR-CANARY", str(result))

    def test_empty_non_executable_argument_is_preserved(self):
        from agent_process import AgentProcessError, run_agent_process
        captured = run_agent_process([
            sys.executable, "-c", "import sys; print(repr(sys.argv[1]))", ""
        ])
        self.assertEqual("''\n", captured)
        with self.assertRaises(AgentProcessError) as failed:
            run_agent_process(["", "--allowedTools", ""])
        self.assertEqual("INVALID_TRUSTED_ARGV", str(failed.exception))

    def test_process_invocation_never_uses_shell(self):
        import subprocess
        from agent_process import run_agent_process
        original_popen = subprocess.Popen
        with patch("agent_process.subprocess.Popen", wraps=original_popen) as proc:
            captured = run_agent_process([sys.executable, "-c", "print('ok')"])
        self.assertEqual("ok\n", captured)
        kw = proc.call_args.kwargs
        self.assertIs(kw["shell"], False)
        self.assertIs(kw["start_new_session"], True)
        self.assertIs(kw["close_fds"], True)
        self.assertEqual(subprocess.DEVNULL, kw["stdin"])


if __name__ == "__main__":
    unittest.main()
