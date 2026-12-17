#!/usr/bin/env python3
"""Pure, read-only classification of caller-supplied peer Git drift evidence.

This tool NEVER fetches, verifies a remote ref, reads a checkout or grants an
integration decision. The deployment adapter owns exact source observation and
the non-mutating Git merge simulation.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import PurePosixPath
from typing import Any

SCHEMA = "wayslate/peer-drift-evidence/v1"
SHA = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})\Z")
LABELS = {
    "CONFIRMED_MERGE_CONFLICT",
    "SHARED_CONTRACT_DRIFT",
    "SHARED_FILE_DRIFT",
    "SAME_TASK_DRIFT",
    "MERGE_UNVERIFIED",
    "NO_MATERIAL_OVERLAP",
    "NO_INDEPENDENT_DRIFT",
}


class DriftError(ValueError):
    pass


def _path(value: Any) -> str:
    if not isinstance(value, str) or not value or "\\" in value or "\x00" in value:
        raise DriftError("INVALID_RELATIVE_PATH")
    parts = PurePosixPath(value).parts
    if (
        value in (".", "..")
        or value.endswith("/")
        or "/./" in value
        or value.startswith("/")
        or ".." in parts
        or value.startswith("./")
        or "//" in value
    ):
        raise DriftError("INVALID_RELATIVE_PATH")
    if str(PurePosixPath(value)) != value:
        raise DriftError("NON_CANONICAL_PATH")
    return value


def _set(items: Any, validator, name: str) -> set:
    if not isinstance(items, list) or len(items) > 4096:
        raise DriftError("INVALID_" + name)
    result = [validator(x) for x in items]
    if len(result) != len(set(result)):
        raise DriftError("DUPLICATE_" + name)
    return set(result)


def _text(value: Any) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > 128:
        raise DriftError("INVALID_STRING")
    return value


def _side(value: Any, name: str) -> dict:
    if not isinstance(value, dict) or set(value) != {
        "ref",
        "sha",
        "exclusive_commits",
        "changed_paths",
        "task_ids",
    }:
        raise DriftError("INVALID_" + name + "_SHAPE")
    ref = _text(value["ref"])
    sha = value["sha"]
    if not isinstance(sha, str) or not SHA.fullmatch(sha):
        raise DriftError("INVALID_" + name + "_SHA")
    count = value["exclusive_commits"]
    if type(count) is not int or count < 0:
        raise DriftError("INVALID_EXCLUSIVE_COUNT")
    return {
        "ref": ref,
        "sha": sha,
        "exclusive_commits": count,
        "changed_paths": _set(value["changed_paths"], _path, "PATHS"),
        "task_ids": _set(value["task_ids"], _text, "TASKS"),
    }


def classify(record: dict) -> dict:
    if (
        not isinstance(record, dict)
        or set(record) != {"schema", "left", "right", "common_ancestor", "merge_probe", "authoritative_paths"}
        or record.get("schema") != SCHEMA
    ):
        raise DriftError("INVALID_EVIDENCE_CONTRACT")

    left, right = _side(record["left"], "LEFT"), _side(record["right"], "RIGHT")
    if left["ref"] == right["ref"] or (
        left["sha"] == right["sha"] and (left["exclusive_commits"] or right["exclusive_commits"])
    ):
        raise DriftError("INCONSISTENT_BRANCH_IDENTITY")

    base = record["common_ancestor"]
    if base is not None and (not isinstance(base, str) or not SHA.fullmatch(base)):
        raise DriftError("INVALID_COMMON_ANCESTOR")
    authoritative = _set(record["authoritative_paths"], _path, "AUTHORITY_PATHS")
    probe = record["merge_probe"]
    if not isinstance(probe, dict) or set(probe) != {"method", "result", "left_sha", "right_sha"}:
        raise DriftError("INVALID_MERGE_PROBE")
    if probe["result"] not in ("CLEAN", "CONFLICT", "UNVERIFIED"):
        raise DriftError("INVALID_MERGE_RESULT")
    if probe["left_sha"] != left["sha"] or probe["right_sha"] != right["sha"]:
        raise DriftError("UNBOUND_MERGE_PROBE")
    if probe["result"] in ("CLEAN", "CONFLICT"):
        if probe["method"] != "git-merge-tree":
            raise DriftError("UNSUPPORTED_MERGE_PROBE")
    elif probe["method"] not in ("git-merge-tree", "NOT_RUN"):
        raise DriftError("UNSUPPORTED_MERGE_PROBE")

    common_files = left["changed_paths"] & right["changed_paths"]
    shared_tasks = left["task_ids"] & right["task_ids"]
    common_contracts = common_files & authoritative
    # Missing or conflicting probe evidence must not be suppressed by a
    # caller-supplied zero exclusive-commit counter. Fail closed on review.
    if base is None or probe["result"] == "UNVERIFIED":
        severity = "MERGE_UNVERIFIED"
    elif probe["result"] == "CONFLICT":
        severity = "CONFIRMED_MERGE_CONFLICT"
    elif left["exclusive_commits"] == 0 or right["exclusive_commits"] == 0:
        severity = "NO_INDEPENDENT_DRIFT"
    elif common_contracts:
        severity = "SHARED_CONTRACT_DRIFT"
    elif common_files:
        severity = "SHARED_FILE_DRIFT"
    elif shared_tasks:
        severity = "SAME_TASK_DRIFT"
    else:
        severity = "NO_MATERIAL_OVERLAP"
    return {
        "classification": severity,
        "caller_supplied_merge_proof": probe["result"],
        "evidence_validation": "CALLER_SUPPLIED_NOT_INDEPENDENTLY_VERIFIED",
        "left_ref": left["ref"],
        "left_sha": left["sha"],
        "right_ref": right["ref"],
        "right_sha": right["sha"],
        "common_paths": sorted(common_files)[:24],
        "common_contract_paths": sorted(common_contracts)[:24],
        "shared_tasks": sorted(shared_tasks)[:24],
        "truncated": (len(common_files) > 24 or len(common_contracts) > 24 or len(shared_tasks) > 24),
        "review_required": severity
        in {
            "CONFIRMED_MERGE_CONFLICT",
            "SHARED_CONTRACT_DRIFT",
            "SHARED_FILE_DRIFT",
            "MERGE_UNVERIFIED",
        },
        "note": "No branch ranking, current-task proof, automatic merge, or authorization.",
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", default="-", help="JSON evidence path or - for stdin")
    args = ap.parse_args(argv)
    try:
        if args.input == "-":
            payload = sys.stdin.read(1048577)
        else:
            with open(args.input, "r", encoding="utf-8") as stream:
                payload = stream.read(1048577)
        if len(payload) > 1048576:
            raise DriftError("INPUT_TOO_LARGE")
        result = classify(json.loads(payload))
        print(json.dumps(result, indent=2))
        return 0
    except (DriftError, ValueError, OSError, TypeError) as exc:
        print(json.dumps({"status": "FAIL", "reason": str(exc)}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
