"""Link (or copy on restricted Windows filesystems) active skills, prune dangling entries, and unsync."""
import shutil
import sys
from pathlib import Path

from .common import home, locked, providers

MANAGED_MARKER = ".wayslate-managed"


def register(commands):
    parser = commands.add_parser("sync", help="refresh or remove provider skill links")
    parser.add_argument("--only", metavar="PROVIDER")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--unsync", action="store_true", help="remove all Wayslate-managed skill links/copies from providers")
    parser.set_defaults(run=run)


def link_target(link: Path) -> Path | None:
    try:
        return link.resolve()
    except (OSError, RuntimeError):
        return None


def _managed_copy_target(entry: Path) -> Path | None:
    marker = entry / MANAGED_MARKER
    if entry.is_dir() and not entry.is_symlink() and marker.is_file():
        try:
            return Path(marker.read_text(encoding="utf-8").strip()).resolve()
        except OSError:
            return None
    return None


def _install_skill(skill: Path, dest: Path, *, force_copy: bool = False) -> str:
    if not force_copy:
        try:
            dest.symlink_to(skill, target_is_directory=True)
            return "linked"
        except (OSError, NotImplementedError):
            pass
    # Fallback for Windows environments without symlink privileges / Developer Mode.
    shutil.copytree(skill, dest)
    (dest / MANAGED_MARKER).write_text(str(skill.resolve()) + "\n", encoding="utf-8")
    return "copied"


def unsync(root: Path, only=None, dry_run: bool = False) -> int:
    configured = providers()
    if only is not None and only not in configured:
        raise ValueError(f"unknown or disabled provider: {only}")
    source = (root / "skills").resolve()
    removed = 0
    for name, provider in configured.items():
        if only is not None and name != only:
            continue
        destination = provider.skills_dir.resolve()
        if not destination.exists():
            continue
        for entry in sorted(destination.iterdir()):
            owned = False
            if entry.is_symlink():
                target = link_target(entry)
                if target is not None and target.parent == source:
                    owned = True
            else:
                target = _managed_copy_target(entry)
                if target is not None and target.parent == source:
                    owned = True
            if not owned:
                continue
            if not dry_run:
                if entry.is_symlink():
                    entry.unlink()
                else:
                    shutil.rmtree(entry)
            removed += 1
            print(f"{name}/{entry.name}: {'would remove' if dry_run else 'removed'}")
    print(f"unsync: {'would remove' if dry_run else 'removed'} {removed} Wayslate-managed entries")
    return 0


def refresh(root, only=None, dry_run=False, force_copy=False):
    configured = providers()
    if only is not None and only not in configured:
        raise ValueError(f"unknown or disabled provider: {only}")
    source = (root / "skills").resolve()
    active = sorted(path for path in source.glob("*") if (path / "SKILL.md").is_file())
    active_names = {p.name for p in active}
    skipped = False
    for name, provider in configured.items():
        if only is not None and name != only:
            continue
        destination = provider.skills_dir.resolve()
        if destination == root or destination.is_relative_to(source):
            raise ValueError(f"{name} skills_dir overlaps the Wayslate home or its active skills")
        pruned = set()
        if destination.exists():
            for link in sorted(destination.iterdir()):
                if link.is_symlink():
                    if link.exists():
                        continue
                    target = link_target(link)
                    if target is None or target.parent != source:
                        continue
                    if not dry_run:
                        link.unlink()
                    pruned.add(link)
                    print(f"{name}/{link.name}: {'would prune' if dry_run else 'pruned'} dangling link")
                else:
                    target = _managed_copy_target(link)
                    if target is not None and target.parent == source and link.name not in active_names:
                        if not dry_run:
                            shutil.rmtree(link)
                        pruned.add(link)
                        print(f"{name}/{link.name}: {'would prune' if dry_run else 'pruned'} retired copy")
        elif active and not dry_run:
            destination.mkdir(parents=True, exist_ok=True)

        for skill in active:
            link = destination / skill.name
            if link.is_symlink() and link_target(link) == skill.resolve():
                continue
            managed_target = _managed_copy_target(link)
            if managed_target is not None and managed_target == skill.resolve():
                if not dry_run:
                    shutil.rmtree(link)
                    _install_skill(skill, link, force_copy=True)
                print(f"{name}/{skill.name}: {'would refresh copy' if dry_run else 'refreshed copy'}")
                continue
            if link not in pruned and (link.exists() or link.is_symlink()):
                print(f"{name}/{skill.name}: destination already exists, skipped", file=sys.stderr)
                skipped = True
                continue
            mode = "would link"
            if not dry_run:
                mode = _install_skill(skill, link, force_copy=force_copy)
            print(f"{name}/{skill.name}: {mode}")
    return 1 if skipped else 0


def run(args):
    root = home()
    if getattr(args, "unsync", False):
        if args.dry_run:
            return unsync(root, args.only, dry_run=True)
        with locked(root / ".wayslate-state" / "home.lock"):
            return unsync(root, args.only)
    if args.dry_run:
        return refresh(root, args.only, dry_run=True)
    with locked(root / ".wayslate-state" / "home.lock"):
        return refresh(root, args.only)
