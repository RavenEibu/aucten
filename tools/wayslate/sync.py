"""Link active skills and prune dangling links owned by this home."""
import sys

from .common import home, locked, providers


def register(commands):
    parser = commands.add_parser("sync", help="refresh provider skill links")
    parser.add_argument("--only", metavar="PROVIDER")
    parser.add_argument("--dry-run", action="store_true")
    parser.set_defaults(run=run)


def link_target(link):
    try:
        return link.resolve()
    except (OSError, RuntimeError):
        return None


def refresh(root, only=None, dry_run=False):
    configured = providers()
    if only is not None and only not in configured:
        raise ValueError(f"unknown or disabled provider: {only}")
    source = root / "skills"
    active = sorted(path for path in source.glob("*") if (path / "SKILL.md").is_file())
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
                if not link.is_symlink() or link.exists():
                    continue
                target = link_target(link)
                if target is None or target.parent != source:
                    continue
                if not dry_run:
                    link.unlink()
                pruned.add(link)
                print(f"{name}/{link.name}: {'would prune' if dry_run else 'pruned'} dangling link")
        elif active and not dry_run:
            destination.mkdir(parents=True, exist_ok=True)

        for skill in active:
            link = destination / skill.name
            if link.is_symlink() and link_target(link) == skill.resolve():
                continue
            if link not in pruned and (link.exists() or link.is_symlink()):
                print(f"{name}/{skill.name}: destination already exists, skipped", file=sys.stderr)
                skipped = True
                continue
            if not dry_run:
                link.symlink_to(skill, target_is_directory=True)
            print(f"{name}/{skill.name}: {'would link' if dry_run else 'linked'}")
    return 1 if skipped else 0


def run(args):
    root = home()
    if args.dry_run:
        return refresh(root, args.only, dry_run=True)
    with locked(root / ".wayslate-state" / "home.lock"):
        return refresh(root, args.only)
