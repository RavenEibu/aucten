#!/usr/bin/env python3
"""Output Token Profiles & Delta-First Compaction Verifier (#23).

Defines machine-checked output profiles by intent:
  - re-entry
  - task-delta
  - diagnosis
  - adr
  - evidence
  - audit

Verifies compacted outputs against:
  - byte and line budget bounds
  - zero silent truncation
  - exact ID and SHA retention
  - reversible references (file/line/ref pointers)
  - delta-first ordering
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class OutputProfile:
    intent: str
    max_bytes: int
    max_lines: int
    require_reversible_refs: bool
    require_delta_first: bool
    require_exact_ids_shas: bool
    forbid_silent_truncation: bool


PROFILES: dict[str, OutputProfile] = {
    "re-entry": OutputProfile(
        intent="re-entry",
        max_bytes=2048,
        max_lines=40,
        require_reversible_refs=True,
        require_delta_first=True,
        require_exact_ids_shas=True,
        forbid_silent_truncation=True,
    ),
    "task-delta": OutputProfile(
        intent="task-delta",
        max_bytes=1536,
        max_lines=30,
        require_reversible_refs=True,
        require_delta_first=True,
        require_exact_ids_shas=True,
        forbid_silent_truncation=True,
    ),
    "diagnosis": OutputProfile(
        intent="diagnosis",
        max_bytes=4096,
        max_lines=80,
        require_reversible_refs=True,
        require_delta_first=True,
        require_exact_ids_shas=True,
        forbid_silent_truncation=True,
    ),
    "adr": OutputProfile(
        intent="adr",
        max_bytes=6144,
        max_lines=120,
        require_reversible_refs=True,
        require_delta_first=False,
        require_exact_ids_shas=True,
        forbid_silent_truncation=True,
    ),
    "evidence": OutputProfile(
        intent="evidence",
        max_bytes=8192,
        max_lines=160,
        require_reversible_refs=True,
        require_delta_first=False,
        require_exact_ids_shas=True,
        forbid_silent_truncation=True,
    ),
    "audit": OutputProfile(
        intent="audit",
        max_bytes=16384,
        max_lines=320,
        require_reversible_refs=True,
        require_delta_first=False,
        require_exact_ids_shas=True,
        forbid_silent_truncation=True,
    ),
}

_SHA256_RE = re.compile(r"\bsha256:[0-9a-f]{16,64}\b")
_GIT_SHA_RE = re.compile(r"\b(?=[0-9a-f]*[0-9])(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\b")
_STRUCTURED_ID_RE = re.compile(r"\b(?:F|TASK|ADR|PR|CASE)-\d+\b|\b(?:blk|handoff)-[A-Za-z0-9_-]+\b")

_TRUNCATION_RE = re.compile(r"(\.\.\.|…|\[truncated\]|<truncated>|\btruncated\b|\bomitted\b)", re.IGNORECASE)
_REVERSIBLE_REF_RE = re.compile(
    r"(?:"
    r"(?:ref|source_ref|refs)\s*[:=]"
    r"|[A-Za-z0-9_.-]+/[A-Za-z0-9_./-]+(?:#L\d+(?:-L?\d+)?|:\d+(?:-\d+)?)?"
    r"|\b[A-Za-z0-9_.-]+\.(?:py|md|json|toml|ts|js)(?:#L\d+|:\d+)?"
    r")"
)
_DELTA_HEADING_RE = re.compile(r"(?im)^(?:#+\s*|\"?)(?:delta|changes|diff|updated)(?:\"?\s*:|\b)")
_CONTEXT_HEADING_RE = re.compile(r"(?im)^(?:#+\s*|\"?)(?:background|context|history|notes)(?:\"?\s*:|\b)")


def get_profile(intent: str) -> OutputProfile:
    if intent not in PROFILES:
        raise ValueError(f"unknown output profile intent: {intent!r}")
    return PROFILES[intent]


def _to_text(value: dict[str, Any] | str) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return json.dumps(value, indent=2, ensure_ascii=False)
    raise TypeError("source and compacted must be str or dict")


def extract_ids_and_shas(text: str) -> set[str]:
    tokens: set[str] = set()
    tokens.update(_SHA256_RE.findall(text))
    tokens.update(_GIT_SHA_RE.findall(text))
    tokens.update(_STRUCTURED_ID_RE.findall(text))
    return tokens


def has_reversible_reference(compacted: dict[str, Any] | str) -> bool:
    if isinstance(compacted, dict):
        refs = compacted.get("refs") or compacted.get("source_refs") or compacted.get("reversible_refs")
        if isinstance(refs, list) and any(isinstance(r, str) and r.strip() for r in refs):
            return True
        if isinstance(compacted.get("source_ref"), str) and compacted["source_ref"].strip():
            return True
    text = _to_text(compacted)
    return bool(_REVERSIBLE_REF_RE.search(text))


def verify_compaction(
    source: dict[str, Any] | str,
    compacted: dict[str, Any] | str,
    intent: str,
) -> dict[str, Any]:
    """Verify compacted output against profile bounds, exact ID/SHA retention,
    zero silent truncation, reversible references, and delta-first ordering.
    """
    profile = get_profile(intent)
    source_text = _to_text(source)
    compacted_text = _to_text(compacted)
    errors: list[str] = []

    byte_count = len(compacted_text.encode("utf-8"))
    line_count = len(compacted_text.splitlines()) if compacted_text else 0

    if byte_count > profile.max_bytes:
        errors.append(f"BYTE_BUDGET_EXCEEDED: {byte_count} > {profile.max_bytes}")
    if line_count > profile.max_lines:
        errors.append(f"LINE_BUDGET_EXCEEDED: {line_count} > {profile.max_lines}")

    # Exact ID / SHA retention
    missing_tokens: list[str] = []
    if profile.require_exact_ids_shas:
        expected_tokens = sorted(extract_ids_and_shas(source_text))
        for tok in expected_tokens:
            if tok not in compacted_text:
                missing_tokens.append(tok)
        if missing_tokens:
            errors.append(f"MISSING_EXACT_IDS_OR_SHAS: {', '.join(missing_tokens)}")

    # Reversible references
    has_refs = has_reversible_reference(compacted)
    if profile.require_reversible_refs and source_text.strip() and not has_refs:
        errors.append("MISSING_REVERSIBLE_REFERENCE")

    # Zero silent truncation
    if profile.forbid_silent_truncation:
        for line_no, line in enumerate(compacted_text.splitlines(), 1):
            if _TRUNCATION_RE.search(line) and not _REVERSIBLE_REF_RE.search(line):
                errors.append(f"SILENT_TRUNCATION_DETECTED: line {line_no}")
                break

    # Delta-first ordering
    if profile.require_delta_first:
        if isinstance(compacted, dict):
            keys = list(compacted.keys())
            delta_idx = next((i for i, k in enumerate(keys) if k in ("delta", "changes", "diff")), None)
            ctx_idx = next((i for i, k in enumerate(keys) if k in ("background", "context", "history")), None)
            if delta_idx is not None and ctx_idx is not None and ctx_idx < delta_idx:
                errors.append("DELTA_FIRST_ORDER_VIOLATED")
        else:
            d_match = _DELTA_HEADING_RE.search(compacted_text)
            c_match = _CONTEXT_HEADING_RE.search(compacted_text)
            if d_match and c_match and c_match.start() < d_match.start():
                errors.append("DELTA_FIRST_ORDER_VIOLATED")

    return {
        "ok": len(errors) == 0,
        "intent": intent,
        "profile": asdict(profile),
        "byte_count": byte_count,
        "line_count": line_count,
        "missing_tokens": missing_tokens,
        "has_reversible_refs": has_refs,
        "errors": errors,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify compacted output against an intent token profile.")
    parser.add_argument("--intent", choices=sorted(PROFILES), required=True)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--compacted", type=Path, required=True)
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args(argv)

    src_text = args.source.read_text(encoding="utf-8")
    cmp_text = args.compacted.read_text(encoding="utf-8")
    res = verify_compaction(src_text, cmp_text, args.intent)
    if args.as_json:
        print(json.dumps(res, indent=2))
    else:
        if res["ok"]:
            print(f"OK: {args.intent} ({res['byte_count']}B, {res['line_count']}L)")
        else:
            print(f"FAIL ({args.intent}): {'; '.join(res['errors'])}", file=sys.stderr)
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
