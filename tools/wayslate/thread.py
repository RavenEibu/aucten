"""Manage task threads independently of private seat state."""
import json

from task_threads import execute


def register(commands):
    p = commands.add_parser("thread", help="manage WorkContext threads")
    p.set_defaults(run=run)
    sub = p.add_subparsers(dest="action", required=True)
    for action in ("start", "pause", "resume", "fork", "join", "block", "supersede", "list"):
        cmd = sub.add_parser(action)
        cmd.add_argument("--project", required=True)
        cmd.add_argument("--work-context", required=True)
        if action not in ("start", "list"):
            cmd.add_argument("thread_id")
        if action in ("start", "fork"):
            cmd.add_argument("--title", required=True)
            cmd.add_argument("--depends-on", action="append", dest="dependencies", default=[])
        if action in ("join", "supersede"):
            cmd.add_argument("--target", required=True)
        if action in ("join", "supersede", "block"):
            cmd.add_argument("--summary", required=True)


def run(args):
    print(json.dumps(execute(**{k: v for k, v in vars(args).items() if k != "run"})))
    return 0
