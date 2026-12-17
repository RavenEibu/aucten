"""Resolve the language preference of the current human."""
import json

from .common import human, read_config


def register(commands):
    parser = commands.add_parser("lang", help="print a human's language preference")
    parser.add_argument("--human")
    parser.add_argument("--json", action="store_true")
    parser.set_defaults(run=run)


def run(args):
    config = read_config("humans")
    login = args.human or human()
    entry = config.get("humans", {}).get(login, {})
    language = entry.get("language") or config.get("default", {}).get("language") or "auto"
    if args.json:
        print(json.dumps({"human": login, "name": entry.get("name", ""), "language": language}, ensure_ascii=False))
    else:
        print(language)
