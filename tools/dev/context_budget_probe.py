#!/usr/bin/env python3
"""Experimental, read-only E0 context-load probe; NOT a runtime policy or token cap.

Measures the exact ordered files named by an intent's CONTEXT.toml load list.
It does NOT prove that a consumer actually loaded them, used a prompt template,
performed retrieval, or satisfied material facts and evidence gates.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import tomllib
from pathlib import Path, PurePosixPath
from typing import Any

MAX_FILE_BYTES = 4_000_000
SAFE_TASK = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}\Z")


class ProbeError(ValueError):
    """Input or source contract cannot be safely interpreted."""


def _path(root: Path, value: str, task: str | None) -> tuple[str, Path]:
    if not isinstance(value, str) or not value or "\x00" in value:
        raise ProbeError("invalid empty/nontext load path")
    if "{task}" in value:
        if not task or not SAFE_TASK.fullmatch(task) or task in {".", ".."}:
            raise ProbeError("load path requires a safe --task identifier")
        value = value.replace("{task}", task)
    if "{" in value or "}" in value:
        raise ProbeError("unsupported load placeholder: " + value)
    p = PurePosixPath(value)
    if p.is_absolute() or ".." in p.parts or any(ch in value for ch in "*?[]"):
        raise ProbeError("load path outside explicit file contract: " + value)
    actual = (root / value).resolve()
    if not actual.is_relative_to(root):
        raise ProbeError("load path resolves outside registry root: " + value)
    return value, actual


def measure(registry: Path, intent: str, task: str | None = None,
            tokenizer_json: Path | None = None, max_file_bytes: int = MAX_FILE_BYTES) -> dict[str, Any]:
    registry = registry.resolve(strict=True)
    root = registry.parent
    if max_file_bytes < 1:
        raise ProbeError("max-file-bytes must be positive")
    parsed = tomllib.loads(registry.read_text(encoding="utf-8"))
    intents = parsed.get("intents")
    if not isinstance(intents, dict) or intent not in intents:
        raise ProbeError("unknown intent: " + intent)
    settings = intents[intent]
    if not isinstance(settings, dict) or not isinstance(settings.get("load"), list):
        raise ProbeError("intent.load must be an ordered list")
    if not all(isinstance(path, str) for path in settings["load"]):
        raise ProbeError("intent.load must contain paths only")
    bootstrap = parsed.get("bootstrap")
    if not isinstance(bootstrap, str) or not bootstrap:
        raise ProbeError("registry must explicitly declare bootstrap")
    ordered = [bootstrap, *settings["load"]]
    if bootstrap in settings["load"]:
        ordered = list(settings["load"])  # do not double count explicit bootstrap

    tokenizer = None
    if tokenizer_json is not None:
        try:
            from tokenizers import Tokenizer  # type: ignore[import-not-found]
        except ImportError as exc:
            raise ProbeError("DEPENDENCY_MISSING: local 'tokenizers' package required") from exc
        tokenizer_json = tokenizer_json.resolve(strict=True)
        tokenizer = Tokenizer.from_file(str(tokenizer_json))  # no network / model download

    measured: list[dict[str, Any]] = []
    chunks: list[str] = []
    issues: list[dict[str, str]] = []
    seen: set[str] = set()
    duplicates: list[str] = []
    total = 0
    for index, name in enumerate(ordered):
        rel, file = _path(root, name, task)
        if rel in seen:
            duplicates.append(rel)
        seen.add(rel)
        if not file.is_file():
            issues.append({"path": rel, "reason": "FILE_MISSING_OR_NOT_REGULAR"})
            continue
        size = file.stat().st_size
        if size > max_file_bytes:
            issues.append({"path": rel, "reason": "FILE_EXCEEDS_MAX_BYTES"})
            continue
        item: dict[str, Any] = {"position": index, "path": rel, "bytes": size}
        if tokenizer is not None:
            try:
                content = file.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                issues.append({"path": rel, "reason": "NOT_UTF8"})
                continue
            item["isolated_tokens"] = len(tokenizer.encode(content).ids)
            chunks.append(content)
        measured.append(item)
        total += size
    status = "COMPLETE" if not issues else "PARTIAL"
    out: dict[str, Any] = {
        "kind": "EXPERIMENTAL_E0_DECLARED_LOAD_MEASUREMENT",
        "status": status,
        "registry": str(registry),
        "intent": intent,
        "task": task,
        "source_head_verified": False,
        "runtime_load_verified": False,
        "prompt_and_tool_tokens_included": False,
        "declared_file_count": len(ordered),
        "measured_file_count": len(measured),
        "measured_bytes": total,
        "duplicate_paths": duplicates,
        "files": measured,
        "issues": issues,
        "tokenizer": str(tokenizer_json) if tokenizer_json else None,
        "loaded_text_tokens": None,
    }
    if tokenizer is not None and status == "COMPLETE":
        out["loaded_text_tokens"] = len(tokenizer.encode("\n\n".join(chunks)).ids)
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", required=True, type=Path)
    parser.add_argument("--intent", required=True)
    parser.add_argument("--task")
    parser.add_argument("--tokenizer-json", type=Path,
                        help="local HuggingFace tokenizers JSON; never downloaded")
    parser.add_argument("--max-file-bytes", type=int, default=MAX_FILE_BYTES)
    args = parser.parse_args(argv)
    try:
        result = measure(args.registry, args.intent, args.task,
                         args.tokenizer_json, args.max_file_bytes)
    except (OSError, tomllib.TOMLDecodeError, ProbeError, ValueError) as exc:
        print(json.dumps({"kind": "EXPERIMENTAL_E0_DECLARED_LOAD_MEASUREMENT",
                          "status": "BLOCKED", "reason": str(exc)}, ensure_ascii=False))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "COMPLETE" else 2


if __name__ == "__main__":
    sys.exit(main())
