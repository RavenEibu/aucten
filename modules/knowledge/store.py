"""Source selection, byte provenance and transactional indexing."""
import fnmatch
import hashlib
import json
import os
import re
import sqlite3
import subprocess
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

try:
    from tools.synthetic_answer_citation_gate import MAX_BYTES, _read
except ModuleNotFoundError:
    from synthetic_answer_citation_gate import MAX_BYTES, _read

from .relations import rebuild_edges

DEFAULT_EXCLUDED_DIRS = frozenset({
    "node_modules",
    "venv",
    "dist",
    "build",
    "target",
    "vendor",
    "__pycache__",
    "site-packages",
})

_INDEX_SECRET = re.compile(
    r"BEGIN (?:[A-Z0-9-]+ )*PRIVATE KEY"
    r"|\b(?:glpat|glrt|gldt|ghp|gho|ghs|ghu|github_pat|xox[abp])[-_][A-Za-z0-9_.-]{12,}"
    r"|\b(?:sk|pk|rk)_(?:live|test)_[A-Za-z0-9]{16,}"
    r"|\bsk-[A-Za-z0-9_-]{20,}"
    r"|\bAKIA[0-9A-Z]{16}"
    r"|\bAIza[0-9A-Za-z_-]{35}\b"
    r"|\bya29\.[0-9A-Za-z._-]{10,}"
    r"|\bhf_[0-9A-Za-z]{20,}"
    r"|\bBearer[ \t]+[A-Za-z0-9._~+/=-]{20,}"
    r"|\b(?:postgres(?:ql)?|mysql|mariadb|mongodb(?:\+srv)?|redis|rediss|amqp|amqps)://[^:\s/]+:[^@\s]{4,}@",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Root:
    name: str
    path: Path
    visibility: str
    owner: str
    include: tuple
    exclude: tuple

    def accepts(self, path):
        def matches(pattern):
            return fnmatch.fnmatchcase(path, pattern) or (
                pattern.startswith("**/") and fnmatch.fnmatchcase(path, pattern[3:]))
        return any(map(matches, self.include)) and not any(map(matches, self.exclude))


def roots(home, config, login):
    settings = config.get("roots", {})
    if not isinstance(settings, dict) or "home" in settings:
        raise ValueError("expected named roots (home is reserved)")
    result = [Root("home", home, "private", config.get("home_owner", login),
                   ("library.md", "skills/*", "learning/applied/*"), ())]
    for name, spec in settings.items():
        if not re.fullmatch(r"[\w-]+", name) or not isinstance(spec, dict):
            raise ValueError("invalid root configuration")
        location = spec.get("path")
        visibility = spec.get("visibility", "private")
        owner = spec.get("owner", "")
        if not isinstance(location, str) or not location or visibility not in ("private", "shared"):
            raise ValueError("root requires path and valid visibility")
        if visibility == "private" and not (isinstance(owner, str) and owner.strip()):
            raise ValueError("private root requires owner")
        patterns = [spec.get("include", ["*.md"]), spec.get("exclude", [])]
        if any(not isinstance(p, list) or not all(isinstance(g, str) for g in p) for p in patterns):
            raise ValueError("expected glob lists")
        path = (home / Path(location).expanduser()).resolve()
        if any(path == r.path for r in result):
            raise ValueError("each knowledge root needs its own directory")
        result.append(Root(name, path, visibility, owner, *map(tuple, patterns)))
    return result


def signature(sources):
    return json.dumps([vars(r) for r in sources], default=str, sort_keys=True)


@contextmanager
def database(home):
    directory = home / ".wayslate-state"
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    try:
        with (directory / ".gitignore").open("x") as ignore:
            ignore.write("*\n")
    except FileExistsError:
        pass
    path = directory / "index.sqlite"
    os.close(os.open(path, os.O_CREAT | os.O_RDWR, 0o600))
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    try:
        with db:
            yield db
    finally:
        db.close()


def sections(lines):
    """Split text into chunks while keeping Markdown headings attached to their body."""
    start = None
    last_nonblank = None
    size = 0
    heading_only = False
    for n, line in enumerate(lines, 1):
        stripped = line.strip()
        if not stripped:
            # Blank line: if we only have heading lines buffered so far, keep the
            # heading attached to the immediately following paragraph instead of
            # emitting an orphaned heading chunk.
            if start and not heading_only:
                yield start, last_nonblank, "".join(lines[start - 1:last_nonblank]).rstrip("\r\n")
                start, last_nonblank, size, heading_only = None, None, 0, False
            continue
        if start and (line.startswith("#") or size >= 1200):
            yield start, last_nonblank, "".join(lines[start - 1:last_nonblank]).rstrip("\r\n")
            start, last_nonblank, size, heading_only = None, None, 0, False
        if start is None:
            start = n
            heading_only = line.startswith("#")
        elif not line.startswith("#"):
            heading_only = False
        last_nonblank = n
        size += len(line)
    if start:
        yield start, last_nonblank, "".join(lines[start - 1:last_nonblank]).rstrip("\r\n")


def evidence(path):
    parts = Path(path).parts
    if "generated" in parts or path.endswith(".patch"):
        return "generated"
    if "history" in parts or "archive" in parts:
        return "history"
    if "skills" in parts:
        return "skill"
    if "lessons" in parts or parts[:2] == ("learning", "applied"):
        return "lesson"
    return "canonical doc"


def git_tree(root):
    def git(*args):
        return subprocess.run(["git", "-C", root, *args], capture_output=True)
    try:
        result = git("rev-parse", "--verify", "HEAD")
    except FileNotFoundError:
        return "", {}
    if result.returncode:
        return "", {}
    commit = result.stdout.decode().strip()
    tree = git("ls-tree", "-rz", commit, "--", ".")
    tree.check_returncode()
    blobs = {}
    for entry in tree.stdout.split(b"\0"):
        if entry:
            info, path = entry.split(b"\t", 1)
            blobs[os.fsdecode(path)] = info.split()[-1].decode()
    return commit, blobs


def files(root, boundaries):
    if not root.path.is_dir():
        raise ValueError("configured source directory unavailable")
    for directory, dirs, names in os.walk(root.path):
        dirs[:] = sorted(
            d for d in dirs
            if not d.startswith(".")
            and d not in DEFAULT_EXCLUDED_DIRS
            and Path(directory, d) not in boundaries
            and (root.name != "home" or Path(directory) != root.path or d in ("skills", "learning"))
        )
        for name in sorted(names):
            file = Path(directory, name)
            path = file.relative_to(root.path).as_posix()
            if not name.startswith(".") and root.accepts(path) and not file.is_symlink() and file.is_file():
                yield path, file


def update(db, sources, full=False, home_paths=None):
    db.execute("BEGIN IMMEDIATE")
    db.execute("CREATE TABLE IF NOT EXISTS settings(signature TEXT, backend TEXT)")
    db.execute("""CREATE TABLE IF NOT EXISTS chunks(id INTEGER PRIMARY KEY, repo TEXT, path TEXT,
        start INTEGER, end INTEGER, text TEXT, revision TEXT, head TEXT, mtime INTEGER,
        digest TEXT, class TEXT, visibility TEXT, blob TEXT)""")
    db.execute("CREATE INDEX IF NOT EXISTS by_path ON chunks(repo,path)")
    try:
        db.execute("CREATE VIRTUAL TABLE temp.fts_probe USING fts5(text)")
        db.execute("DROP TABLE temp.fts_probe")
        db.execute("CREATE VIRTUAL TABLE IF NOT EXISTS lexical USING fts5(text)")
        backend = "fts5"
    except sqlite3.OperationalError as error:
        if "no such module: fts5" not in str(error):
            raise
        backend = "python"
    previous = db.execute("SELECT * FROM settings").fetchone()
    reset = full or not previous or tuple(previous) != (signature(sources), backend)
    if reset and backend == "fts5":
        db.execute("DELETE FROM lexical")
    old = {(r["repo"], r["path"]): (r["head"], r["mtime"], r["blob"]) for r in db.execute(
        "SELECT DISTINCT repo,path,head,mtime,blob FROM chunks")}
    def remove(key):
        if backend == "fts5":
            db.execute("DELETE FROM lexical WHERE rowid IN (SELECT id FROM chunks WHERE repo=? AND path=?)", key)
        db.execute("DELETE FROM chunks WHERE repo=? AND path=?", key)

    partial = home_paths is not None and not reset
    touched = {}
    boundaries = {root.path for root in sources}
    if partial:
        home = next(root.path for root in sources if root.name == "home")
        by_depth = sorted(sources, key=lambda root: len(root.path.parts), reverse=True)
        for path in home_paths:
            absolute = home / path
            root = next(root for root in by_depth if absolute.is_relative_to(root.path))
            touched.setdefault(root.name, set()).add(absolute.relative_to(root.path).as_posix())
        old = {key: value for key, value in old.items() if key[1] in touched.get(key[0], ())}
    changed = 0
    revision_changed = False
    for root in sources:
        if partial and root.name not in touched:
            continue
        head, blobs = git_tree(root.path)
        candidates = files(root, boundaries)
        if partial:
            candidates = ((p, root.path / p) for p in sorted(touched[root.name]) if root.accepts(p)
                          and not any(part.startswith(".") for part in Path(p).parts)
                          and (root.path / p).is_file() and not (root.path / p).is_symlink())
        for path, file in candidates:
            key = root.name, path
            stat = file.stat()
            blob = blobs.get(path)
            stamp = head, stat.st_mtime_ns, blob
            last = old.pop(key, None)
            if not reset and last == stamp:
                continue
            if not reset and last and last[1:] == stamp[1:]:
                revision_changed = True
                db.execute("""UPDATE chunks SET head=?, revision=CASE WHEN revision=head
                              THEN ? ELSE revision END WHERE repo=? AND path=?""", (head, head, *key))
                continue
            remove(key)
            changed += 1
            if stat.st_size > MAX_BYTES:
                continue
            try:
                raw, lines = _read(root.path, path)
            except UnicodeDecodeError:
                continue
            if b"\0" in raw:
                continue
            digest = hashlib.sha256(raw).hexdigest()
            oid = hashlib.new("sha256" if len(head) == 64 else "sha1",
                              f"blob {len(raw)}\0".encode() + raw).hexdigest()
            revision = head if oid == blobs.get(path) else "worktree-" + digest
            for start, end, body in sections(lines):
                if _INDEX_SECRET.search(body):
                    continue
                cur = db.execute("INSERT INTO chunks VALUES(NULL,?,?,?,?,?,?,?,?,?,?,?,?)",
                                 (*key, start, end, body, revision, head, stat.st_mtime_ns,
                                  digest, evidence(path), root.visibility, blob))
                if backend == "fts5":
                    db.execute("INSERT INTO lexical(rowid,text) VALUES(?,?)", (cur.lastrowid, body))
    for key in old:
        remove(key)
    if reset or changed or old or revision_changed:
        rebuild_edges(db)
    db.execute("DELETE FROM settings")
    db.execute("INSERT INTO settings VALUES(?,?)", (signature(sources), backend))
    return {"backend": backend, "updated_files": changed, "removed_files": len(old)}
