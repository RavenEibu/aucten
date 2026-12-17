"""Read-only enrollment hints from one explicitly approved directory."""
import argparse
import json
import os
import re
import stat
from itertools import islice
from pathlib import Path

MAX_DEPTH = 32
MAX_FILES = 100_000
VCS = {".git", ".hg", ".svn", ".bzr", "_darcs"}


def linked(path):
    info = path.lstat()
    return stat.S_ISLNK(info.st_mode) or bool(getattr(info, "st_file_attributes", 0) & 0x400)


def git_head(directory):
    """Read at most HEAD and one loose ref. Never follow gitfiles or config."""
    def read(parts):
        target = directory
        for part in parts:
            target /= part
            if linked(target):
                return ""
        if not target.is_file():
            return ""
        with target.open("rb") as stream:
            data = stream.read(513)
            return data.decode("ascii").strip() if len(data) <= 512 else ""

    try:
        head = read(["HEAD"])
        if re.fullmatch(r"ref: refs/[A-Za-z0-9_./-]+", head):
            parts = head[5:].split("/")
            if len(parts) > 16 or any(p in ("", ".", "..") for p in parts):
                return "UNKNOWN"
            head = read(parts)
        if re.fullmatch(r"[0-9a-f]{40}(?:[0-9a-f]{24})?", head):
            return head
    except (OSError, UnicodeError):
        pass
    return "UNKNOWN"


def discover(root, max_depth=4, max_files=1000):
    if not root or not str(root).strip() or ".." in Path(root).parts:
        raise ValueError("provide an approved root without parent traversal")
    root = Path(root).absolute()
    if any(p.casefold() in VCS for p in root.parts):
        raise ValueError("VCS internals cannot be approved roots")
    if any(linked(p) for p in [*reversed(root.parents), root]) or not root.is_dir():
        raise ValueError("approved root must be a real directory")
    if not 0 <= max_depth <= MAX_DEPTH or not 1 <= max_files <= MAX_FILES:
        raise ValueError("invalid discovery limits")
    candidates = []
    reasons = set()
    visited = 0

    def walk(directory, depth):
        nonlocal visited
        try:
            with os.scandir(directory) as entries:
                batch = list(islice(entries, max_files - visited + 1))
            # A partial directory listing has no portable ordering.
            if len(batch) > max_files - visited:
                visited = max_files
                reasons.add("FILE_LIMIT")
                return
            visited += len(batch)
            children = []
            markers = []
            head = "UNKNOWN"
            for entry in sorted(batch, key=lambda e: e.name):
                path = Path(entry.path)
                if linked(path):
                    reasons.add("LINK_SKIPPED")
                elif entry.name == ".git" and (path.is_dir() or path.is_file()):
                    markers.append(".git")
                    if path.is_dir():
                        head = git_head(path)
                elif entry.name.casefold() in VCS:
                    continue
                elif path.is_dir():
                    children.append(path)
                elif entry.name in ("CONTEXT.toml", "AI_BOOTSTRAP.md") and path.is_file():
                    markers.append(entry.name)
            if markers:
                candidates.append({"path": directory.relative_to(root).as_posix(),
                                   "markers": markers, "commit": head})
            for child in children:
                if depth == max_depth:
                    reasons.add("DEPTH_LIMIT")
                elif visited == max_files:
                    reasons.add("FILE_LIMIT")
                else:
                    walk(child, depth + 1)
        except OSError:
            reasons.add("UNREADABLE")

    walk(root, 0)
    truncated = bool(reasons & {"DEPTH_LIMIT", "FILE_LIMIT"})
    return {"state": "TRUNCATED" if truncated else "UNKNOWN" if reasons else "COMPLETE",
            "unobserved": "UNKNOWN", "reasons": sorted(reasons), "visited": visited,
            "candidates": sorted(candidates, key=lambda c: c["path"])}


def configure(parser):
    parser.add_argument("--root", required=True)
    parser.add_argument("--max-depth", type=int, default=4)
    parser.add_argument("--max-files", type=int, default=1000)
    parser.add_argument("--json", action="store_true")
    parser.set_defaults(run=run)


def run(args):
    result = discover(args.root, args.max_depth, args.max_files)
    if args.json:
        print(json.dumps(result))
    else:
        print(result["state"], *result["reasons"], "unobserved=UNKNOWN")
        for item in result["candidates"]:
            print("candidate", item["path"], item["commit"])
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    configure(parser)
    try:
        raise SystemExit(run(parser.parse_args()))
    except (ValueError, OSError) as error:
        parser.error(str(error))
