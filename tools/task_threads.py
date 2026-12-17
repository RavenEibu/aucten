"""Atomic project/WorkContext thread ledger."""
import hashlib
import json
from datetime import datetime, timezone
from uuid import uuid4

from wayslate.common import atomic_write, home, locked
from wayslate.contracts import encoded, validate


def transition(threads, project, context, action, thread_id=None, title=None, target=None,
               summary="", dependencies=()):
    def lookup(key):
        if key not in threads:
            raise ValueError("unknown thread in this project and WorkContext")
        return threads[key]

    def event(related=""):
        return dict(action=action, related=related, summary=summary, at=datetime.now(timezone.utc).isoformat())

    if action == "list":
        return list(threads.values())
    if action != "start":
        thread = lookup(thread_id)
        if thread["status"] in ("JOINED", "SUPERSEDED"):
            raise ValueError("terminal thread")
    if action in ("start", "fork"):
        for key in dependencies:
            lookup(key)
        key = uuid4().hex
        thread = dict(version=1, thread_id=key, project=project, work_context=context,
                      title=title, status="ACTIVE", dependencies=list(dependencies),
                      events=[event(thread_id if action == "fork" else "")])
        threads[key] = thread
    elif action in ("join", "supersede"):
        other = lookup(target)
        if target == thread_id or other["status"] != "ACTIVE" or not summary.strip():
            raise ValueError("provide a distinct active target and summary")
        thread["status"] = "JOINED" if action == "join" else "SUPERSEDED"
        thread["events"].append(event(target))
        other["events"].append(event(thread_id))
    else:
        allowed = {"pause": ("ACTIVE",), "block": ("ACTIVE",), "resume": ("PAUSED", "BLOCKED")}
        if action not in allowed or thread["status"] not in allowed[action]:
            raise ValueError("invalid thread transition")
        if action == "block" and not summary.strip():
            raise ValueError("block reason required")
        thread["status"] = {"pause": "PAUSED", "block": "BLOCKED", "resume": "ACTIVE"}[action]
        thread["events"].append(event())
    return thread


def execute(project, work_context, **options):
    key = hashlib.sha256(encoded([project, work_context])).hexdigest()
    path = home() / "threads" / f"{key}.json"
    with locked(home() / ".wayslate-state/threads.lock"):
        threads = json.loads(path.read_bytes()) if path.exists() else {}
        if not isinstance(threads, dict):
            raise ValueError("invalid thread ledger")
        for identifier, item in threads.items():
            validate("task-thread", item)
            if (identifier, project, work_context) != (item["thread_id"], item["project"], item["work_context"]):
                raise ValueError("thread binding mismatch")
        result = transition(threads, project, work_context, **options)
        if options["action"] != "list":
            validate("task-thread", result)
            atomic_write(path, encoded(threads))
        return result
