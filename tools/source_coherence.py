#!/usr/bin/env python3
"""Inspect Git source/remote topology and gate material source actions.

The tool is intentionally read-only. It does not fetch, push, reset, clean,
checkout or mutate refs. It only inspects local Git configuration/state and
returns a structured preflight decision.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
from typing import Any


class CoherenceError(RuntimeError):
    pass


def _run(repo: Path, *args: str) -> subprocess.CompletedProcess[bytes]:
    try:
        return subprocess.run(
            ["git", "-C", str(repo), *args],
            capture_output=True,
            timeout=30,
            env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise CoherenceError(f"git invocation failed: {exc}") from exc


def _git(repo: Path, *args: str) -> str:
    proc = _run(repo, *args)
    if proc.returncode != 0:
        err = proc.stderr.decode("utf-8", errors="replace").strip()
        raise CoherenceError(f"git {' '.join(args)} failed rc={proc.returncode}: {err}")
    return proc.stdout.decode("utf-8", errors="replace").strip()


def _lines(text: str) -> list[str]:
    return [line for line in (x.strip() for x in text.splitlines()) if line]


def _optional(repo: Path, *args: str) -> str | None:
    proc = _run(repo, *args)
    if proc.returncode != 0:
        return None
    text = proc.stdout.decode("utf-8", errors="replace").strip()
    return text or None


def inspect_repository(repo: Path, remote: str = "origin") -> dict[str, Any]:
    repo = repo.resolve()
    if not repo.exists():
        raise CoherenceError(f"repository path does not exist: {repo}")
    inside = _optional(repo, "rev-parse", "--is-inside-work-tree")
    if inside != "true":
        raise CoherenceError(f"not a Git worktree: {repo}")

    head = _optional(repo, "rev-parse", "HEAD")
    branch = _optional(repo, "branch", "--show-current") or "DETACHED"

    status_raw = _git(repo, "status", "--porcelain=v1", "--untracked-files=all")
    status_lines = _lines(status_raw)
    changed_paths: list[str] = []
    tracked_dirty = 0
    untracked = 0
    for line in status_lines:
        if len(line) < 4:
            continue
        code = line[:2]
        path = line[3:]
        changed_paths.append(path)
        if code == "??":
            untracked += 1
        else:
            tracked_dirty += 1

    remotes = _lines(_git(repo, "remote"))
    remote_exists = remote in remotes

    raw_fetch_urls: list[str] = []
    raw_push_urls: list[str] = []
    effective_fetch_urls: list[str] = []
    effective_push_urls: list[str] = []
    fetch_refspecs: list[str] = []
    if remote_exists:
        raw_fetch_urls = _lines(_optional(repo, "config", "--get-all", f"remote.{remote}.url") or "")
        raw_push_urls = _lines(_optional(repo, "config", "--get-all", f"remote.{remote}.pushurl") or "")
        effective_fetch_urls = _lines(_optional(repo, "remote", "get-url", "--all", remote) or "")
        effective_push_urls = _lines(_optional(repo, "remote", "get-url", "--push", "--all", remote) or "")
        fetch_refspecs = _lines(_optional(repo, "config", "--get-all", f"remote.{remote}.fetch") or "")

    rewrites = _lines(_optional(repo, "config", "--get-regexp", r"^url\..*\.(insteadOf|pushInsteadOf)$") or "")

    branch_remote = None
    branch_merge = None
    upstream = None
    if branch != "DETACHED":
        branch_remote = _optional(repo, "config", "--get", f"branch.{branch}.remote")
        branch_merge = _optional(repo, "config", "--get", f"branch.{branch}.merge")
        upstream = _optional(repo, "rev-parse", "--abbrev-ref", "@{upstream}")

    fetch_set = set(effective_fetch_urls)
    push_set = set(effective_push_urls)
    if not remote_exists:
        topology = "REMOTE_MISSING"
    elif fetch_set == push_set:
        topology = "SYMMETRIC_REMOTE"
    else:
        topology = "SPLIT_FETCH_PUSH"

    observations: list[str] = []
    if topology == "SPLIT_FETCH_PUSH":
        observations.append("FETCH_TRANSPORT_DIFFERS_FROM_PUSH_SURFACE")
    if status_lines:
        observations.append("WORKTREE_DIRTY")
    if branch == "DETACHED":
        observations.append("DETACHED_HEAD")
    elif not upstream:
        observations.append("UPSTREAM_UNRESOLVED")
    if rewrites:
        observations.append("URL_REWRITE_CONFIG_PRESENT")
    if remote_exists and not fetch_refspecs:
        observations.append("FETCH_REFSPEC_UNRESOLVED")

    return {
        "version": 1,
        "status": "OBSERVED",
        "repository": str(repo),
        "head": head,
        "branch": branch,
        "worktree": {
            "state": "DIRTY" if status_lines else "CLEAN",
            "tracked_dirty": tracked_dirty,
            "untracked": untracked,
            "changed_paths": changed_paths,
        },
        "remote": {
            "name": remote,
            "exists": remote_exists,
            "topology": topology,
            "raw_fetch_urls": raw_fetch_urls,
            "raw_push_urls": raw_push_urls,
            "effective_fetch_urls": effective_fetch_urls,
            "effective_push_urls": effective_push_urls,
            "fetch_refspecs": fetch_refspecs,
            "branch_remote": branch_remote,
            "branch_merge": branch_merge,
            "upstream": upstream,
            "url_rewrites": rewrites,
        },
        "observations": observations,
        "authority_proven": False,
        "authorization_granted": False,
    }


def _unique_urls(values: list[str]) -> list[str]:
    return sorted(set(values))


def plan_action(
    snapshot: dict[str, Any],
    intent: str,
    *,
    target_role: str | None = None,
    explicit_url: str | None = None,
) -> dict[str, Any]:
    remote = snapshot["remote"]
    worktree = snapshot["worktree"]
    reasons: list[str] = []
    target_urls: list[str] = []

    if intent == "INSPECT":
        return {
            "version": 1,
            "status": "PASS",
            "intent": intent,
            "target_role": None,
            "target_urls": [],
            "reasons": [],
            "authorization_granted": False,
        }

    if intent == "FETCH":
        target_role = "FETCH_SURFACE"
        target_urls = _unique_urls(remote["effective_fetch_urls"])
        if not remote["exists"]:
            reasons.append("REMOTE_MISSING")
        if not target_urls:
            reasons.append("FETCH_SURFACE_UNRESOLVED")

    elif intent in {"PUBLISH", "DELETE_REMOTE_REF"}:
        if target_role not in {"FETCH_SURFACE", "PUSH_SURFACE", "EXPLICIT_ENDPOINT"}:
            reasons.append("EXPLICIT_REMOTE_ROLE_REQUIRED")
        elif target_role == "FETCH_SURFACE":
            target_urls = _unique_urls(remote["effective_fetch_urls"])
            if not target_urls:
                reasons.append("FETCH_SURFACE_UNRESOLVED")
        elif target_role == "PUSH_SURFACE":
            target_urls = _unique_urls(remote["effective_push_urls"])
            if not target_urls:
                reasons.append("PUSH_SURFACE_UNRESOLVED")
        else:
            if not explicit_url:
                reasons.append("EXPLICIT_ENDPOINT_REQUIRED")
            else:
                target_urls = [explicit_url]
        if len(target_urls) > 1:
            reasons.append("MULTIPLE_TARGET_ENDPOINTS_REQUIRE_NARROWING")

    elif intent == "DESTRUCTIVE_LOCAL_RECONCILE":
        if worktree["state"] != "CLEAN":
            reasons.append("PRESERVE_LOCAL_DELTA_BEFORE_DESTRUCTIVE_RECONCILIATION")
        if snapshot["branch"] == "DETACHED":
            reasons.append("DETACHED_HEAD_REQUIRES_EXPLICIT_BASE")
        elif not remote.get("upstream"):
            reasons.append("UPSTREAM_UNRESOLVED")

    else:
        reasons.append("UNKNOWN_INTENT")

    return {
        "version": 1,
        "status": "BLOCK" if reasons else "PASS",
        "intent": intent,
        "target_role": target_role,
        "target_urls": target_urls,
        "reasons": reasons,
        "authorization_granted": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--remote", default="origin")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("inspect")
    plan = sub.add_parser("plan")
    plan.add_argument(
        "--intent",
        required=True,
        choices=["INSPECT", "FETCH", "PUBLISH", "DELETE_REMOTE_REF", "DESTRUCTIVE_LOCAL_RECONCILE"],
    )
    plan.add_argument(
        "--target-role",
        choices=["FETCH_SURFACE", "PUSH_SURFACE", "EXPLICIT_ENDPOINT"],
    )
    plan.add_argument("--explicit-url")
    args = parser.parse_args()

    try:
        snapshot = inspect_repository(args.repo, args.remote)
        result = snapshot if args.command == "inspect" else plan_action(
            snapshot,
            args.intent,
            target_role=args.target_role,
            explicit_url=args.explicit_url,
        )
    except CoherenceError as exc:
        print(json.dumps({"status": "FAIL", "error": str(exc)}, indent=2))
        return 2

    print(json.dumps(result, indent=2, ensure_ascii=False))
    if args.command == "plan" and result["status"] == "BLOCK":
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
