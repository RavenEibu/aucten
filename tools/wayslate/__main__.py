"""Entry point for python -m wayslate."""
import argparse
from importlib.metadata import PackageNotFoundError, version as pkg_version
import sqlite3
import subprocess
import sys

from . import (
    apply,
    ask,
    check,
    clean,
    discover,
    doctor,
    fleet,
    goal,
    handoff,
    index,
    init_home,
    init_project,
    lang,
    learn,
    mcp_server,
    onboard,
    plan,
    preflight,
    privacy,
    replay,
    review,
    route,
    route_log,
    skills,
    slice_cmd,
    start,
    sync,
    team_status,
    thread,
    upgrade,
    where,
)

HELP_EPILOG = """everyday commands:
  start          guided one-command setup for a new user and project
  ask            query your repositories and assemble a cited context pack
  learn          capture a verified lesson (human-approved before becoming a rule)
  check          verify repository health (manifest, routing, lint, doctor)

setup, rules & skills:
  init-home, init, onboard, preflight, sync, upgrade, skills, lang, goal, index, review, apply

governance, team & advanced:
  where, fleet, team-status
  mcp, route, slice, doctor, discover, privacy-check, plan, handoff-check, thread, clean, replay, route-log
"""


def _wayslate_version():
    try:
        return pkg_version("wayslate")
    except PackageNotFoundError:
        return "0.13.0-pre"


def main():
    parser = argparse.ArgumentParser(
        prog="wayslate",
        description="Wayslate: your knowledge, rules, and learning system for any AI.",
        epilog=HELP_EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {_wayslate_version()}",
    )
    commands = parser.add_subparsers(required=True, metavar="<command>")
    for command in (
        start,
        ask,
        learn,
        check,
        init_home,
        init_project,
        onboard,
        preflight,
        route,
        where,
        fleet,
        team_status,
        slice_cmd,
        doctor,
        discover,
        privacy,
        plan,
        handoff,
        thread,
        clean,
        replay,
        review,
        apply,
        sync,
        upgrade,
        skills,
        lang,
        goal,
        route_log,
        index,
        mcp_server,
    ):
        command.register(commands)
    args = parser.parse_args()
    try:
        return args.run(args)
    except subprocess.CalledProcessError as error:
        if error.stderr:
            print(error.stderr.decode("utf-8", errors="replace").strip(), file=sys.stderr)
        return error.returncode
    except (OSError, ValueError, RuntimeError, sqlite3.Error) as error:
        print(f"wayslate: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
