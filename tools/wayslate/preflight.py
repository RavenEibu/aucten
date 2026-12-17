"""Evaluate readiness without changing the project."""
import json
from pathlib import Path

from onboarding import preflight
from .common import human


def register(commands):
    p = commands.add_parser("preflight", help="check deployment readiness")
    p.add_argument("deployment", type=Path, help="path to deployment.json or a project directory containing it")
    p.add_argument("--user-id", default=human())
    p.add_argument("--branch", help="evaluate a proposed branch instead of the current branch")
    p.set_defaults(run=run)


def run(args):
    target = args.deployment
    if target.is_dir():
        target = target / "deployment.json"
    try:
        mode = preflight(target, args.user_id, args.branch)
    except (OSError, ValueError) as error:
        print(json.dumps(dict(ready=False, reason=str(error))))
        return 1
    print(json.dumps(dict(ready=True, mode=mode)))
    return 0
