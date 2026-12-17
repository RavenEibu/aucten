#!/usr/bin/env python3
"""E0.6 experimental, synthetic-only, phase-scoped section pointer planner.

Purely local filesystem reads. No runtime integration, token count, RAG semantic
claims, deployment effects, credential access, or automatic authority grants.
An explicit manifest must declare source SHA-256 and mandatory sections.
"""
from __future__ import annotations

import hashlib
import re
from pathlib import Path, PurePosixPath
from typing import Any

PHASES = frozenset({"triage", "investigation", "design"})
STATES = frozenset({"ACTIVE", "HISTORICAL_ONLY"})
DIGEST = re.compile(r"[0-9a-f]{64}\Z")
MAX_ENTRIES = 48
MAX_SOURCE_BYTES = 2_000_000


def _blocked(base: dict[str, Any], reason: str, **extra: Any) -> dict[str, Any]:
    return {**base, "status": "BLOCKED", "reason": reason, **extra}


def _read_source(root: Path, name: str) -> tuple[str, bytes]:
    if not isinstance(name, str) or "\\" in name or "\x00" in name:
        raise ValueError("INVALID_SOURCE_PATH")
    rel = PurePosixPath(name)
    if (rel.is_absolute() or not rel.parts or ".." in rel.parts
            or any(part.startswith(".") for part in rel.parts)):
        raise ValueError("UNSAFE_SOURCE_PATH")
    path = root
    for part in rel.parts:
        path = path / part
        if path.is_symlink():
            raise ValueError("SYMLINK_SOURCE_DENIED")
    if not path.is_file() or not path.resolve().is_relative_to(root):
        raise ValueError("SOURCE_NOT_IN_ROOT")
    before = path.stat()
    if before.st_size > MAX_SOURCE_BYTES:
        raise ValueError("SOURCE_TOO_LARGE")
    raw = path.read_bytes()
    after = path.stat()
    if (before.st_ino, before.st_size, before.st_mtime_ns) != (after.st_ino, after.st_size, after.st_mtime_ns):
        raise ValueError("SOURCE_CHANGED_WHILE_READING")
    if len(raw) > MAX_SOURCE_BYTES:
        raise ValueError("SOURCE_TOO_LARGE")
    return str(rel), raw


def select_phase(root: Path, manifest: dict[str, Any], phase: str, budget_bytes: int) -> dict[str, Any]:
    """Return *review-only* byte-bounded pointers, not assembled prompt text."""
    base = {
        "schema": "framework/experimental-e0.6-phase-pointers/v1",
        "phase": phase,
        "data_class": "FULLY_SYNTHETIC",
        "source_ref_verified": False,
        "model_token_count": None,
        "semantic_sufficiency": "NOT_EVALUATED",
        "runtime_effect": "NOT_VERIFIED",
        "eligible_for_promotion": False,
    }
    if (not isinstance(manifest, dict) or manifest.get("data_class") != "FULLY_SYNTHETIC"
            or not isinstance(phase, str) or phase not in PHASES or type(budget_bytes) is not int
            or not 1 <= budget_bytes <= MAX_SOURCE_BYTES):
        return _blocked(base, "INVALID_SYNTHETIC_SCOPE_OR_BUDGET")
    entries = manifest.get("sections")
    if not isinstance(entries, list) or not 1 <= len(entries) <= MAX_ENTRIES:
        return _blocked(base, "INVALID_SECTION_MANIFEST")
    if not isinstance(root, Path):
        return _blocked(base, "ROOT_UNAVAILABLE")
    try:
        selected_root = root.resolve(strict=True)
        if not selected_root.is_dir():
            return _blocked(base, "ROOT_NOT_DIRECTORY")
    except (OSError, TypeError, ValueError):
        return _blocked(base, "ROOT_UNAVAILABLE")

    resolved: list[dict[str, Any]] = []
    seen = set()
    spans: dict[str, list[tuple[int, int]]] = {}
    for entry in entries:
        if not isinstance(entry, dict):
            return _blocked(base, "INVALID_SECTION_ENTRY")
        phases, required, state, priority = (entry.get("phases"), entry.get("required"),
                                              entry.get("state"), entry.get("priority"))
        if (not isinstance(phases, list) or not phases or any(not isinstance(p, str) or p not in PHASES for p in phases)
                or len(phases) != len(set(phases)) or type(required) is not bool
                or not isinstance(state, str) or state not in STATES or type(priority) is not int or not 0 <= priority <= 1000):
            return _blocked(base, "INVALID_SECTION_POLICY")
        if phase not in phases:
            continue
        name, start, end = entry.get("path"), entry.get("line_start"), entry.get("line_end")
        digest, heading = entry.get("file_sha256"), entry.get("heading_path")
        if (type(start) is not int or type(end) is not int or start < 1 or end < start
                or not isinstance(digest, str) or not DIGEST.fullmatch(digest)
                or not isinstance(heading, list) or not heading
                or not all(isinstance(x, str) and x.strip() for x in heading)):
            return _blocked(base, "INVALID_SECTION_POINTER")
        if state == "HISTORICAL_ONLY":
            if required:
                return _blocked(base, "REQUIRED_HISTORICAL_SECTION")
            continue
        try:
            relative, raw = _read_source(selected_root, name)
            if hashlib.sha256(raw).hexdigest() != digest:
                return _blocked(base, "STALE_SOURCE_SHA256", path=relative)
            lines = raw.splitlines(keepends=True)
            if end > len(lines):
                return _blocked(base, "SOURCE_LINE_SPAN_INVALID", path=relative)
            span = b"".join(lines[start - 1:end])
        except (OSError, ValueError, TypeError) as exc:
            return _blocked(base, str(exc))
        key = (relative, start, end)
        if key in seen:
            return _blocked(base, "DUPLICATE_SECTION")
        for previous_start, previous_end in spans.get(relative, []):
            if start <= previous_end and previous_start <= end:
                return _blocked(base, "OVERLAPPING_SECTIONS")
        seen.add(key)
        spans.setdefault(relative, []).append((start, end))
        resolved.append({
            "path": relative, "line_start": start, "line_end": end,
            "heading_path": heading[:], "required": required, "priority": priority,
            "file_sha256": digest, "section_sha256": hashlib.sha256(span).hexdigest(),
            "section_utf8_bytes": len(span),
        })

    mandatory = sorted((v for v in resolved if v["required"]), key=_sort_key)
    optional = sorted((v for v in resolved if not v["required"]), key=_sort_key)
    if not mandatory:
        return _blocked(base, "NO_REQUIRED_SECTIONS")
    mandatory_bytes = sum(v["section_utf8_bytes"] for v in mandatory)
    if mandatory_bytes > budget_bytes:
        return _blocked(base, "REQUIRED_EXCEEDS_BYTE_BUDGET", required_bytes=mandatory_bytes,
                        budget_bytes=budget_bytes)
    selected = list(mandatory)
    total = mandatory_bytes
    skipped_optional = []
    for entry in optional:
        if total + entry["section_utf8_bytes"] > budget_bytes:
            skipped_optional.append({"path": entry["path"], "line_start": entry["line_start"]})
        else:
            selected.append(entry)
            total += entry["section_utf8_bytes"]
    return {
        **base, "status": "PLAN_REQUIRES_REVIEW", "budget_bytes": budget_bytes,
        "required_bytes": mandatory_bytes, "selected_bytes": total,
        "selected": selected, "skipped_optional": skipped_optional,
        "text_materialized_for_model": False,
    }


def _sort_key(item: dict[str, Any]) -> tuple[int, str, int, int]:
    return item["priority"], item["path"], item["line_start"], item["line_end"]
