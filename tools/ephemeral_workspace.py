"""Explicit cleanup of individually owned files, never directory trees."""
import hashlib
import json
import re
from pathlib import Path

from wayslate.common import home, human, locked
from wayslate.contracts import validate


def exact(base, relative):
    path = Path(relative)
    if (path.is_absolute() or path.as_posix() != relative or ".." in path.parts
            or not path.parts or "\\" in relative or path.drive):
        raise ValueError("expected an exact relative file path")
    current = base
    for part in path.parts:
        current /= part
        if current.is_symlink():
            raise ValueError("symlink in workspace path")
    return current


def verify(path, digest):
    if path.is_symlink() or not path.is_file() or path.stat().st_nlink != 1:
        raise ValueError("expected an exclusively owned regular file")
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("content changed")


def inspect(root, owner, entry):
    relative = entry["path"]
    source = exact(exact(root, f"ephemeral/{owner}"), relative)
    verify(source, entry["sha256"])
    destination = None
    if entry["disposition"] == "PROMOTE_THEN_DELETE":
        destination = exact(exact(root, f"promoted/{owner}"), relative)
        if destination.exists():
            verify(destination, entry["sha256"])
    return source, destination


def cleanup(root, owner, manifest, apply=False):
    validate("ephemeral-workspace", manifest)
    if owner != manifest["owner"] or not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*", owner):
        raise ValueError("workspace owner mismatch")
    plan = []
    seen = set()
    for entry in manifest["entries"]:
        item = entry.copy()
        if entry["path"] in seen:
            raise ValueError("duplicate ownership entry")
        seen.add(entry["path"])
        try:
            inspect(root, owner, entry)
        except (OSError, ValueError):
            item["disposition"] = "UNKNOWN_DO_NOT_DELETE"
        plan.append(item)
    if not apply:
        return plan
    if any(item["disposition"] == "UNKNOWN_DO_NOT_DELETE" for item in plan):
        raise ValueError("unknown ownership or disposition, no cleanup performed")
    for item in plan:
        if item["disposition"] == "RETAIN_ACTIVE":
            continue
        source, destination = inspect(root, owner, item)
        if destination is not None:
            if not destination.exists():
                destination.parent.mkdir(parents=True, exist_ok=True)
                with destination.open("xb") as stream:
                    stream.write(source.read_bytes())
            verify(destination, item["sha256"])
        # Recheck every path component after the copy, including parent links.
        inspect(root, owner, item)
        source.unlink()
    return plan


def clean(apply):
    root = home()
    path = exact(root, ".wayslate-state/ephemeral.json")
    if not apply:
        return cleanup(root, human(), json.loads(path.read_bytes()))
    with locked(root / ".wayslate-state/cleanup.lock"):
        return cleanup(root, human(), json.loads(path.read_bytes()), apply=True)
