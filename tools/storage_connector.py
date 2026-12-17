"""Stdlib validator for Wayslate BYO-Storage connector manifests (wayslate-storage-connector/v1)."""
from __future__ import annotations

import json
import os
import re
import sys
from functools import cache
from pathlib import Path
from typing import Any

FORBIDDEN_SECRET_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"ya29\.[A-Za-z0-9._-]{10,}"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"(?i)\b(?:https?|mysql|postgres(?:ql)?|oracle|webdavs?)://[^\s/:@]+:[^\s/@]+@"),
)


def _schema_path() -> Path:
    env_kit = os.environ.get("WAYSLATE_KIT")
    candidates = []
    if env_kit:
        candidates.append(Path(env_kit).expanduser().resolve())
    here = Path(__file__).resolve()
    candidates.extend([
        here.parents[1],
        Path(sys.prefix) / "share" / "wayslate",
    ])
    for root in candidates:
        candidate = root / "contracts" / "storage-connector.schema.json"
        if candidate.is_file():
            return candidate
    return here.parents[1] / "contracts" / "storage-connector.schema.json"


@cache
def load_schema() -> dict[str, Any]:
    return json.loads(_schema_path().read_text(encoding="utf-8"))


def detect_inline_secrets(manifest: Any) -> list[str]:
    """Return pattern descriptions for any inline secret found in a serialized manifest."""
    serialized = json.dumps(manifest, ensure_ascii=False)
    hits: list[str] = []
    for pat in FORBIDDEN_SECRET_PATTERNS:
        if pat.search(serialized):
            hits.append(f"inline secret detected matching {pat.pattern}")
    return hits


def validate_schema(manifest: Any, schema: dict[str, Any] | None = None) -> list[str]:
    """Validate a storage connector manifest against storage-connector.schema.json."""
    if schema is None:
        schema = load_schema()
    if not isinstance(manifest, dict):
        return ["manifest root must be a JSON object"]

    errors: list[str] = []
    for key in schema["required"]:
        if key not in manifest:
            errors.append(f"missing required key: {key}")

    allowed = set(schema["properties"].keys())
    extra = set(manifest.keys()) - allowed
    if extra:
        errors.append(f"unexpected keys: {sorted(extra)}")

    if manifest.get("schema_version") != schema["properties"]["schema_version"]["const"]:
        errors.append("invalid schema_version")

    cid = manifest.get("connector_id", "")
    if not isinstance(cid, str) or not re.match(schema["properties"]["connector_id"]["pattern"], cid):
        errors.append(f"invalid connector_id: {cid!r}")

    if "root_locator" in manifest and (
        not isinstance(manifest["root_locator"], str) or not manifest["root_locator"]
    ):
        errors.append("root_locator must be a non-empty string")

    for str_key in ("display_name", "domain", "local_cache_dir", "connector_driver"):
        if str_key in manifest and not isinstance(manifest[str_key], str):
            errors.append(f"{str_key} must be a string")
    if "display_name" in manifest and isinstance(manifest["display_name"], str):
        if not (1 <= len(manifest["display_name"]) <= 120):
            errors.append("display_name length must be between 1 and 120")

    if "provider_bindings" in manifest:
        bindings = manifest["provider_bindings"]
        if not isinstance(bindings, dict) or any(
            not isinstance(k, str) or not isinstance(v, str) for k, v in bindings.items()
        ):
            errors.append("provider_bindings must be an object mapping strings to strings")

    for enum_key in ("backend_type", "approval_mode", "write_policy", "freshness_token_kind"):
        if enum_key in manifest:
            valid = schema["properties"][enum_key]["enum"]
            if manifest[enum_key] not in valid:
                errors.append(f"invalid {enum_key}: {manifest[enum_key]!r}")

    caps_schema = schema["properties"]["capabilities"]
    caps = manifest.get("capabilities")
    if isinstance(caps, dict):
        allowed_caps = set(caps_schema["properties"].keys())
        extra_caps = set(caps.keys()) - allowed_caps
        if extra_caps:
            errors.append(f"unexpected capability keys: {sorted(extra_caps)}")
        for req_cap in caps_schema["required"]:
            if req_cap not in caps or not isinstance(caps[req_cap], bool):
                errors.append(f"missing or non-bool capability: {req_cap}")
        if "change_feed" in caps and not isinstance(caps["change_feed"], bool):
            errors.append("capabilities.change_feed must be a boolean")
    else:
        errors.append("capabilities must be an object")

    auth_schema = schema["properties"]["auth"]
    auth = manifest.get("auth")
    if isinstance(auth, dict):
        allowed_auth = set(auth_schema["properties"].keys())
        extra_auth = set(auth.keys()) - allowed_auth
        if extra_auth:
            errors.append(f"unexpected auth keys: {sorted(extra_auth)}")
        valid_modes = auth_schema["properties"]["mode"]["enum"]
        if auth.get("mode") not in valid_modes:
            errors.append(f"invalid auth.mode: {auth.get('mode')!r}")
        if "credential_ref" in auth:
            ref_pat = auth_schema["properties"]["credential_ref"]["pattern"]
            if not isinstance(auth["credential_ref"], str) or not re.match(ref_pat, auth["credential_ref"]):
                errors.append(f"invalid auth.credential_ref format: {auth['credential_ref']!r}")
    else:
        errors.append("auth must be an object")

    if "mounts" in manifest:
        mount_item = schema["properties"]["mounts"]["items"]
        valid_surfaces = mount_item["properties"]["surface"]["enum"]
        allowed_mount_keys = set(mount_item["properties"].keys())
        if not isinstance(manifest["mounts"], list):
            errors.append("mounts must be a list")
        else:
            for idx, m in enumerate(manifest["mounts"]):
                if not isinstance(m, dict):
                    errors.append(f"mounts[{idx}] must be an object")
                    continue
                extra_m = set(m.keys()) - allowed_mount_keys
                if extra_m:
                    errors.append(f"mounts[{idx}] unexpected keys: {sorted(extra_m)}")
                for rk in mount_item["required"]:
                    if rk not in m:
                        errors.append(f"mounts[{idx}] missing required key: {rk}")
                if "surface" in m and m["surface"] not in valid_surfaces:
                    errors.append(f"mounts[{idx}] invalid surface: {m['surface']!r}")
                if "path" in m and (not isinstance(m["path"], str) or not m["path"]):
                    errors.append(f"mounts[{idx}] path must be non-empty string")
                if "read_only" in m and not isinstance(m["read_only"], bool):
                    errors.append(f"mounts[{idx}] read_only must be boolean")

    return errors


def validate_connector_manifest(manifest: Any, schema: dict[str, Any] | None = None) -> list[str]:
    """Validate schema rules and secret hygiene for a storage connector manifest."""
    return validate_schema(manifest, schema) + detect_inline_secrets(manifest)
