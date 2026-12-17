"""genx core — GenX 10 operator CLI (host-neutral; the agent adapter is selected separately).

Every model answer in this CLI goes through ONE function, `controlled_turn`, which calls the
bundled PreDisplayController (Gen9 ResponseFinalizer: CAS write + independent readback). The
answer is printed only after the checkpoint is verified; on conflict or persistence failure it is
withheld. Covered interface: THIS CLI only. No hooks, no daemons, no other client is covered.

  genx init --scope sandbox-NAME     one-time, explicit authorization of a sandbox scope
  genx ask [--decision T] [--next T] [--blocker T] [--note T] [--prefer T] QUESTION
  genx chat                          REPL: plain lines are questions; /decision /next /blocker
                                     /note /prefer stage a trusted event for the next question
  genx note --decision T ...         record context without a model (host-authored turn)
  genx reconcile                     finish a partially persisted turn
  genx grant work on|off             revoke/restore access to the work scope (context is kept)
  genx grant seat on|off             revoke/restore the private-seat write grant
  genx grant status                  safe permissions view (never reads the stored context)
  genx status                        scope, grants, checkpoint revisions, pending reconciliation

Output detail (GX-033): --detail 1|2|3 (concise|normal|detailed) on ask/note/chat/reconcile/status, or env
GENX_DETAIL, or $GENX_HOME/config.json {"detail": 2}. Changes stderr status lines only; errors are never hidden.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import os
import re
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXTERNAL_TOOLS = os.environ.get("GENX_AI_CONTEXT")
TOOLS = Path(EXTERNAL_TOOLS) if EXTERNAL_TOOLS else ROOT.parents[1] / "tools"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(TOOLS))

WORK_FLAGS = {"decision": "decision", "next": "next_action", "blocker": "blocker", "note": "operator_instruction"}
SEAT_FLAGS = {"prefer": "operator_preference"}  # operator-supplied only; never derived from model output
MAX_TEXT, MAX_ENTRIES = 2000, 200
EXIT_OK, EXIT_USAGE, EXIT_WITHHELD, EXIT_PARTIAL_PUBLICATION = 0, 2, 3, 4


def die(msg: str, code: int = EXIT_USAGE):
    print(f"genx: {msg}", file=sys.stderr)
    sys.exit(code)


def ensure_pinned():
    if not EXTERNAL_TOOLS or os.environ.get("GENX_ALLOW_UNPINNED") == "1":
        return
    pin = json.loads((ROOT / "pins.json").read_text(encoding="utf-8"))["ai_context"]["commit"]
    p = subprocess.run(["git", "-C", str(TOOLS), "rev-parse", "HEAD"], capture_output=True, text=True)
    if p.returncode != 0 or p.stdout.strip() != pin:
        die(f"external tools at {TOOLS} must be at the pinned commit {pin[:12]} "
            "(set GENX_ALLOW_UNPINNED=1 to override)")


ensure_pinned()
import response_checkpoint as rc  # noqa: E402
from predisplay_controller import PreDisplayController  # noqa: E402
from genx_core import detail as detail_mod  # noqa: E402
from genx_core import gate01  # noqa: E402
from genx_core.host_store import (HostError, HostStore, SCOPE_RE, current_operator, load_grants, op_guard,  # noqa: E402
                                  permissions_summary, save_grants, set_grant, work_enabled)


HINTS = {"GRANTS_MISSING_RUN_GENX_INIT": "run `genx init --scope sandbox-NAME` first",
         "HOME_MISSING_OR_SYMLINK": "run `genx init --scope sandbox-NAME` first",
         "HOME_NOT_PRIVATE_0700_OWNED_BY_CALLER": "fix with `chmod 700` on the state directory (it must be yours)",
         "OPERATOR_IDENTITY_MISMATCH": "this state belongs to another account; do not copy state between users — "
                                       "use your own GENX_HOME and run `genx init`",
         "WORK_SCOPE_REVOKED": "the work scope is revoked (context is kept); restore it with `genx grant work on` "
                               "from the registered local account",
         "LOCK_TIMEOUT": "another genx process is changing permissions; retry"}


def explain(e: Exception) -> str:
    return f"{e} — {HINTS.get(str(e), 'see the GenX README')}"


def home_dir() -> Path:
    return Path(os.environ.get("GENX_HOME", Path.home() / ".local" / "state" / "genx10-host"))


def gate01_guard(home: Path) -> None:
    """Fail closed: a pending GATE01_VIOLATION receipt blocks every turn until cleared."""
    rec = gate01.pending(home)
    if rec is not None:
        die(f"GATE01_VIOLATION {rec['receipt_id']} ({rec.get('reason', '')}) — turns are blocked; "
            f"the operator clears it with `genx gate01 clear {rec['receipt_id']}`")


class Ctx:
    def __init__(self, scope: str | None):
        self.home = home_dir()
        try:
            self.store = HostStore(self.home, rc)
            self.grants = load_grants(self.home)
        except HostError as e:
            die(explain(e))
        if not work_enabled(self.grants):
            die("WORK_SCOPE_REVOKED — The work scope is revoked and its context is preserved. "
                "Restore it with `genx grant work on` from the registered local account.")
        scopes = self.grants["scopes"]
        self.scope = scope or scopes[0]
        if self.scope not in scopes:
            die(f"scope {self.scope!r} is not authorized (authorized: {', '.join(scopes)})")
        self.acc, self.wrk, self.seat = self.store.resources(self.scope)
        self.operator = self.store.operator

    def binding(self, with_seat: bool):
        return rc.TaskBinding("sandbox", self.operator, self.acc, self.wrk, self.seat if with_seat else None)

    @property
    def journal(self) -> Path:
        return self.home / "reconcile.json"


# ---- the single path from model/host text to the user ---------------------------------------
def controlled_turn(ctx: Ctx, *, agent_argv, work_texts: dict, seat_texts: list, prompt_revision: str | None) -> dict:
    """Run one turn through PreDisplayController. work_texts: {event: [text,...]} from the operator."""
    events = [ev for ev, texts in work_texts.items() if texts] + (["operator_preference"] if seat_texts else [])
    shown: list[str] = []

    def extract(raw: str, session) -> rc.ResponseWork:
        if prompt_revision is not None and session.working.revision != prompt_revision:
            raise HostError("CONTEXT_CHANGED_DURING_TURN")
        text = raw.strip()
        if not text:
            raise HostError("EMPTY_ANSWER")
        digest = hashlib.sha256(text.encode()).hexdigest()
        proposed_work = proposed_seat = None
        if any(work_texts.values()):
            doc = json.loads(session.working.content)
            for ev, texts in work_texts.items():
                for t in texts:
                    doc["entries"].append({"n": len(doc["entries"]) + 1, "event": ev, "text": t[:MAX_TEXT],
                                           "answer_sha256": digest})
            doc["entries"] = doc["entries"][-MAX_ENTRIES:]
            proposed_work = json.dumps(doc, sort_keys=True).encode()
        if seat_texts:
            seat = json.loads(session.seat.content)
            seat["preferences"] = (seat["preferences"] + [{"text": t[:MAX_TEXT]} for t in seat_texts])[-MAX_ENTRIES:]
            proposed_seat = json.dumps(seat, sort_keys=True).encode()
        return rc.ResponseWork(text, proposed_work=proposed_work, proposed_seat=proposed_seat)

    revoked = {"v": False}

    def publish(text: str) -> None:
        # Shared op lock: a revocation either lands before this check (nothing is shown) or waits until
        # this answer is fully written (drain). So nothing is shown after `grant work off` has returned.
        with op_guard(ctx.home):
            if not work_enabled(load_grants(ctx.home)):
                revoked["v"] = True
                raise HostError("WORK_SCOPE_REVOKED")
            sys.stdout.write(text.strip() + "\n")
            sys.stdout.flush()
            shown.append("x")

    env = {"PATH": os.environ.get("PATH", ""), "HOME": os.environ.get("HOME", ""), "LANG": os.environ.get("LANG", "C.UTF-8")}
    workdir = ctx.home / "agent-cwd"
    workdir.mkdir(mode=0o700, exist_ok=True)
    result = PreDisplayController(publish).run_turn(
        store=ctx.store, binding=ctx.binding(bool(seat_texts)),
        operation_id="genx-" + uuid.uuid4().hex[:24], agent_argv=agent_argv, extract_work=extract,
        trusted_events=lambda: events, private_needed=bool(seat_texts),
        timeout_seconds=float(os.environ.get("GENX_TIMEOUT", "120")), cwd=str(workdir), env=env)
    if revoked["v"]:
        result = dict(result, _revoked=True)  # withheld by revocation, not a partial display
    report(ctx, result, seat_texts)
    return result


def exit_code(result: dict) -> int:
    """0 published; 4 checkpoint persisted but the sink failed (output may be partial); 3 withheld."""
    if result["published"]:
        return EXIT_OK
    if result.get("_revoked"):  # nothing was shown: withheld (3), never "partial" (4)
        return EXIT_WITHHELD
    return EXIT_PARTIAL_PUBLICATION if "publication_error" in result else EXIT_WITHHELD


_DETAIL = detail_mod.DEFAULT  # GX-033: set once by main(); affects stderr status lines only, never stdout


def report(ctx: Ctx, result: dict, seat_texts: list) -> None:
    cp = result["checkpoint"]
    status = cp.get("status")
    short = lambda rev: rev[:8]  # noqa: E731
    receipts, pending = cp.get("receipts", []), cp.get("pending", [])
    base = dict(status=status, reason=cp.get("reason", "CHECKPOINT_NOT_CONFIRMED"), scope=ctx.scope,
                operator=ctx.operator, pending=", ".join(pending),
                receipts=", ".join(f"{r['authority']}@{short(r['revision'])}" for r in receipts))
    say = lambda kind, **extra: print(detail_mod.message(_DETAIL, kind, **{**base, **extra}), file=sys.stderr)  # noqa: E731
    if result["published"]:
        label = {"TASK_CHECKPOINT_PERSISTED": "persisted", "TASK_CONTINUITY_UNCHANGED": "unchanged (verified)"}.get(status, status)
        say("ok", checkpoint=label, revs=base["receipts"] or f"working@{short(ctx.store.read(ctx.wrk).revision)}")
        return
    if result.get("_revoked"):
        say("revoked_before_publish")
        return
    if "publication_error" in result:
        say("partial_publication")
        return
    try:
        revoked_now = not work_enabled(load_grants(ctx.home))
    except HostError:
        revoked_now = False
    if revoked_now and not (receipts and pending):
        say("revoked_during")
        return
    if status == "TASK_CONTEXT_FRESHNESS_UNVERIFIED":
        say("conflict")
        return
    if receipts and pending:  # partial multi-owner commit: remember what is left to do
        ctx.journal.write_text(json.dumps({"scope": ctx.scope, "pending": pending, "receipts": receipts,
                                           "seat_texts": seat_texts}, sort_keys=True))
        os.chmod(ctx.journal, 0o600)
        say("partial_write", done=base["receipts"])
        return
    say("blocked")


# ---- context recovery -----------------------------------------------------------------------
def context_block(ctx: Ctx) -> tuple[str, str]:
    snap = ctx.store.read(ctx.wrk)
    lines = [f"- [{e['event']}] {e['text']}" for e in json.loads(snap.content)["entries"]]
    prefs = []
    try:
        prefs = [p["text"] for p in json.loads(ctx.store.read(ctx.seat).content)["preferences"]]
    except Exception:
        pass
    block = "Verified context (checkpoint %s) recorded by the operator:\n%s\nOperator preferences:\n%s" % (
        snap.revision[:8], "\n".join(lines) or "(empty)", "\n".join(f"- {p}" for p in prefs) or "(none)")
    return block, snap.revision


def model_argv(prompt: str) -> list[str]:
    override = os.environ.get("GENX_AGENT_ARGV")  # host configuration, e.g. another CLI; still run via the controller
    if override:
        return [prompt if a == "{prompt}" else a for a in json.loads(override)]
    name = os.environ.get("GENX_ADAPTER", "claude_code")
    try:
        adapter = importlib.import_module(f"adapters.{name}")
    except ImportError:
        die(f"unknown adapter {name!r}")
    if shutil.which(adapter.REQUIRED_BINARY) is None:
        die(f"adapter {name!r} needs `{adapter.REQUIRED_BINARY}` in PATH")
    return adapter.argv(prompt)


def collect(args) -> tuple[dict, list]:
    work = {ev: list(getattr(args, flag) or []) for flag, ev in WORK_FLAGS.items()}
    return work, list(args.prefer or [])


def do_ask(ctx: Ctx, question: str, work: dict, seat: list) -> int:
    block, rev = context_block(ctx)
    new = [f"- [{ev}] {t}" for ev, texts in work.items() for t in texts] + [f"- [preference] {t}" for t in seat]
    fresh = ("\n\nEntries the operator added this turn (to be saved with the response):\n" + "\n".join(new)) if new else ""
    prompt = ("GenX: reply concisely in the operator’s language. Use the verified context where relevant.\n\n"
              f"{block}{fresh}\n\nOperator question:\n{question}")
    result = controlled_turn(ctx, agent_argv=model_argv(prompt), work_texts=work, seat_texts=seat, prompt_revision=rev)
    return exit_code(result)


def host_message(msg: str) -> list[str]:
    return [sys.executable, "-I", "-c", "import sys; print(sys.argv[1])", msg]


def cmd_init(a):
    if not SCOPE_RE.fullmatch(a.scope):
        die("scope must match sandbox-[a-z0-9-]{1,40}: real task ids are never authorized here")
    home = home_dir()
    if (home / "grants.json").exists():
        die("already initialised; remove the state directory deliberately to start over")
    home.mkdir(mode=0o700, parents=True, exist_ok=True)
    os.chmod(home, 0o700)
    name, uid = current_operator()
    HostStore(home, rc).init_repo(a.scope, None)
    save_grants(home, {"operator": name, "uid": uid, "scopes": [a.scope], "work": True, "seat": not a.no_seat})
    print(f"genx: authorized operator={name} scope={a.scope} seat_write={'on' if not a.no_seat else 'off'} home={home}")
    return EXIT_OK


def cmd_ask(a):
    ctx = Ctx(a.scope)
    work, seat = collect(a)
    return do_ask(ctx, " ".join(a.question), work, seat)


def cmd_note(a):
    ctx = Ctx(a.scope)
    work, seat = collect(a)
    if not any(work.values()) and not seat:
        die("note needs at least one of --decision/--next/--blocker/--note/--prefer")
    result = controlled_turn(ctx, agent_argv=host_message("Context recorded."), work_texts=work, seat_texts=seat,
                             prompt_revision=None)
    return exit_code(result)


def cmd_reconcile(a):
    ctx = Ctx(a.scope)
    if not ctx.journal.exists():
        print("genx: nothing pending")
        return EXIT_OK
    j = json.loads(ctx.journal.read_text())
    for r in j["receipts"]:
        res = ctx.wrk if r["authority"] == "work" else ctx.seat
        print(f"[genx] {r['authority']}@{r['revision'][:8]} "
              f"{'persisted and verified in the store' if ctx.store.is_ancestor(res, r['revision']) else 'missing from the store'}",
              file=sys.stderr)
    if "seat" not in j["pending"]:
        die("unsupported pending set; inspect `genx status`")
    result = controlled_turn(ctx, agent_argv=host_message("Reconciliation complete. The seat was updated."),
                             work_texts={}, seat_texts=j["seat_texts"], prompt_revision=None)
    if result["published"] or "publication_error" in result:  # the seat checkpoint is persisted either way
        ctx.journal.unlink()
        return exit_code(result)
    if not ctx.grants.get("seat") or not load_grants(ctx.home).get("seat"):
        print("[genx] Seat writes are disabled. Run `genx grant seat on` and retry `genx reconcile`.", file=sys.stderr)
    return EXIT_WITHHELD


def cmd_grant(a):
    home = home_dir()
    if a.what == "status":
        perms = permissions_summary(home)
        print(perms_line(perms) + "".join(f"\n{k}={v}" for k, v in perms.items() if k.endswith("_changed_at") and v))
        return EXIT_OK
    if a.state is None:
        die("usage: genx grant work|seat on|off  |  genx grant status")
    result = set_grant(home, a.what, a.state == "on", drain_seconds=float(os.environ.get("GENX_DRAIN_SECONDS", "10")))
    note = ""
    if a.state == "off":
        note = (" — in-flight operations drained. This grant no longer permits commits or publication"
                if result["drained"] else
                " — WARNING: the drain timed out while an operation was finishing. The grant is revoked "
                "for all new authorization checks")
    print(f"genx: {a.what} grant {a.state}{note}")
    return EXIT_OK


def cmd_gate01(a):
    home = home_dir()
    if a.action == "status":
        rec = gate01.pending(home)
        print("gate01=clear" if rec is None else
              f"gate01=VIOLATION receipt_id={rec['receipt_id']} reason={rec.get('reason', '')} count={rec.get('count', 1)}")
        return EXIT_OK
    if not a.receipt_id:
        die("usage: genx gate01 status  |  genx gate01 clear RECEIPT_ID")
    try:
        cleared = gate01.clear(home, a.receipt_id)
    except gate01.Gate01Error as e:
        die(str(e))
    print("genx: gate01 cleared" if cleared else "genx: gate01 nothing pending")
    return EXIT_OK


def perms_line(perms: dict) -> str:
    return (f"operator={perms['operator']} scopes={','.join(perms['scopes'])} work={'on' if perms['work'] else 'off'} "
            f"seat_write={'on' if perms['seat'] else 'off'}")


def cmd_status(a):
    home = home_dir()
    perms = permissions_summary(home)
    if not perms["work"]:  # revoked: show only what is safe; never touch the stored context
        print(perms_line(perms) + f"\ncontext=protected (work scope revoked) "
              f"pending_reconcile={'yes' if (home / 'reconcile.json').exists() else 'no'}")
        return EXIT_OK
    ctx = Ctx(a.scope)
    w, s = ctx.store.read(ctx.wrk), ctx.store.read(ctx.seat)
    entries = json.loads(w.content)["entries"]
    print(f"operator={ctx.operator} scope={ctx.scope} work=on seat_write={'on' if ctx.grants.get('seat') else 'off'}\n"
          f"working@{w.revision[:8]} entries={len(entries)} seat@{s.revision[:8]} "
          f"pending_reconcile={'yes' if ctx.journal.exists() else 'no'}")
    return EXIT_OK


def cmd_chat(a):
    ctx = Ctx(a.scope)
    print("genx chat — plain lines are questions. Use /decision /next /blocker /note /prefer <text> to stage an "
          "event for the next question. Use /quit to exit.", file=sys.stderr)
    staged_work = {ev: [] for ev in WORK_FLAGS.values()}
    staged_seat: list[str] = []
    while True:
        try:
            line = input("genx> ").strip()
        except EOFError:
            return EXIT_OK
        if not line:
            continue
        if line in ("/quit", "/exit"):
            return EXIT_OK
        m = re.match(r"/(decision|next|blocker|note|prefer)\s+(.+)", line)
        if m:
            (staged_seat if m[1] == "prefer" else staged_work[WORK_FLAGS[m[1]]]).append(m[2])
            print(f"[genx] staged '{m[1]}' for the next question", file=sys.stderr)
            continue
        try:
            do_ask(ctx, line, staged_work, staged_seat)
        except HostError as e:  # e.g. scope revoked from another terminal: keep the session, keep the staged events
            print(f"[genx] {e}: run `genx grant work on` in another terminal and retry.", file=sys.stderr)
            continue
        staged_work = {ev: [] for ev in WORK_FLAGS.values()}
        staged_seat = []


def parser():
    p = argparse.ArgumentParser(prog="genx", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    def events(sp):
        for f in WORK_FLAGS:
            sp.add_argument(f"--{f}", action="append", help=f"trusted '{WORK_FLAGS[f]}' event (operator text)")
        sp.add_argument("--prefer", action="append", help="trusted 'operator_preference' event (private seat)")

    i = sub.add_parser("init"); i.add_argument("--scope", required=True); i.add_argument("--no-seat", action="store_true")
    for name in ("ask", "note", "chat", "reconcile", "status"):
        sp = sub.add_parser(name); sp.add_argument("--scope")
        sp.add_argument("--detail", choices=detail_mod.CHOICES, default=None,
                        help="output detail 1|concise, 2|normal (default), 3|detailed; env GENX_DETAIL, "
                             "config $GENX_HOME/config.json {\"detail\": ...}. Errors are shown at every level.")
        if name == "ask":
            events(sp); sp.add_argument("question", nargs="+")
        if name == "note":
            events(sp)
    g = sub.add_parser("grant"); g.add_argument("what", choices=["work", "seat", "status"])
    g.add_argument("state", nargs="?", choices=["on", "off"])
    g1 = sub.add_parser("gate01"); g1.add_argument("action", choices=["status", "clear"])
    g1.add_argument("receipt_id", nargs="?")
    return p


def main(argv=None) -> int:
    global _DETAIL
    a = parser().parse_args(argv)
    try:
        _DETAIL = detail_mod.resolve(getattr(a, "detail", None), os.environ.get(detail_mod.ENV_VAR),
                                     detail_mod.read_config(home_dir()))
    except ValueError as e:
        die(str(e))
    if a.cmd not in ("gate01", "init"):
        gate01_guard(home_dir())
    try:
        code = {"init": cmd_init, "ask": cmd_ask, "note": cmd_note, "chat": cmd_chat, "reconcile": cmd_reconcile,
                "grant": cmd_grant, "status": cmd_status, "gate01": cmd_gate01}[a.cmd](a)
    except HostError as e:
        die(explain(e))
    try:
        sys.stdout.flush()
    except OSError:
        # A broken stdout must not turn into Python's exit status 120 and hide our own code (e.g. 4).
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
    return code


if __name__ == "__main__":
    sys.exit(main())
