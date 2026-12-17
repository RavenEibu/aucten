"""Entry point for python -m aucten."""
import argparse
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
    goal,
    handoff,
    index,
    init_home,
    init_project,
    lang,
    learn,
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
    thread,
)

HELP_EPILOG = """everyday commands:
  start          guided one-command setup for a new user and project
  ask            query your repositories and assemble a cited context pack
  learn          capture a verified lesson (human-approved before becoming a rule)
  check          verify repository health (manifest, routing, lint, doctor)

setup, rules & skills:
  init-home, init, onboard, preflight, sync, skills, lang, goal, index, review, apply

governance, team & advanced:
  route, slice, doctor, discover, privacy-check, plan, handoff-check, thread, clean, replay, route-log
"""


def main():
    parser = argparse.ArgumentParser(
        prog="aucten",
        description="Aucten — your knowledge, rules, and learning system for any AI.",
        epilog=HELP_EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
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
        skills,
        lang,
        goal,
        route_log,
        index,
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
        print(f"aucten: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
