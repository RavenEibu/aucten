"""Stdlib validator for Wayslate BYO-Storage connector manifests (wayslate-storage-connector/v1)."""
from __future__ import annotations

import json
import os
import re
import sys
from functools import cache
from pathlib import Path
from typing import Any, Callable
from urllib.parse import unquote, urlsplit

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


def _local_backend(backend: Any) -> bool:
    return backend in ("git", "local_fs", "obsidian_vault", "custom_connector")


def _locator_path(locator: str) -> Path | None:
    if locator.startswith(("//", "\\\\")):
        return None
    if re.match(r"^[A-Za-z]:[\\/]", locator):
        return Path(locator).expanduser()
    if locator.lower().startswith("file:"):
        parsed = urlsplit(locator)
        if parsed.netloc and parsed.netloc.lower() != "localhost":
            return None
        filename = unquote(parsed.path)
        if os.name == "nt" and re.match(r"^/[A-Za-z]:", filename):
            filename = filename[1:]
        return Path(filename).expanduser() if filename else None
    if re.match(r"^[^/\\:]+:", locator):
        return None
    return Path(locator).expanduser()


def _linux_removable(device: Path, seen: set[Path]) -> bool:
    device = device.resolve()
    if device in seen:
        return False
    seen.add(device)
    flag = device / "removable"
    if flag.is_file() and flag.read_text(encoding="utf-8", errors="ignore").strip() == "1":
        return True
    if (device / "partition").is_file() and _linux_removable(device.parent, seen):
        return True
    return any(_linux_removable(child, seen) for child in (device / "slaves").glob("*"))


def is_removable_media(path: Path) -> bool:
    """Detect removable filesystem devices where the operating system exposes them."""
    candidate = path.resolve()
    if os.name == "nt":
        import ctypes

        return bool(candidate.anchor) and ctypes.windll.kernel32.GetDriveTypeW(candidate.anchor) == 2
    if sys.platform.startswith("linux"):
        for parent in (candidate, *candidate.parents):
            try:
                device = parent.stat().st_dev
            except (FileNotFoundError, NotADirectoryError):
                continue
            return _linux_removable(Path("/sys/dev/block") / f"{os.major(device)}:{os.minor(device)}", set())
    return False


def validate_storage_boundary(
    manifest: dict[str, Any], *, removable_detector: Callable[[Path], bool] = is_removable_media,
    push_target: str | None = None,
) -> list[str]:
    boundary = manifest.get("storage_boundary", "UNRESTRICTED")
    if boundary not in ("UNRESTRICTED", "CLOUD_ONLY", "LOCAL_ONLY", "NO_REMOVABLE_MEDIA"):
        return [f"invalid storage_boundary: {boundary!r}"]
    backend = manifest.get("backend_type")
    capabilities = manifest.get("capabilities")
    root = manifest.get("root_locator")
    mounted_locally = _local_backend(backend)
    if boundary == "CLOUD_ONLY":
        errors = []
        if backend in ("local_fs", "obsidian_vault"):
            errors.append("CLOUD_ONLY forbids local storage backends")
        elif mounted_locally and isinstance(root, str) and root and _locator_path(root) is not None:
            errors.append("CLOUD_ONLY forbids a local root_locator")
        if "local_cache_dir" in manifest:
            errors.append("CLOUD_ONLY forbids local_cache_dir")
        if isinstance(capabilities, dict) and capabilities.get("offline_cache") is True:
            errors.append("CLOUD_ONLY forbids capabilities.offline_cache")
        return errors
    if boundary == "LOCAL_ONLY":
        errors = []
        if not mounted_locally:
            errors.append("LOCAL_ONLY forbids hosted backends")
        if isinstance(root, str) and _locator_path(root) is None:
            errors.append("LOCAL_ONLY forbids a remote root_locator")
        if any((push_target, manifest.get("push_target"), manifest.get("push_targets"))):
            errors.append("LOCAL_ONLY forbids push targets")
        return errors
    if boundary == "NO_REMOVABLE_MEDIA":
        paths = []
        if mounted_locally and isinstance(root, str) and root:
            local_root = _locator_path(root)
            if local_root is not None:
                paths.append(("root_locator", local_root))
        cache_dir = manifest.get("local_cache_dir")
        if isinstance(cache_dir, str) and cache_dir:
            paths.append(("local_cache_dir", Path(cache_dir).expanduser()))
        errors = []
        for field, path in paths:
            try:
                if removable_detector(path):
                    errors.append(f"NO_REMOVABLE_MEDIA forbids {field} on removable media")
            except OSError as exc:
                errors.append(f"NO_REMOVABLE_MEDIA could not inspect {field}: {exc}")
        return errors
    return []


def validate_schema(
    manifest: Any, schema: dict[str, Any] | None = None, *,
    removable_detector: Callable[[Path], bool] = is_removable_media,
    push_target: str | None = None,
) -> list[str]:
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

    return errors + validate_storage_boundary(
        manifest, removable_detector=removable_detector, push_target=push_target,
    )


def validate_connector_manifest(
    manifest: Any, schema: dict[str, Any] | None = None, *,
    removable_detector: Callable[[Path], bool] = is_removable_media,
    push_target: str | None = None,
) -> list[str]:
    """Validate schema rules and secret hygiene for a storage connector manifest."""
    return validate_schema(manifest, schema, removable_detector=removable_detector,
                           push_target=push_target) + detect_inline_secrets(manifest)


# ---------------------------------------------------------------------------
# Executable BYO-Storage runtime drivers (6 deterministic primitives)
# ---------------------------------------------------------------------------

import base64
import hashlib
import shutil
import urllib.request
from typing import Protocol


class StorageConnectorError(RuntimeError):
    """Raised when a storage connector operation violates policy or fails."""


class StorageConnector(Protocol):
    """Runtime contract for the 6 Wayslate BYO-Storage primitives."""

    def list(self, prefix: str = "") -> list[dict[str, Any]]: ...
    def read(self, rel_path: str) -> tuple[bytes, str]: ...
    def stat_revision(self, rel_path: str) -> dict[str, Any]: ...
    def stage_proposal(self, name: str, content: bytes | str) -> dict[str, Any]: ...
    def commit_approved(
        self,
        proposal_name: str,
        target_rel_path: str,
        *,
        expected_revision: str | None = None,
    ) -> dict[str, Any]: ...
    def sync_cache(self, cache_dir: Path) -> dict[str, Any]: ...


def _safe_rel(root: Path, rel_path: str) -> Path:
    if not rel_path or rel_path.startswith(("/", "\\")):
        raise StorageConnectorError(f"path must be relative: {rel_path!r}")
    root_res = root.resolve()
    target = (root_res / rel_path).resolve()
    if not target.is_relative_to(root_res):
        raise StorageConnectorError(f"path escapes connector root: {rel_path!r}")
    return target


def _safe_proposal_name(name: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,120}", name):
        raise StorageConnectorError(f"invalid proposal name: {name!r}")
    return name


class LocalFsConnector:
    """Executable stdlib driver for local_fs, obsidian_vault, and local git checkouts."""

    def __init__(self, manifest: dict[str, Any]) -> None:
        self.manifest = manifest
        loc = _locator_path(str(manifest.get("root_locator", "")))
        if loc is None:
            raise StorageConnectorError("local connector requires a filesystem root_locator")
        self.root = loc.resolve()
        self.boundary = manifest.get("storage_boundary", "UNRESTRICTED")

    def list(self, prefix: str = "") -> list[dict[str, Any]]:
        base = _safe_rel(self.root, prefix) if prefix else self.root
        if not base.exists():
            return []
        entries: list[dict[str, Any]] = []
        for item in sorted(base.rglob("*")):
            if not item.is_file() or item.is_symlink():
                continue
            rel = item.relative_to(self.root).as_posix()
            if any(part.startswith(".") for part in Path(rel).parts):
                continue
            st = item.stat()
            entries.append({"path": rel, "size": st.st_size, "mtime_ns": st.st_mtime_ns})
        return entries

    def read(self, rel_path: str) -> tuple[bytes, str]:
        target = _safe_rel(self.root, rel_path)
        if not target.is_file() or target.is_symlink():
            raise StorageConnectorError(f"file not found: {rel_path}")
        raw = target.read_bytes()
        rev = "sha256:" + hashlib.sha256(raw).hexdigest()
        return raw, rev

    def stat_revision(self, rel_path: str) -> dict[str, Any]:
        target = _safe_rel(self.root, rel_path)
        if not target.is_file() or target.is_symlink():
            return {"path": rel_path, "exists": False, "revision": None, "size": 0}
        raw = target.read_bytes()
        st = target.stat()
        return {
            "path": rel_path,
            "exists": True,
            "revision": "sha256:" + hashlib.sha256(raw).hexdigest(),
            "size": st.st_size,
            "mtime_ns": st.st_mtime_ns,
        }

    def stage_proposal(self, name: str, content: bytes | str) -> dict[str, Any]:
        safe_name = _safe_proposal_name(name)
        data = content.encode("utf-8") if isinstance(content, str) else bytes(content)
        text = data.decode("utf-8", errors="replace")
        for pat in FORBIDDEN_SECRET_PATTERNS:
            if pat.search(text):
                raise StorageConnectorError("refusing to stage proposal containing an inline secret")
        dest = _safe_rel(self.root, f"proposals/{safe_name}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        return {
            "proposal": safe_name,
            "path": f"proposals/{safe_name}",
            "revision": "sha256:" + hashlib.sha256(data).hexdigest(),
        }

    def commit_approved(
        self,
        proposal_name: str,
        target_rel_path: str,
        *,
        expected_revision: str | None = None,
    ) -> dict[str, Any]:
        safe_name = _safe_proposal_name(proposal_name)
        proposal = _safe_rel(self.root, f"proposals/{safe_name}")
        if not proposal.is_file():
            raise StorageConnectorError(f"staged proposal not found: {safe_name}")
        target = _safe_rel(self.root, target_rel_path)
        if expected_revision is not None:
            current = self.stat_revision(target_rel_path)["revision"]
            if current != expected_revision:
                raise StorageConnectorError(
                    f"STALE_WRITE: expected {expected_revision}, observed {current}"
                )
        data = proposal.read_bytes()
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.with_name(f".{target.name}.tmp")
        tmp.write_bytes(data)
        tmp.replace(target)
        applied = _safe_rel(self.root, f"applied/{safe_name}")
        applied.parent.mkdir(parents=True, exist_ok=True)
        proposal.replace(applied)
        return {
            "committed": target_rel_path,
            "archived_proposal": f"applied/{safe_name}",
            "revision": "sha256:" + hashlib.sha256(data).hexdigest(),
        }

    def sync_cache(self, cache_dir: Path) -> dict[str, Any]:
        if self.boundary == "CLOUD_ONLY":
            raise StorageConnectorError("CLOUD_ONLY forbids local cache synchronization")
        dest_root = cache_dir.expanduser().resolve()
        dest_root.mkdir(parents=True, exist_ok=True)
        copied = 0
        for item in self.list():
            src = _safe_rel(self.root, item["path"])
            dst = _safe_rel(dest_root, item["path"])
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            copied += 1
        return {"cache_dir": str(dest_root), "synced_files": copied}


class WebDavConnector:
    """Executable stdlib WebDAV driver (Nextcloud, OwnCloud, Synology, or custom WebDAV).

    Credentials are read strictly from the environment variable referenced in
    ``auth.credential_ref`` (format ``env:VAR_NAME`` as ``user:pass`` or bearer token).
    """

    def __init__(self, manifest: dict[str, Any], *, timeout: float = 15.0) -> None:
        self.manifest = manifest
        base_url = str(manifest.get("root_locator", "")).rstrip("/")
        if not base_url.startswith(("http://", "https://")):
            raise StorageConnectorError("WebDAV connector requires an http(s):// root_locator")
        self.base_url = base_url
        self.boundary = manifest.get("storage_boundary", "UNRESTRICTED")
        self.timeout = timeout

    def _auth_header(self) -> dict[str, str]:
        ref = str((self.manifest.get("auth") or {}).get("credential_ref", ""))
        if not ref.startswith("env:"):
            return {}
        val = os.environ.get(ref[4:], "").strip()
        if not val:
            return {}
        if ":" in val and not val.lower().startswith("bearer "):
            token = base64.b64encode(val.encode("utf-8")).decode("ascii")
            return {"Authorization": f"Basic {token}"}
        return {"Authorization": val if val.lower().startswith("bearer ") else f"Bearer {val}"}

    def _url(self, rel_path: str) -> str:
        clean = rel_path.lstrip("/")
        if ".." in Path(clean).parts:
            raise StorageConnectorError(f"path escapes WebDAV root: {rel_path!r}")
        return f"{self.base_url}/{clean}" if clean else self.base_url

    def _request(self, method: str, rel_path: str, data: bytes | None = None, extra_headers: dict[str, str] | None = None):
        headers = self._auth_header()
        if extra_headers:
            headers.update(extra_headers)
        req = urllib.request.Request(self._url(rel_path), data=data, headers=headers, method=method)
        return urllib.request.urlopen(req, timeout=self.timeout)

    def list(self, prefix: str = "") -> list[dict[str, Any]]:
        with self._request("PROPFIND", prefix, extra_headers={"Depth": "1"}) as resp:
            body = resp.read().decode("utf-8", errors="replace")
        hrefs = re.findall(r"<(?:[A-Za-z0-9_-]+:)?href>([^<]+)</(?:[A-Za-z0-9_-]+:)?href>", body)
        return [{"path": unquote(h).lstrip("/")} for h in hrefs if h and not h.endswith("/")]

    def read(self, rel_path: str) -> tuple[bytes, str]:
        with self._request("GET", rel_path) as resp:
            raw = resp.read()
            etag = resp.headers.get("ETag")
        rev = etag.strip('"') if etag else ("sha256:" + hashlib.sha256(raw).hexdigest())
        return raw, rev

    def stat_revision(self, rel_path: str) -> dict[str, Any]:
        try:
            with self._request("HEAD", rel_path) as resp:
                etag = (resp.headers.get("ETag") or "").strip('"') or None
                size = int(resp.headers.get("Content-Length") or 0)
            return {"path": rel_path, "exists": True, "revision": etag, "size": size}
        except Exception:
            return {"path": rel_path, "exists": False, "revision": None, "size": 0}

    def stage_proposal(self, name: str, content: bytes | str) -> dict[str, Any]:
        safe_name = _safe_proposal_name(name)
        data = content.encode("utf-8") if isinstance(content, str) else bytes(content)
        text = data.decode("utf-8", errors="replace")
        for pat in FORBIDDEN_SECRET_PATTERNS:
            if pat.search(text):
                raise StorageConnectorError("refusing to stage proposal containing an inline secret")
        rel = f"proposals/{safe_name}"
        with self._request("PUT", rel, data=data, extra_headers={"Content-Type": "application/octet-stream"}):
            pass
        return {"proposal": safe_name, "path": rel, "revision": "sha256:" + hashlib.sha256(data).hexdigest()}

    def commit_approved(
        self,
        proposal_name: str,
        target_rel_path: str,
        *,
        expected_revision: str | None = None,
    ) -> dict[str, Any]:
        safe_name = _safe_proposal_name(proposal_name)
        data, _ = self.read(f"proposals/{safe_name}")
        if expected_revision is not None:
            current = self.stat_revision(target_rel_path)["revision"]
            if current != expected_revision:
                raise StorageConnectorError(
                    f"STALE_WRITE: expected {expected_revision}, observed {current}"
                )
        with self._request("PUT", target_rel_path, data=data, extra_headers={"Content-Type": "application/octet-stream"}):
            pass
        return {"committed": target_rel_path, "revision": "sha256:" + hashlib.sha256(data).hexdigest()}

    def sync_cache(self, cache_dir: Path) -> dict[str, Any]:
        if self.boundary == "CLOUD_ONLY":
            raise StorageConnectorError("CLOUD_ONLY forbids local cache synchronization")
        dest_root = cache_dir.expanduser().resolve()
        dest_root.mkdir(parents=True, exist_ok=True)
        copied = 0
        for item in self.list():
            rel = item["path"]
            data, _ = self.read(rel)
            dst = _safe_rel(dest_root, rel)
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(data)
            copied += 1
        return {"cache_dir": str(dest_root), "synced_files": copied}


def open_connector(manifest: dict[str, Any]) -> StorageConnector:
    """Validate a connector manifest and instantiate an executable runtime driver."""
    errors = validate_connector_manifest(manifest)
    if errors:
        raise StorageConnectorError("invalid storage connector manifest: " + "; ".join(errors))
    backend = manifest.get("backend_type")
    if backend in ("local_fs", "obsidian_vault", "git"):
        return LocalFsConnector(manifest)
    if backend in ("nextcloud_webdav", "webdav"):
        return WebDavConnector(manifest)
    raise StorageConnectorError(
        f"no built-in runtime driver for backend_type={backend!r} "
        "(supported executable drivers: local_fs, obsidian_vault, git, nextcloud_webdav)"
    )
