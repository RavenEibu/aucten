"""Paths, configuration, and filesystem utilities shared by the commands."""
import getpass
import hashlib
import os
import re
import shutil
import site
import subprocess
import sys
import tempfile
import tomllib
import zipfile
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from tempfile import NamedTemporaryFile


_ZIPAPP_KIT_CACHE: Path | None = None


def _is_owned_by_current_user(path: Path) -> bool:
    if path.is_symlink():
        return False
    if os.name == "nt":
        return True
    try:
        return path.lstat().st_uid == os.getuid()
    except OSError:
        return False


def _zipapp_cache_root() -> Path:
    xdg = os.environ.get("XDG_CACHE_HOME", "").strip()
    if xdg:
        base = Path(xdg).expanduser()
    elif os.name == "nt":
        local_app = os.environ.get("LOCALAPPDATA", "").strip()
        base = Path(local_app) if local_app else Path.home() / ".cache"
    else:
        base = Path.home() / ".cache"
    candidate = base / "wayslate-zipapp"
    try:
        candidate.mkdir(mode=0o700, parents=True, exist_ok=True)
        if _is_owned_by_current_user(candidate):
            if os.name != "nt":
                os.chmod(candidate, 0o700)
            return candidate
    except OSError:
        pass
    uid_tag = str(os.getuid()) if hasattr(os, "getuid") else re.sub(r"[^A-Za-z0-9_-]", "_", getpass.getuser())
    fallback = Path(tempfile.gettempdir()) / f"wayslate-zipapp-{uid_tag}"
    fallback.mkdir(mode=0o700, parents=True, exist_ok=True)
    if not _is_owned_by_current_user(fallback):
        return Path(tempfile.mkdtemp(prefix="wayslate-zipapp-"))
    if os.name != "nt":
        os.chmod(fallback, 0o700)
    return fallback


def _verified_extracted_kit(dest: Path, archive_digest: str) -> bool:
    marker = dest / ".extracted"
    core = dest / "core" / "CORE_RULES.md"
    if not dest.is_dir() or not _is_owned_by_current_user(dest):
        return False
    if not marker.is_file() or marker.is_symlink() or not core.is_file() or core.is_symlink():
        return False
    try:
        recorded = marker.read_text(encoding="utf-8").strip()
        core_digest = hashlib.sha256(core.read_bytes()).hexdigest()
    except OSError:
        return False
    return recorded == f"{archive_digest}:{core_digest}"


def _extract_zipapp_kit() -> Path | None:
    """If running from a single-file .pyz zipapp, safely extract bundled share/wayslate once."""
    global _ZIPAPP_KIT_CACHE
    if _ZIPAPP_KIT_CACHE is not None and (_ZIPAPP_KIT_CACHE / "core" / "CORE_RULES.md").is_file():
        return _ZIPAPP_KIT_CACHE
    here = Path(__file__)
    archive: Path | None = None
    for parent in (here, *here.parents):
        if parent.is_file() and zipfile.is_zipfile(parent):
            archive = parent
            break
    if archive is None:
        return None
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()[:12]
    cache_root = _zipapp_cache_root()
    dest = cache_root / f"kit-{digest}"
    if not _verified_extracted_kit(dest, digest):
        prefix = "share/wayslate/"
        stage = Path(tempfile.mkdtemp(dir=cache_root, prefix=f".tmp-kit-{digest}-"))
        try:
            if os.name != "nt":
                os.chmod(stage, 0o700)
            stage_resolved = stage.resolve()
            with zipfile.ZipFile(archive, "r") as zf:
                for info in zf.infolist():
                    if info.is_dir() or not info.filename.startswith(prefix):
                        continue
                    rel = info.filename[len(prefix):]
                    target = (stage_resolved / rel).resolve()
                    if not target.is_relative_to(stage_resolved):
                        continue
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(zf.read(info.filename))
            core = stage / "core" / "CORE_RULES.md"
            if not core.is_file():
                shutil.rmtree(stage, ignore_errors=True)
                return None
            core_digest = hashlib.sha256(core.read_bytes()).hexdigest()
            (stage / ".extracted").write_text(f"{digest}:{core_digest}\n", encoding="utf-8")
            if dest.exists() or dest.is_symlink():
                if _verified_extracted_kit(dest, digest):
                    shutil.rmtree(stage, ignore_errors=True)
                elif _is_owned_by_current_user(dest):
                    shutil.rmtree(dest, ignore_errors=True)
                    stage.rename(dest)
                else:
                    # Pre-planted untrusted directory: keep using our private stage instead.
                    _ZIPAPP_KIT_CACHE = stage
                    return stage
            else:
                try:
                    stage.rename(dest)
                except OSError:
                    if _verified_extracted_kit(dest, digest):
                        shutil.rmtree(stage, ignore_errors=True)
                    else:
                        _ZIPAPP_KIT_CACHE = stage
                        return stage
        except Exception:
            shutil.rmtree(stage, ignore_errors=True)
            raise
    if _verified_extracted_kit(dest, digest):
        _ZIPAPP_KIT_CACHE = dest
        return dest
    return None


def tools_dir() -> Path:
    """Return the directory containing Wayslate's bundled standalone tool scripts."""
    bundled = kit_root() / "tools"
    if (bundled / "manifest_check.py").is_file():
        return bundled
    return Path(__file__).resolve().parents[1]


def kit_root():
    """Return the Wayslate kit asset root (env override, git checkout, zipapp bundle, or installed wheel share dir)."""
    env = os.environ.get("WAYSLATE_KIT")
    if env:
        return Path(env).expanduser().resolve()
    zipped = _extract_zipapp_kit()
    if zipped is not None:
        return zipped
    checkout = Path(__file__).resolve().parents[2]
    if (checkout / "core" / "CORE_RULES.md").is_file():
        return checkout
    installed = Path(sys.prefix) / "share" / "wayslate"
    if (installed / "core" / "CORE_RULES.md").is_file():
        return installed
    user_base = getattr(site, "USER_BASE", None)
    if user_base:
        user_installed = Path(user_base) / "share" / "wayslate"
        if (user_installed / "core" / "CORE_RULES.md").is_file():
            return user_installed
    return checkout


def home():
    return Path(os.environ.get("WAYSLATE_HOME") or "~/.wayslate").expanduser().resolve()


def human():
    return os.environ.get("WAYSLATE_HUMAN") or os.environ.get("AGENT_HUMAN") or getpass.getuser()


def author():
    return re.sub(r"[^A-Za-z0-9_.-]", "_", human())[:32]


def read_config(name):
    try:
        with (home() / "config" / f"{name}.toml").open("rb") as stream:
            return tomllib.load(stream)
    except FileNotFoundError:
        return {}


@dataclass(frozen=True)
class Provider:
    skills_dir: Path
    session_log_dirs: tuple[Path, ...]


def providers():
    codex_home = Path(os.environ.get("CODEX_HOME") or "~/.codex").expanduser()
    defaults = {
        "claude": Provider(Path("~/.claude/skills"), (Path("~/.claude/projects"),)),
        "codex": Provider(codex_home / "skills", (codex_home / "sessions",)),
        "gemini": Provider(Path("~/.gemini/antigravity-cli/skills"), ()),
    }
    overrides = read_config("providers").get("providers", {})
    configured = {}
    for name in dict.fromkeys([*defaults, *overrides]):
        settings = overrides.get(name, {})
        if settings.get("enabled", True) is False:
            continue
        default = defaults.get(name)
        directory = settings.get("skills_dir", default.skills_dir if default else None)
        logs = settings.get("session_log_dirs", default.session_log_dirs if default else ())
        if not isinstance(directory, (str, Path)) or not directory:
            raise ValueError(f"provider {name} requires a skills_dir")
        if not isinstance(logs, (list, tuple)):
            raise ValueError(f"provider {name} requires a list of session_log_dirs")
        configured[name] = Provider(expand_path(directory), tuple(expand_path(path) for path in logs))
    return configured


def expand_path(value):
    if not isinstance(value, (str, Path)):
        raise ValueError("provider paths must be strings")
    path = Path(os.path.expandvars(str(value))).expanduser()
    return path if path.is_absolute() else home() / path


def git(root, *args, check=True, input=None):
    return subprocess.run(
        ["git", "--literal-pathspecs", "-C", str(root), *args],
        capture_output=True, check=check, input=input,
    )


def git_root(directory):
    try:
        result = git(directory, "rev-parse", "--show-toplevel", check=False)
    except FileNotFoundError:
        return None
    if result.returncode == 0:
        return Path(os.fsdecode(result.stdout.rstrip(b"\r\n"))).resolve()
    return None


def commit(root, message, *paths):
    identity = []
    for field, fallback in (("name", "Wayslate"), ("email", "wayslate@localhost")):
        key = f"user.{field}"
        if git(root, "config", "--get", key, check=False).returncode:
            identity.extend(("-c", f"{key}={fallback}"))
    args = ("--", *paths) if paths else ()
    git(root, *identity, "commit", "-q", "-m", message, *args)


def atomic_write(path, contents):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(contents)
            stream.close()
            temporary.replace(path)
        finally:
            stream.close()
            temporary.unlink(missing_ok=True)


@contextmanager
def locked(path):
    """Hold a process lock whose operating system releases it on exit."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+b") as stream:
        if os.name == "nt":
            import msvcrt

            stream.seek(0)
            msvcrt.locking(stream.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl

            fcntl.flock(stream.fileno(), fcntl.LOCK_EX)
        yield


def positive_int(value):
    number = int(value)
    if number <= 0:
        raise ValueError("expected a positive integer")
    return number
