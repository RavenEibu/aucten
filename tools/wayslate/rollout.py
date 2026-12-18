"""CLI adapter for rolling out Wayslate releases to registered consumer repositories."""
from __future__ import annotations

import json
from pathlib import Path

import rollout_upgrade

from .common import kit_root


def register(commands):
    p = commands.add_parser(
        "rollout",
        help="propagate a Wayslate release to registered consumer repositories",
    )
    p.add_argument("--registry", type=Path, required=True, help="adoption registry JSON path")
    p.add_argument("--projects", type=Path, help="optional projects.toml for local checkout resolution")
    p.add_argument("--workspace-root", type=Path, help="optional root directory with local checkouts")
    p.add_argument("--target-version", help="target Wayslate version (defaults to installed kit version)")
    p.add_argument("--target-commit", help="target Wayslate commit SHA (defaults to kit HEAD)")
    p.add_argument("--changelog", type=Path, help="path to Wayslate CHANGELOG.md")
    p.add_argument("--dry-run", action="store_true", help="show rollout plan without modifying repositories")
    p.add_argument("--no-push", action="store_true", help="commit on local branches without pushing or opening PRs")
    p.add_argument("--no-clone", action="store_true", help="do not clone missing repos into temporary directories")
    p.add_argument("--update-registry", action="store_true", help="write rollout results back to the registry JSON")
    p.add_argument("--json", action="store_true", help="emit JSON report instead of Markdown")
    p.set_defaults(run=run)


def run(args):
    report = rollout_upgrade.run_rollout(
        args.registry.expanduser().resolve(),
        kit_root=kit_root(),
        projects_toml=args.projects.expanduser().resolve() if args.projects else None,
        workspace_root=args.workspace_root.expanduser().resolve() if args.workspace_root else None,
        target_version=args.target_version,
        target_commit=args.target_commit,
        changelog_path=args.changelog.expanduser().resolve() if args.changelog else None,
        dry_run=args.dry_run,
        no_push=args.no_push,
        no_clone=args.no_clone,
        update_registry=args.update_registry,
    )
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(rollout_upgrade.format_markdown_report(report), end="")
    return 0
