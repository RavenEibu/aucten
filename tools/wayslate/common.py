"""Paths, configuration, and filesystem utilities shared by the commands."""
import getpass
import hashlib
import os
import re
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


def _extract_zipapp_kit() -> Path | None:
    """If running from a single-file .pyz zipapp, extract bundled share/wayslate once."""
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
    cache_base = Path(os.environ.get("XDG_CACHE_HOME") or tempfile.gettempdir())
    dest = cache_base / "wayslate-zipapp" / f"kit-{digest}"
    marker = dest / ".extracted"
    if not marker.is_file():
        prefix = "share/wayslate/"
        dest.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(archive, "r") as zf:
            for info in zf.infolist():
                if info.is_dir() or not info.filename.startswith(prefix):
                    continue
                rel = info.filename[len(prefix):]
                target = (dest / rel).resolve()
                if not str(target).startswith(str(dest.resolve())):
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(zf.read(info.filename))
        marker.write_text(digest + "\n", encoding="utf-8")
    if (dest / "core" / "CORE_RULES.md").is_file():
        _ZIPAPP_KIT_CACHE = dest
        return dest
    return None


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
