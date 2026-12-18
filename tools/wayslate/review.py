"""Local shadow learning. A decision never applies or moves a lesson."""
import hashlib
import json
import re
from pathlib import Path
from datetime import datetime, timezone

from .common import atomic_write, author, home, locked
from .contracts import encoded, schema, validate


def register(commands):
    p = commands.add_parser("review", help="triage captured lessons")
    p.set_defaults(run=run)
    sub = p.add_subparsers(dest="action", required=True)
    sub.add_parser("list")
    nominate = sub.add_parser("nominate")
    nominate.add_argument("lesson", help="captured inbox filename")
    for field in ("origin", "ownership_level", "severity"):
        choices = schema("learning-candidate")["properties"][field]["enum"]
        nominate.add_argument("--" + field.replace("_", "-"), required=True, choices=choices)
    decide = sub.add_parser("decide")
    decide.add_argument("candidate_id")
    decide.add_argument("decision", choices=schema("steward-decision")["properties"]["decision"]["enum"])
    decide.add_argument("--patch", type=Path, help="bind this decision to the exact proposal bytes")
    decide.add_argument("--reason", required=True)
    sub.add_parser("history").add_argument("candidate_id")


def record(path, contract, **fields):
    data = validate(contract, dict(version=1, at=datetime.now(timezone.utc).isoformat(), **fields))
    if path.exists() or path.is_symlink():
        raise ValueError("record already exists")
    atomic_write(path, encoded(data))
    return data


def history(root, key):
    if not re.fullmatch("[a-f0-9]{64}", key) or (root / key).is_symlink():
        raise ValueError("invalid candidate ID")
    folder = root / key
    candidate = validate("learning-candidate", json.loads((folder / "candidate.json").read_bytes()))
    decisions = []
    if candidate["candidate_id"] != key or candidate["sha256"] != key:
        raise ValueError("candidate mismatch")
    for path in sorted(folder.glob("receipt-*.json")):
        receipt = validate("steward-decision", json.loads(path.read_bytes()))
        if receipt["candidate_id"] != key or receipt["sequence"] != len(decisions) + 1:
            raise ValueError("broken receipt chain")
        decisions.append(receipt)
    return dict(candidate=candidate, decisions=decisions)


def review(args):
    learning = home() / "learning"
    root = learning / "decisions"
    if learning.is_symlink() or root.is_symlink():
        raise ValueError("unsafe learning directory")
    if args.action == "nominate":
        inbox = learning / "inbox"
        path = inbox / args.lesson
        if path.name != args.lesson or path.suffix != ".md" or inbox.is_symlink() or path.is_symlink():
            raise ValueError("expected an inbox lesson filename")
        header, separator, body = path.read_bytes().partition(b"\n---\n\n")
        key = hashlib.sha256(body).hexdigest()
        if not separator or not body.strip() or f"sha: {key}".encode() not in header.splitlines():
            raise ValueError("lesson digest mismatch")
        if (root / key).is_symlink():
            raise ValueError("unsafe candidate directory")
        return record(root / key / "candidate.json", "learning-candidate",
                      candidate_id=key, lesson=args.lesson, sha256=key, origin=args.origin,
                      ownership_level=args.ownership_level, severity=args.severity, nominated_by=author())
    if args.action == "list":
        items = [history(root, p.parent.name) for p in root.glob("*/candidate.json")]
        return sorted(items, key=lambda x: (x["candidate"]["severity"], x["candidate"]["candidate_id"]))
    chain = history(root, args.candidate_id)
    if args.action == "history":
        return chain
    number = len(chain["decisions"]) + 1
    binding = {}
    if getattr(args, "patch", None):
        proposal = args.patch.expanduser()
        if not proposal.is_file():
            proposal = learning / "proposals" / proposal
        binding["patch_sha256"] = hashlib.sha256(proposal.read_bytes()).hexdigest()
    return record(root / args.candidate_id / f"receipt-{number:08d}.json", "steward-decision",
                  candidate_id=args.candidate_id, sequence=number, decision=args.decision,
                  reason=args.reason, steward=author(), **binding)


def run(args):
    with locked(home() / ".wayslate-state/home.lock"):
        print(json.dumps(review(args)))
    return 0
