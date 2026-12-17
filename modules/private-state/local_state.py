#!/usr/bin/env python3
"""Read-only local Git freshness manifest for Wayslate workspaces.

By default this script does not contact remotes and does not mutate repositories.
Use --verify-remote to compare the checked-out branch with its remote branch via
git ls-remote, which is also read-only and does not update local refs.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

TIMEOUT = 8


def run_git(repo: Path, *args: str, timeout: int = TIMEOUT) -> tuple[int, str, str]:
    try:
        p = subprocess.run(
            ["git", "-C", str(repo), *args],
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout,
            check=False,
        )
        return p.returncode, p.stdout.strip(), p.stderr.strip()
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 124, "", str(exc)


def sanitize_remote(url: str) -> str:
    return re.sub(r"^(https?://)[^/@]+@", r"\1***@", url)


def git_dir(repo: Path) -> Path | None:
    marker = repo / ".git"
    if marker.is_dir():
        return marker
    if marker.is_file():
        try:
            raw = marker.read_text(encoding="utf-8", errors="replace").strip()
        except OSError:
            return None
        if raw.startswith("gitdir:"):
            p = Path(raw.split(":", 1)[1].strip())
            return p if p.is_absolute() else (repo / p).resolve()
    return None


def iso_mtime(path: Path | None) -> str | None:
    if not path or not path.exists():
        return None
    try:
        return datetime.fromtimestamp(path.stat().st_mtime, tz=timezone.utc).isoformat()
    except OSError:
        return None


def relation(repo: Path, left: str, right: str) -> dict[str, int] | None:
    rc, out, _ = run_git(repo, "rev-list", "--left-right", "--count", f"{left}...{right}")
    if rc != 0:
        return None
    try:
        a, b = [int(x) for x in out.split()]
    except (ValueError, TypeError):
        return None
    return {"ahead": a, "behind": b}


def inspect_repo(repo: Path, verify_remote: bool) -> dict[str, Any]:
    item: dict[str, Any] = {
        "name": repo.name,
        "path": str(repo),
        "freshness": "OFFLINE_LAST_KNOWN",
    }
    rc, inside, err = run_git(repo, "rev-parse", "--is-inside-work-tree")
    if rc != 0 or inside != "true":
        item.update({"error": err or "not a Git worktree", "freshness": "PENDING_VALIDATION"})
        return item

    _, head, _ = run_git(repo, "rev-parse", "HEAD")
    _, branch, _ = run_git(repo, "branch", "--show-current")
    rc_worktree, _, _ = run_git(repo, "diff", "--quiet", "--")
    rc_index, _, _ = run_git(repo, "diff", "--cached", "--quiet", "--")
    _, untracked, _ = run_git(repo, "ls-files", "--others", "--exclude-standard")
    dirty = (rc_worktree == 1) or (rc_index == 1) or bool(untracked)
    item.update({"head": head or None, "branch": branch or "DETACHED", "dirty": dirty})

    _, upstream, _ = run_git(repo, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}")
    if upstream:
        item["upstream"] = upstream
        _, upstream_head, _ = run_git(repo, "rev-parse", upstream)
        item["upstream_local_ref"] = upstream_head or None
        rel = relation(repo, "HEAD", upstream)
        if rel:
            item["local_vs_upstream_ref"] = rel

    gd = git_dir(repo)
    item["last_fetch_utc"] = iso_mtime(gd / "FETCH_HEAD" if gd else None)

    remote = None
    remote_branch = branch or None
    if upstream and "/" in upstream:
        remote, remote_branch = upstream.split("/", 1)
    elif branch:
        remote = "origin"

    if remote:
        rc, url, _ = run_git(repo, "remote", "get-url", remote)
        if rc == 0 and url:
            item["remote"] = remote
            item["remote_url"] = sanitize_remote(url)

    if verify_remote and remote and remote_branch:
        rc, out, err = run_git(repo, "ls-remote", "--heads", remote, f"refs/heads/{remote_branch}")
        if rc == 0:
            remote_head = out.split()[0] if out else None
            item["remote_head"] = remote_head
            item["freshness"] = "ONLINE_VERIFIED"
            if remote_head and head:
                if remote_head == head:
                    item["remote_relation"] = "MATCH"
                else:
                    rc_present, _, _ = run_git(repo, "cat-file", "-e", f"{remote_head}^{{commit}}")
                    if rc_present == 0:
                        rel = relation(repo, "HEAD", remote_head)
                        item["remote_relation"] = rel or "DIFFERENT"
                    else:
                        item["remote_relation"] = "DIFFERENT_REMOTE_OBJECT_NOT_LOCAL"
        else:
            item["remote_check_error"] = err or "remote verification failed"
            item["freshness"] = "PENDING_VALIDATION"

    return item


def discover(workspace: Path) -> list[Path]:
    if (workspace / ".git").exists():
        return [workspace]
    try:
        children = sorted(workspace.iterdir(), key=lambda p: p.name.lower())
    except OSError:
        return []
    return [p for p in children if p.is_dir() and (p / ".git").exists()]


def main() -> int:
    here = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Generate read-only local Git freshness metadata.")
    parser.add_argument("--workspace", type=Path, default=here.parents[1])
    parser.add_argument("--repo", action="append", type=Path, default=[])
    parser.add_argument("--verify-remote", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    workspace = args.workspace.expanduser().resolve()
    repos = [p.expanduser().resolve() for p in args.repo] if args.repo else discover(workspace)
    data = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "mode": "ONLINE_VERIFY_READ_ONLY" if args.verify_remote else "LOCAL_ONLY_READ_ONLY",
        "workspace": str(workspace),
        "repositories": [inspect_repo(p, args.verify_remote) for p in repos],
    }

    payload = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        out = args.output.expanduser()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(payload, encoding="utf-8")
    else:
        sys.stdout.write(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
