#!/usr/bin/env python3
"""Publish optional, self-reported activity for the authenticated contributor."""

import hashlib

from cooperative_branch_guard import verify_live_context
from forge import Forge
from team_common import (Blocked, argument_parser, atomic_write, canonical, git_dir, load_config,
                         local_path, read_json, report, state_lock)


def receipt_path(config, login):
    config.own_branch(login)
    return f"{config.receipt_dir}/{login}.json"


def validate_state(state, config, login):
    if (not isinstance(state, dict) or set(state) != {
            "schema", "login", "branch", "revision", "tasks", "blockers", "next_action"
        } or type(state["schema"]) is not int or state["schema"] != 1
            or state["login"] != login or state["branch"] != config.own_branch(login)
            or type(state["revision"]) is not int or state["revision"] < 1
            or not isinstance(state["next_action"], str) or len(state["next_action"]) > 500):
        raise Blocked("The activity record is invalid for this contributor.")
    for name in ("tasks", "blockers"):
        items = state[name]
        if (not isinstance(items, list) or len(items) > 30
                or not all(isinstance(item, str) and item.strip() and len(item) <= 250 for item in items)
                or len(set(items)) != len(items)):
            raise Blocked(f"Invalid activity receipt {name}.")


def envelope(state):
    return {"activity": state, "sha256": hashlib.sha256(canonical(state)).hexdigest()}


def verify_receipt(raw, config, login):
    record = read_json(raw)
    if not isinstance(record, dict):
        raise Blocked("The receipt must be a JSON object.")
    state = record.get("activity")
    validate_state(state, config, login)
    if record != envelope(state):
        raise Blocked("The activity receipt checksum does not match.")
    return state


def update(root, config, login, *, init=False, tasks=None, blockers=None, next_action=None):
    relative = receipt_path(config, login)
    with state_lock(git_dir(root) / "wayslate-team-receipt.lock"):
        path = local_path(root, relative)
        if path.exists():
            if init:
                raise Blocked("This contributor already has an activity receipt.")
            if not path.is_file():
                raise Blocked("The receipt path must be a regular file.")
            state = verify_receipt(path.read_bytes(), config, login)
            state["revision"] += 1
        else:
            state = {"schema": 1, "login": login, "branch": config.own_branch(login), "revision": 1,
                     "tasks": [], "blockers": [], "next_action": ""}
        for key, value in (("tasks", tasks), ("blockers", blockers), ("next_action", next_action)):
            if value is not None:
                state[key] = value
        validate_state(state, config, login)
        path.parent.mkdir(parents=True, exist_ok=True)
        atomic_write(path, canonical(envelope(state)))
    return {"decision": "RECORDED", "path": relative, "revision": state["revision"],
            "authority": "self-reported activity"}


def main():
    parser = argument_parser(__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init")
    sub = commands.add_parser("update")
    sub.add_argument("--task", action="append", dest="tasks")
    sub.add_argument("--blocker", action="append", dest="blockers")
    sub.add_argument("--clear-tasks", action="store_true")
    sub.add_argument("--clear-blockers", action="store_true")
    sub.add_argument("--next-action")
    args = parser.parse_args()

    def run():
        config = load_config(args.root, args.config)
        context = verify_live_context(args.root, config, Forge(config))
        if args.command == "init":
            return update(args.root, config, context["login"], init=True)
        if (args.clear_tasks and args.tasks) or (args.clear_blockers and args.blockers):
            raise Blocked("Choose either clearing or replacing each activity field.")
        return update(args.root, config, context["login"], tasks=[] if args.clear_tasks else args.tasks,
                      blockers=[] if args.clear_blockers else args.blockers, next_action=args.next_action)

    return report(run)


if __name__ == "__main__":
    raise SystemExit(main())
