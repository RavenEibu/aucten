"""List skills, estimate usage, and propose catalog changes."""
import re
import shutil
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from .common import atomic_write, git, home, locked, positive_int, providers

PATTERNS = (
    re.compile(r'"skill"\s*:\s*"([\w:.-]+)"'),
    re.compile(r"<command-name>/?([\w:.-]+)</command-name>"),
    re.compile(r"skills[/\\]([\w.-]+)[/\\]SKILL\.md"),
)


def register(commands):
    parser = commands.add_parser("skills", help="manage the skill catalog")
    subcommands = parser.add_subparsers(required=True)
    listing = subcommands.add_parser("list")
    listing.add_argument("--catalog", action="store_true")
    listing.set_defaults(run=list_skills)
    usage = subcommands.add_parser("usage")
    usage.add_argument("--days", type=positive_int, default=60)
    usage.set_defaults(run=count_usage)
    activate = subcommands.add_parser("activate")
    activate.add_argument("path")
    activate.add_argument("--name")
    activate.set_defaults(run=propose, activate=True)
    retire = subcommands.add_parser("retire")
    retire.add_argument("name")
    retire.set_defaults(run=propose, activate=False)


def description(file):
    match = re.search(r"^description:[ \t]*(.+)$", file.read_text(encoding="utf-8", errors="replace"), re.M)
    return match[1].strip().strip('"\'')[:110] if match else ""


def active_skills(root):
    return sorted(path for path in (root / "skills").glob("*/SKILL.md") if path.is_file())


def list_skills(args):
    root = home()
    print("Active skills")
    for file in active_skills(root):
        print(f"  {file.parent.name:<22} {description(file)}")
    if args.catalog:
        catalog = root / "catalog"
        print("\nCatalog")
        for file in sorted(catalog.rglob("SKILL.md")):
            if file.is_file():
                print(f"  {file.parent.relative_to(catalog).as_posix():<36} {description(file)}")


def count_usage(args):
    since = time.time() - args.days * 86400
    counts, scanned = Counter(), set()
    for provider in providers().values():
        for root in provider.session_log_dirs:
            for file in root.rglob("*.jsonl"):
                try:
                    real = file.resolve()
                    if real in scanned or file.stat().st_mtime < since:
                        continue
                    with file.open(encoding="utf-8", errors="replace") as stream:
                        scanned.add(real)
                        for line in stream:
                            # Codex can embed commands in JSON string fields with escaped paths.
                            line = line.replace("\\\\", "\\").replace(r'\"', '"')
                            for pattern in PATTERNS:
                                counts.update(pattern.findall(line))
                except (OSError, RuntimeError):
                    continue
    print(f"Approximate skill use over {args.days} days ({len(scanned)} session logs scanned).")
    active = {file.parent.name for file in active_skills(home())}
    for name in sorted(active, key=lambda name: (-counts[name], name)):
        print(f"  {name:<30} {counts.pop(name, 0):>5}")
    if counts:
        print("\nOther skills")
        for name, count in counts.most_common(15):
            print(f"  {name:<30} {count:>5}")


def proposal_paths(root, args):
    if args.activate:
        catalog = root / "catalog"
        source = (catalog / args.path).resolve()
        if not source.is_relative_to(catalog) or source == catalog:
            raise ValueError("the source must be a skill inside the catalog")
        name = args.name or source.name
        destination = root / "skills" / name
        move = source.relative_to(catalog).parts[0] == "retired"
    else:
        name = args.name
        source = root / "skills" / name
        destination = root / "catalog" / "retired" / name
        move = True

    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", name):
        raise ValueError("skill names must be 1–64 lowercase letters, digits, or hyphens and start with a letter or digit")
    if not (source / "SKILL.md").is_file() or source.resolve() != source:
        raise ValueError("the source must be a skill directory containing SKILL.md")
    if destination.resolve() != destination or destination.exists() or destination.is_symlink():
        raise ValueError("the destination already exists or crosses a symbolic link")
    return source, destination, move


def build_patch(root, source, destination, move, rename):
    with TemporaryDirectory(prefix="wayslate-proposal-") as directory:
        scratch = Path(directory)
        git(scratch, "init", "-q")
        copy = scratch / destination.relative_to(root)
        if move:
            previous = scratch / source.relative_to(root)
            shutil.copytree(source, previous, symlinks=True)
            git(scratch, "add", "-f", "-A", "--", ".")
        baseline = git(scratch, "write-tree").stdout.decode("ascii").strip()
        if move:
            copy.parent.mkdir(parents=True, exist_ok=True)
            previous.rename(copy)
        else:
            shutil.copytree(source, copy, symlinks=True)
        if rename:
            file = copy / "SKILL.md"
            if file.is_symlink():
                raise ValueError("cannot rename a skill whose SKILL.md is a symlink")
            body = file.read_bytes()
            frontmatter = re.match(rb"---\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|$)", body, re.S)
            if frontmatter:
                name = b"name: " + destination.name.encode("ascii")
                updated = re.sub(rb"^name:[^\r\n]*", name, frontmatter[1], count=1, flags=re.M)
                file.write_bytes(body[:frontmatter.start(1)] + updated + body[frontmatter.end(1):])
        git(scratch, "add", "-f", "-A", "--", ".")
        return git(scratch, "diff", "--cached", "--binary", "--no-color", "--no-ext-diff",
                   "--src-prefix=a/", "--dst-prefix=b/", "-M", baseline).stdout


def propose(args):
    root = home()
    with locked(root / ".wayslate-state" / "home.lock"):
        source, destination, move = proposal_paths(root, args)
        patch = build_patch(root, source, destination, move, args.activate and args.name)
        if not patch:
            raise ValueError("the proposal has no changes")
        git(root, "apply", "--check", "-", input=patch)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        action = "activate" if args.activate else "retire"
        path = root / "learning" / "proposals" / f"{stamp}-{action}-{destination.name}-{uuid4().hex[:8]}.patch"
        atomic_write(path, patch)
    print(f"proposal: {path}")
    print(f"Apply with: wayslate apply {path.name}")
