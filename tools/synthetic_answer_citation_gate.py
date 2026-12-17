#!/usr/bin/env python3
"""E0.8 synthetic-only literal citation checker; never decides semantic truth.

Complements (does not replace) evidence_claim_gate.py. This prototype never
accepts model-provided access authority or evidence of runtime operations.
"""
from __future__ import annotations

import hashlib
import re
from pathlib import Path, PurePosixPath
from typing import Any

SCHEMA = "framework/synthetic-answer-citation/v1"
LAYERS = frozenset({"REQUIREMENT", "SOURCE", "DEPLOYMENT", "ACTIVE_RUNTIME", "RUNTIME_EFFECT"})
HEX = re.compile(r"[0-9a-f]{64}\Z")
IDENTITY = re.compile(r"(?:[0-9]{4,}|[a-fA-F0-9]{40})\Z")
MAX_BYTES = 2_000_000


def _base() -> dict[str, Any]:
    return {"schema": "framework/synthetic-citation-evaluation/v1", "source_ref_verified": False,
            "semantic_support": "NOT_EVALUATED", "runtime_effect": "NOT_VERIFIED",
            "model_token_count": None, "eligible_for_promotion": False}


def _block(reason: str) -> dict[str, Any]:
    return {**_base(), "status": "BLOCKED", "reason": reason}


def _valid_path(path: str) -> bool:
    if not isinstance(path, str) or "\\" in path or "\x00" in path:
        return False
    rel = PurePosixPath(path)
    return bool(rel.parts) and not rel.is_absolute() and ".." not in rel.parts and all(
        not component.startswith(".") for component in rel.parts)


def _exact(haystack: str, identifier: str) -> bool:
    return re.search(r"(?<![A-Za-z0-9_])" + re.escape(identifier) + r"(?![A-Za-z0-9_])",
                     haystack) is not None


def _read(root: Path, relative: str) -> tuple[bytes, list[str]]:
    target = root
    for part in PurePosixPath(relative).parts:
        target = target / part
        if target.is_symlink():
            raise ValueError("SYMLINK_SOURCE_DENIED")
    if not target.is_file() or not target.resolve().is_relative_to(root):
        raise ValueError("SOURCE_OUTSIDE_ROOT")
    before = target.stat()
    if before.st_size > MAX_BYTES:
        raise ValueError("SOURCE_TOO_LARGE")
    raw = target.read_bytes()
    after = target.stat()
    if len(raw) > MAX_BYTES or (before.st_ino, before.st_size, before.st_mtime_ns) != (
        after.st_ino, after.st_size, after.st_mtime_ns):
        raise ValueError("SOURCE_CHANGED_DURING_READ")
    return raw, raw.decode("utf-8").splitlines(keepends=True)


def check_packet(root: Path, packet: dict[str, Any], allowed_paths: set[str]) -> dict[str, Any]:
    """Check syntax, exact bytes, cited ID anchors and a trusted path allowlist only."""
    if not isinstance(root, Path) or not isinstance(packet, dict) or not isinstance(allowed_paths, set):
        return _block("INVALID_INPUT_TYPES")
    if (packet.get("schema") != SCHEMA or packet.get("data_class") != "FULLY_SYNTHETIC"
            or not allowed_paths or len(allowed_paths) > 50
            or any(not _valid_path(path) for path in allowed_paths)):
        return _block("NOT_AN_APPROVED_SYNTHETIC_SCOPE")
    claims = packet.get("claims")
    if not isinstance(claims, list) or not 1 <= len(claims) <= 12:
        return _block("INVALID_CLAIM_COUNT")
    try:
        base = root.resolve(strict=True)
        if not base.is_dir():
            return _block("INVALID_SOURCE_ROOT")
    except (OSError, ValueError):
        return _block("INVALID_SOURCE_ROOT")
    ids = set()
    dispositions: list[dict[str, Any]] = []
    polarity_by_identifier: dict[str, set[str]] = {}
    for claim in claims:
        if not isinstance(claim, dict):
            return _block("INVALID_CLAIM_SHAPE")
        cid, text, layer, status = (claim.get("claim_id"), claim.get("text"),
                                    claim.get("layer"), claim.get("status"))
        tags, cite, polarity = claim.get("identifiers"), claim.get("citation"), claim.get("polarity")
        if (not isinstance(cid, str) or not re.fullmatch(r"C[0-9]{2,3}", cid) or cid in ids
                or not isinstance(text, str) or not 1 <= len(text) <= 1000
                or not isinstance(layer, str) or layer not in LAYERS
                or status != "UNKNOWN" or polarity not in ("SUPPORT", "REFUTE", "UNKNOWN")
                or not isinstance(tags, list) or not tags or len(tags) > 10
                or any(not isinstance(x, str) or not IDENTITY.fullmatch(x) for x in tags)
                or len(tags) != len(set(tags)) or not isinstance(cite, dict)):
            return _block("INVALID_CLAIM_SHAPE")
        ids.add(cid)
        if layer in ("DEPLOYMENT", "ACTIVE_RUNTIME", "RUNTIME_EFFECT"):
            return _block("HIGHER_LAYER_REQUIRES_EXTERNAL_EVIDENCE_GATE")
        path, sha, start, end, quote = (cite.get("path"), cite.get("file_sha256"),
                                         cite.get("line_start"), cite.get("line_end"), cite.get("verbatim_quote"))
        if (not _valid_path(path) or path not in allowed_paths
                or cite.get("visibility") != "ACTIVE"
                or not isinstance(sha, str) or not HEX.fullmatch(sha)
                or type(start) is not int or type(end) is not int or not 1 <= start <= end
                or not isinstance(quote, str) or not 1 <= len(quote) <= 400):
            return _block("INVALID_OR_UNAUTHORIZED_CITATION")
        try:
            raw, lines = _read(base, path)
            if hashlib.sha256(raw).hexdigest() != sha:
                return _block("STALE_SOURCE_SHA256")
            if end > len(lines):
                return _block("CITATION_LINE_RANGE_OUTSIDE_SOURCE")
            excerpt = "".join(lines[start - 1:end])
            if quote not in excerpt:
                return _block("VERBATIM_QUOTE_NOT_IN_RANGE")
            if any(not _exact(quote, tag) or not _exact(text, tag) for tag in tags):
                return _block("EXACT_IDENTIFIER_ANCHOR_MISSING")
        except (OSError, ValueError, TypeError, UnicodeDecodeError) as exc:
            return _block(str(exc) if str(exc) in {
                "SYMLINK_SOURCE_DENIED", "SOURCE_OUTSIDE_ROOT", "SOURCE_TOO_LARGE",
                "SOURCE_CHANGED_DURING_READ"} else "UNREADABLE_SOURCE")
        for tag in tags:
            polarity_by_identifier.setdefault(tag, set()).add(polarity)
        dispositions.append({"claim_id": cid, "status": "REVIEW_REQUIRED_LITERAL_ONLY",
                             "path": path, "line_start": start, "line_end": end,
                             "literal_quote_present": True, "semantic_support": "NOT_EVALUATED"})
    if any({"SUPPORT", "REFUTE"} <= values for values in polarity_by_identifier.values()):
        return _block("CONFLICTING_SYNTHETIC_POLARITY_ANNOTATIONS")
    return {**_base(), "status": "REVIEW_REQUIRED", "claims": dispositions,
            "literal_check_only": True, "source_authority": "UNVERIFIED"}


def check_phase_bound_packet(root: Path, packet: dict[str, Any],
                             phase_result: dict[str, Any]) -> dict[str, Any]:
    """E0.9: test-only fail-closed binding of a citation to selected line spans.

    The phase plan must come from a trusted controller; this check validates
    its *shape* and exact file/line correspondence, not its authenticity,
    semantic support, runtime identity, or safety of skipping other evidence.
    """
    if (not isinstance(phase_result, dict)
            or phase_result.get("schema") != "framework/experimental-e0.6-phase-pointers/v1"
            or phase_result.get("data_class") != "FULLY_SYNTHETIC"
            or phase_result.get("status") != "PLAN_REQUIRES_REVIEW"
            or phase_result.get("eligible_for_promotion") is not False
            or phase_result.get("source_ref_verified") is not False
            or phase_result.get("text_materialized_for_model") is not False):
        return _block("UNTRUSTED_OR_INCOMPLETE_PHASE_PLAN")
    selected = phase_result.get("selected")
    if not isinstance(selected, list) or not 1 <= len(selected) <= 48:
        return _block("INVALID_SELECTED_SECTION_LIST")
    ranges = {}
    for section in selected:
        if not isinstance(section, dict):
            return _block("INVALID_SELECTED_SECTION")
        path = section.get("path")
        start, end = section.get("line_start"), section.get("line_end")
        sha, chunk = section.get("file_sha256"), section.get("section_sha256")
        if (not _valid_path(path) or type(start) is not int or type(end) is not int
                or start < 1 or end < start or not isinstance(sha, str)
                or HEX.fullmatch(sha) is None or not isinstance(chunk, str)
                or HEX.fullmatch(chunk) is None or type(section.get("required")) is not bool):
            return _block("INVALID_SELECTED_SECTION")
        if type(section.get("section_utf8_bytes")) is not int or section["section_utf8_bytes"] < 0:
            return _block("INVALID_SELECTED_SECTION")
        if not isinstance(root, Path):
            return _block("INVALID_SOURCE_ROOT")
        try:
            source_root = root.resolve(strict=True)
            raw, _ = _read(source_root, path)
        except (OSError, ValueError, TypeError, UnicodeDecodeError):
            return _block("PHASE_SOURCE_UNREADABLE")
        if hashlib.sha256(raw).hexdigest() != sha:
            return _block("PHASE_SOURCE_HASH_MISMATCH")
        lines = raw.splitlines(keepends=True)
        if end > len(lines):
            return _block("PHASE_SECTION_RANGE_INVALID")
        span_bytes = b"".join(lines[start - 1:end])
        if (hashlib.sha256(span_bytes).hexdigest() != chunk
                or len(span_bytes) != section["section_utf8_bytes"]):
            return _block("PHASE_SELECTED_SECTION_HASH_MISMATCH")
        ranges.setdefault(path, []).append((start, end, sha))
    if not isinstance(packet, dict) or not isinstance(packet.get("claims"), list):
        return _block("INVALID_CLAIM_COUNT")
    if not 1 <= len(packet["claims"]) <= 12:
        return _block("INVALID_CLAIM_COUNT")
    for claim in packet["claims"]:
        if not isinstance(claim, dict) or not isinstance(claim.get("citation"), dict):
            return _block("INVALID_CLAIM_SHAPE")
        cite = claim["citation"]
        path, start, end, sha = (cite.get("path"), cite.get("line_start"),
                                 cite.get("line_end"), cite.get("file_sha256"))
        if (not isinstance(path, str) or type(start) is not int or type(end) is not int
                or not isinstance(sha, str) or not any(
                    low <= start <= end <= high and sha == selected_sha
                    for low, high, selected_sha in ranges.get(path, []))):
            return _block("CITATION_OUTSIDE_SELECTED_SECTION")
    result = check_packet(root, packet, set(ranges))
    if result.get("status") == "REVIEW_REQUIRED":
        return {**result, "phase_bound_literal_only": True}
    return result


def check_router_bound_packet(root: Path, packet: dict[str, Any],
                              phase_result: dict[str, Any],
                              mandatory_routes: set[str]) -> dict[str, Any]:
    """E0.10 synthetic fail-closed binding to a caller-trusted router load set.

    The caller must obtain mandatory_routes from the authoritative router and
    must independently verify that authority. Neither a pointer hash nor a
    caller-supplied route list can independently prove the router's identity.
    This is a test-stage mechanical guard, not runtime authorization.
    """
    if (type(mandatory_routes) is not set or not 1 <= len(mandatory_routes) <= 50
            or any(not _valid_path(p) for p in mandatory_routes)):
        return _block("INVALID_TRUSTED_MANDATORY_ROUTE_SET")
    if (not isinstance(phase_result, dict)
            or phase_result.get("schema") != "framework/experimental-e0.6-phase-pointers/v1"
            or phase_result.get("data_class") != "FULLY_SYNTHETIC"
            or phase_result.get("status") != "PLAN_REQUIRES_REVIEW"):
        return _block("UNTRUSTED_OR_INCOMPLETE_PHASE_PLAN")
    selected = phase_result.get("selected")
    if not isinstance(selected, list) or not 1 <= len(selected) <= 48:
        return _block("INVALID_SELECTED_SECTION_LIST")
    required_selected = set()
    for item in selected:
        if not isinstance(item, dict) or type(item.get("required")) is not bool:
            return _block("INVALID_SELECTED_SECTION")
        if item["required"]:
            if not _valid_path(item.get("path")):
                return _block("INVALID_SELECTED_SECTION")
            required_selected.add(item["path"])
    if mandatory_routes - required_selected:
        return _block("MANDATORY_ROUTE_NOT_SELECTED")
    result = check_phase_bound_packet(root, packet, phase_result)
    if result.get("status") == "REVIEW_REQUIRED":
        return {**result, "router_mandatory_set_checked": True,
                "router_identity": "CALLER_SUPPLIED_NOT_AUTHENTICATED"}
    return result
