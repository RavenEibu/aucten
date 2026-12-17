"""Apply a Git patch, commit its changes, and refresh provider links."""
import os
import subprocess
import sys
from pathlib import Path

from .common import commit, git, git_root, home, locked
from .sync import refresh


def register(commands):
    parser = commands.add_parser("apply", help="apply and commit a proposal patch")
    parser.add_argument("patch")
    parser.set_defaults(run=run)


def run(args):
    root = home()
    proposals = root / "learning" / "proposals"
    patch = Path(args.patch).expanduser()
    if not patch.is_file():
        patch = proposals / patch
    if not patch.is_file():
        raise ValueError("proposal patch was not found")
    patch = patch.resolve()
    if git_root(root) != root:
        raise ValueError("apply requires the Wayslate home to be the root of a Git worktree")

    with locked(root / ".wayslate-state" / "home.lock"):
        if git(root, "status", "--porcelain", "--untracked-files=no").stdout:
            print("The Wayslate home has tracked changes. Commit them before applying a proposal.", file=sys.stderr)
            return 4

        archive = None
        if patch.is_relative_to(proposals):
            archive = root / "learning" / "applied" / patch.name
            if archive.exists() or archive.is_symlink():
                raise ValueError("a proposal with this filename has already been archived")
            proposal_path = patch.relative_to(root).as_posix()
            tracked = git(root, "ls-files", "--", proposal_path).stdout
        data = patch.read_bytes()
        git(root, "apply", "--check", "--index", "-", input=data)
        git(root, "apply", "--index", "-", input=data)
        moved = False
        try:
            if archive is not None:
                archive_path = archive.relative_to(root).as_posix()
                changed = git(root, "diff", "--cached", "--name-only", "--no-renames", "-z").stdout.split(b"\0")
                if any(os.fsencode(path) in changed for path in (archive_path, proposal_path)):
                    raise ValueError("a proposal patch cannot edit its own source or archive file")
                archive.parent.mkdir(parents=True, exist_ok=True)
                patch.rename(archive)
                moved = True
                paths = [archive_path]
                if tracked:
                    paths.append(proposal_path)
                git(root, "add", "-f", "-A", "--", *paths)
            commit(root, f"apply: {patch.stem}")
        except (OSError, ValueError, subprocess.CalledProcessError):
            if moved:
                archive.rename(patch)
                git(root, "reset", "-q", "--", proposal_path, archive_path)
            git(root, "apply", "--reverse", "--index", "-", input=data)
            raise

        from .index import after_change
        try:
            paths = git(root, "diff-tree", "--root", "-r", "--no-commit-id", "--name-only",
                        "--no-renames", "-z", "HEAD").stdout
            after_change(os.fsdecode(p) for p in paths.split(b"\0") if p)
        except (OSError, subprocess.CalledProcessError):
            print("warning: knowledge index needs an update", file=sys.stderr)

        print(f"applied: {patch.stem}")
        try:
            if refresh(root):
                print("warning: some provider links were skipped", file=sys.stderr)
        except (OSError, ValueError, RuntimeError) as error:
            print(f"warning: provider links need a sync ({error})", file=sys.stderr)
    return 0
