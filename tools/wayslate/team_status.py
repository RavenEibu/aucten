"""CLI adapter for Git branch coordination and committed receipts."""
import json
from pathlib import Path

from modules.team.git_coordination import branch_receipt, classify_drift, user_branches


def register(commands):
    parser = commands.add_parser("team-status", help="compare local user branches against main")
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--main", default="main", help="local base branch")
    parser.add_argument("--branch", action="append", help="local user/* branch (repeatable)")
    parser.add_argument("--receipt", help="read a committed receipt at this repository-relative path (supports {user} placeholder)")
    parser.add_argument("--json", action="store_true")
    parser.set_defaults(run=run)


def run(args):
    repo = args.repo.expanduser().resolve()
    branches = args.branch if args.branch is not None else user_branches(repo)
    rows = [classify_drift(repo, branch, main=args.main) for branch in sorted(set(branches))]
    had_invalid_receipt = False
    if args.receipt:
        for row in rows:
            user_slug = row["branch"].removeprefix("user/")
            receipt_path = args.receipt.replace("{user}", user_slug)
            row["receipt_path"] = receipt_path
            try:
                row.update(branch_receipt(repo, row["user_head"], receipt_path, expected_branch=row["branch"]))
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
    return 1 if had_invalid_receipt else 0
