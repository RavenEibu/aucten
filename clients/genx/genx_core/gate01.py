"""Fail-closed GATE-01 violation receipt.

A host hook that sees a GATE-01 failure (model text released without a verified checkpoint, a
malformed/missing receipt, or any error while checking) calls `record_violation`. That writes a
`GATE01_VIOLATION` receipt into the state directory. While the receipt exists -- or exists but cannot
be parsed -- `block_decision` makes every `UserPromptSubmit` return a `block` decision. Only an
explicit `clear(receipt_id)` by the operator removes it. Stdlib only; never prints.
"""
from __future__ import annotations

import hashlib
import json
import os
import time
from pathlib import Path

RECEIPT_NAME = "GATE01_VIOLATION.json"
CODE = "GATE01_VIOLATION"
OK_STATUSES = {"TASK_CHECKPOINT_PERSISTED", "TASK_CONTINUITY_UNCHANGED"}


class Gate01Error(RuntimeError):
    """Stable code only."""


def receipt_path(directory) -> Path:
    return Path(directory) / RECEIPT_NAME


def detect(receipt) -> str | None:
    """Reason code if a Stop receipt shows a gate failure, else None. Anything unparseable is a failure."""
    if not isinstance(receipt, dict):
        return "RECEIPT_MALFORMED"
    cp = receipt.get("checkpoint")
    if not isinstance(cp, dict) or "status" not in cp:
        return "CHECKPOINT_MISSING"
    released = receipt.get("text_released")
    if not isinstance(released, bool):
        return "RELEASE_FLAG_MISSING"
    if released and cp["status"] not in OK_STATUSES:
        return "TEXT_RELEASED_WITHOUT_VERIFIED_CHECKPOINT"
    return None


def _write_atomic(path: Path, doc: dict) -> None:
    tmp = path.with_name(f"{path.name}.tmp.{os.getpid()}")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(json.dumps(doc, sort_keys=True, indent=1))
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def pending(directory) -> dict | None:
    """The active receipt, or None. An unreadable/corrupt receipt file still counts as a violation."""
    path = receipt_path(directory)
    if not os.path.lexists(path):
        return None
    try:
        doc = json.loads(path.read_text())
        if isinstance(doc, dict) and doc.get("code") == CODE and isinstance(doc.get("receipt_id"), str):
            return doc
    except (OSError, ValueError):
        pass
    return {"code": CODE, "receipt_id": "CORRUPT", "reason": "RECEIPT_UNREADABLE", "source": "unknown", "count": 1}


def record_violation(directory, source: str, reason: str, detail: str = "") -> dict:
    """Write (or extend) the receipt. Idempotent: the first receipt_id is kept, `count` increments."""
    d = Path(directory)
    d.mkdir(parents=True, exist_ok=True)
    now = time.time()
    prior = pending(d)
    if prior is not None and prior["receipt_id"] != "CORRUPT":
        prior["count"] = int(prior.get("count", 1)) + 1
        prior["last_reason"] = reason
        prior["last_at"] = now
        _write_atomic(receipt_path(d), prior)
        return prior
    rid = hashlib.sha256(f"{source}|{reason}|{now}|{os.getpid()}".encode()).hexdigest()[:16]
    doc = {"code": CODE, "receipt_id": rid, "source": source, "reason": reason,
           "detail_sha256": hashlib.sha256(detail.encode()).hexdigest() if detail else "",
           "count": 1, "first_at": now, "last_at": now, "last_reason": reason}
    _write_atomic(receipt_path(d), doc)
    return doc


def block_decision(directory) -> dict | None:
    """Hook output for UserPromptSubmit: a block decision while a violation is pending, else None."""
    rec = pending(directory)
    if rec is None:
        return None
    return {"decision": "block",
            "reason": f"{CODE} {rec['receipt_id']} ({rec.get('reason', '')}): prompts are blocked until the operator "
                      f"clears it with `genx gate01 clear {rec['receipt_id']}`"}


def clear(directory, receipt_id: str) -> bool:
    """Remove the receipt iff `receipt_id` matches it. Returns False when nothing was pending."""
    rec = pending(directory)
    if rec is None:
        return False
    if receipt_id != rec["receipt_id"]:
        raise Gate01Error("RECEIPT_ID_MISMATCH")
    os.unlink(receipt_path(directory))
    return True
