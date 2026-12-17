"""Plan or explicitly apply workspace cleanup."""
import json

from ephemeral_workspace import clean


def register(commands):
    p = commands.add_parser("clean", help="inspect or apply the exact-file cleanup manifest")
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--plan", action="store_true")
    mode.add_argument("--apply", action="store_true")
    p.set_defaults(run=run)


def run(args):
    print(json.dumps(clean(args.apply)))
    return 0
