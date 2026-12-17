"""CLI subcommand `wayslate handoff-check` for F-036 handoff preflight."""
from __future__ import annotations

import json
import sys
from pathlib import Path

if __package__ == "wayslate":
    import handoff_preflight
else:
    from .. import handoff_preflight


def register(commands):
    parser = commands.add_parser("handoff-check", help="preflight-check an execution handoff manifest")
    parser.add_argument("manifest", type=Path, help="path to handoff JSON or directory containing handoff.json")
    parser.add_argument("--blocker", type=Path, default=None, help="optional BlockerPacket JSON path")
    parser.add_argument("--json", action="store_true", dest="as_json", help="emit JSON output")
    parser.set_defaults(run=run)


def run(args):
    blocker_data = None
    if args.blocker is not None:
        blocker_data = json.loads(args.blocker.read_text(encoding="utf-8"))
    result = handoff_preflight.preflight_handoff(args.manifest, blocker_packet=blocker_data)
    if args.as_json:
        print(json.dumps(result, indent=2))
    else:
        if result["ok"]:
            print(
                f"OK: handoff {result['handoff_id']} ({result['failure_class']}) "
                f"-> {result['logical_environment_id']} ({len(result['checked_files'])} payload files)"
            )
        else:
            for err in result["errors"]:
                print(f"handoff-check: {err}", file=sys.stderr)
    return 0 if result["ok"] else 1
