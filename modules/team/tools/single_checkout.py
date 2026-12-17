#!/usr/bin/env python3
"""Verify that the repository has exactly one registered primary checkout."""

import argparse
from pathlib import Path

from team_common import Blocked, git, git_dir, report


def require_single_checkout(root):
    root = root.resolve(strict=True)
    location = git(root, "rev-parse", "--show-toplevel").removesuffix("\n")
    top = Path(location)
    if not top.is_absolute() or top.resolve() != root:
        raise Blocked("Run from the repository root.")
    listing = git(root, "worktree", "list", "--porcelain", "-z")
    if not listing.endswith("\0\0"):
        raise Blocked("Git returned an incomplete worktree listing.")
    records = listing[:-2].split("\0\0")
    if len(records) != 1:
        raise Blocked(f"Expected one registered checkout, found {len(records)}.")
    location, *fields = records[0].split("\0")
    metadata = [field.partition(" ")[0] for field in fields]
    if (not location.startswith("worktree ") or not location[9:]
            or "HEAD" not in metadata or len(set(metadata)) != len(metadata)
            or set(metadata) - {"HEAD", "branch", "detached"}
            or not Path(location[9:]).is_absolute() or Path(location[9:]).resolve() != root
            or not (root / ".git").is_dir() or (root / ".git").is_symlink()
            or git_dir(root) != root / ".git"):
        raise Blocked("The primary checkout could not be verified.")
    return {"decision": "ALLOW", "worktrees": 1}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    return report(lambda: require_single_checkout(args.root))


if __name__ == "__main__":
    raise SystemExit(main())
