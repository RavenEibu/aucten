"""CLI adapter for Git branch coordination and committed receipts."""
from datetime import datetime, timezone
import json
from pathlib import Path

from .common import atomic_write
from modules.team.git_coordination import branch_receipt, classify_drift, local_git, make_receipt, user_branches


def register(commands):
    parser = commands.add_parser("team-status", help="compare local (and optionally remote) user branches against main")
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--main", default="main", help="local base branch")
    parser.add_argument("--branch", action="append", help="user/* branch (repeatable)")
    parser.add_argument("--include-remote", action="store_true", help="also include origin/user/* remote-tracking branches")
    parser.add_argument("--no-fail-on-conflict", action="store_true", help="exit 0 even when CONFLICT branches are present")
    parser.add_argument("--receipt", help="read a committed receipt at this repository-relative path (supports {user} placeholder)")
    parser.add_argument("--write-receipt", type=Path, help="write a schema-validated receipt JSON file for the current branch")
    parser.add_argument("--user", help="user_id for --write-receipt")
    parser.add_argument("--task", default="active-work", help="active_task summary for --write-receipt")
    parser.add_argument("--epoch", type=int, default=1, help="monotonic receipt epoch for --write-receipt")
    parser.add_argument("--json", action="store_true")
    parser.set_defaults(run=run)


def _write_branch_receipt(repo: Path, args) -> int:
    user_id = args.user
    if not user_id:
        raise ValueError("--write-receipt requires --user <user_id>")
    branch_out = local_git(repo, "rev-parse", "--abbrev-ref", "HEAD")
    branch = branch_out.stdout.decode("utf-8").strip() if branch_out.returncode == 0 else f"user/{user_id}"
    if not branch.startswith("user/"):
        branch = f"user/{user_id}"
    payload = make_receipt(
        user_id=user_id,
        branch=branch,
        updated_at=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        epoch=args.epoch,
        active_task=args.task,
    )
    target = args.write_receipt.expanduser()
    if not target.is_absolute():
        target = (repo / target).resolve()
    atomic_write(target, (json.dumps(payload, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))
    print(json.dumps(payload, indent=2, ensure_ascii=False) if args.json else f"receipt: wrote {target}")
    return 0


def run(args):
    repo = args.repo.expanduser().resolve()
    if getattr(args, "write_receipt", None):
        return _write_branch_receipt(repo, args)
    include_remote = getattr(args, "include_remote", False)
    branches = args.branch if args.branch is not None else user_branches(repo, include_remote=include_remote)
    rows = [classify_drift(repo, branch, main=args.main) for branch in sorted(set(branches))]
    had_invalid_receipt = False
    had_conflict = any(row["classification"] == "CONFLICT" for row in rows)
    if args.receipt:
        for row in rows:
            branch_name = row["branch"]
            logical = branch_name.split("/", 1)[1] if "/" in branch_name and not branch_name.startswith("user/") else branch_name
            user_slug = logical.removeprefix("user/")
            receipt_path = args.receipt.replace("{user}", user_slug)
            row["receipt_path"] = receipt_path
            try:
                row.update(branch_receipt(repo, row["user_head"], receipt_path, expected_branch=logical))
                row["receipt_status"] = "OK"
            except ValueError as exc:
                msg = str(exc)
                if "is missing" in msg:
                    row["receipt_status"] = "MISSING"
                else:
                    row["receipt_status"] = "INVALID"
                    had_invalid_receipt = True
                row["receipt_error"] = msg
    if args.json:
        print(json.dumps({"branches": rows}, ensure_ascii=False, indent=2))
    elif not rows:
        print("No local user branches.")
    else:
        for row in rows:
            print(f"{row['branch']} vs {row['main']}: {row['classification']}")
            for path in row["overlap"]:
                print(f"  {path}")
            if "receipt" in row:
                print("  " + json.dumps(row["receipt"], ensure_ascii=False, sort_keys=True))
            elif "receipt_status" in row:
                print(f"  receipt {row['receipt_status']}: {row.get('receipt_error', '')}")
    if had_invalid_receipt:
        return 1
    if had_conflict and not getattr(args, "no_fail_on_conflict", False):
        return 2
    return 0
