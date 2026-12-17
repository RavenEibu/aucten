#!/usr/bin/env python3
"""Track a bounded goal through declarative local file checks."""

import argparse
import hashlib
from pathlib import Path

from single_checkout import require_single_checkout
from team_common import (Blocked, atomic_write, canonical, git_dir, local_path, read_json, report,
                         state_lock, valid_path)


def validate_goal(goal):
    if (not isinstance(goal, dict) or not isinstance(goal.get("condition"), str)
            or not goal["condition"].strip() or not valid_path(goal.get("path"))
            or type(goal.get("budget")) is not int or goal["budget"] < 1
            or type(goal.get("attempts")) is not int or not 0 <= goal["attempts"] <= goal["budget"]
            or (goal.get("met") is not None and type(goal["met"]) is not bool)):
        raise Blocked("Goal state is invalid.")
    kind, value = goal.get("predicate"), goal.get("value")
    if kind == "exists" and value is None:
        return
    if kind == "contains" and isinstance(value, str) and value:
        return
    if (kind == "sha256" and isinstance(value, str) and len(value) == 64
            and all(char in "0123456789abcdef" for char in value)):
        return
    raise Blocked("Choose a local file predicate with a valid operand.")


def verify(root, goal):
    path = local_path(root, goal["path"])
    if not path.is_file():
        return False
    if goal["predicate"] == "exists":
        return True
    with path.open("rb") as source:
        limit = 4 * 1024 * 1024
        raw = source.read(limit + 1)
    if len(raw) > limit:
        raise Blocked("The file exceeds the 4 MiB check limit.")
    if goal["predicate"] == "contains":
        return goal["value"].encode() in raw
    return hashlib.sha256(raw).hexdigest() == goal["value"]


def operate(args):
    root = args.root.resolve()
    require_single_checkout(root)
    directory = git_dir(root)
    state = directory / "wayslate-team-goal.json"
    if args.command == "status" and not state.exists():
        return {"decision": "NO_GOAL"}
    with state_lock(directory / "wayslate-team-goal.lock"):
        if state.is_symlink() or (state.exists() and not state.is_file()):
            raise Blocked("The goal state path is invalid.")
        if args.command == "clear":
            state.unlink(missing_ok=True)
            return {"decision": "CLEARED"}
        if args.command == "set":
            goal = {"condition": args.condition, "predicate": args.predicate, "path": args.path,
                    "value": args.value, "budget": args.max_attempts, "attempts": 0, "met": None}
            validate_goal(goal)
            local_path(root, goal["path"])
            atomic_write(state, canonical(goal))
            return {"decision": "SET"}
        if not state.is_file():
            raise Blocked("No goal is set for this checkout.")
        goal = read_json(state.read_bytes())
        validate_goal(goal)
        if args.command == "status":
            status = "MET" if goal["met"] else ("EXHAUSTED" if goal["attempts"] == goal["budget"] else "PENDING")
            return {"decision": status, "condition": goal["condition"], "attempts": goal["attempts"],
                    "budget": goal["budget"]}
        if goal["attempts"] >= goal["budget"]:
            raise Blocked("Verification budget exhausted. Record the blocker or set a new goal.")
        goal["met"] = verify(root, goal)
        goal["attempts"] += 1
        atomic_write(state, canonical(goal))
        return {"decision": "MET" if goal["met"] else "UNMET",
                "attempts": goal["attempts"], "budget": goal["budget"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    commands = parser.add_subparsers(dest="command", required=True)
    setter = commands.add_parser("set")
    setter.add_argument("--condition", required=True)
    setter.add_argument("--max-attempts", type=int, default=5)
    setter.add_argument("predicate", choices=("exists", "contains", "sha256"))
    setter.add_argument("path")
    setter.add_argument("value", nargs="?")
    for command in ("check", "status", "clear"):
        commands.add_parser(command)
    args = parser.parse_args()
    unmet = False

    def run():
        nonlocal unmet
        result = operate(args)
        unmet = result["decision"] == "UNMET"
        return result

    return report(run) or int(unmet)


if __name__ == "__main__":
    raise SystemExit(main())
