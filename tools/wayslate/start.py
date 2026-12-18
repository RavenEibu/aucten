"""Friendly one-command setup wizard: home, rules, skills, project, knowledge index, and check."""
import argparse
import getpass
import hashlib
import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

from . import check as check_cmd
from . import index as index_cmd
from . import init_home, init_project, sync as sync_cmd
from .common import commit, git, git_root, home, locked

BANNER = r"""
  ┌────────────────────────────────────────────────────────────────────────┐
  │  ██╗    ██╗ █████╗ ██╗   ██╗███████╗██╗      █████╗ ████████╗███████╗  │
  │  ██║    ██║██╔══██╗╚██╗ ██╔╝██╔════╝██║     ██╔══██╗╚══██╔══╝██╔════╝  │
  │  ██║ █╗ ██║███████║ ╚████╔╝ ███████╗██║     ███████║   ██║   █████╗    │
  │  ██║███╗██║██╔══██║  ╚██╔╝  ╚════██║██║     ██╔══██║   ██║   ██╔══╝    │
  │  ╚███╔███╔╝██║  ██║   ██║   ███████║███████╗██║  ██║   ██║   ███████╗  │
  │   ╚══╝╚══╝ ╚═╝  ╚═╝   ╚═╝   ╚══════╝╚══════╝╚═╝  ╚═╝   ╚═╝   ╚══════╝  │
  │                TUA SCIENTIA · TUAE LEGES · QUAVIS MENTE                │
  └────────────────────────────────────────────────────────────────────────┘
"""


def register(commands):
    p = commands.add_parser("start", help="guided one-command setup for a new user and project")
    p.add_argument("repo", nargs="?", type=Path, default=Path.cwd(), help="project folder to initialize (default: current directory)")
    p.add_argument("--name", help="project name")
    p.add_argument("--owner", help="your name or login")
    p.add_argument("--language", help="preferred language (default: auto; or BCP 47 tag such as en, es, zh, ja)")
    p.add_argument("--mode", choices=("solo", "team"), help="working style: solo or team")
    p.add_argument("--yes", action="store_true", help="accept defaults without prompting")
    p.add_argument("--no-sync", action="store_true", help="skip linking skills into AI provider directories")
    p.add_argument("--minimal", action="store_true", help="lean solo setup (omit deployment.json and extra templates/)")
    p.set_defaults(run=run)


def _prompt(question, default, non_interactive):
    if non_interactive:
        return default
    try:
        answer = input(f"{question} [{default}]: ").strip()
    except EOFError:
        return default
    return answer or default


def _slug(text):
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    if not slug:
        digest = hashlib.sha256(text.encode("utf-8")).hexdigest()[:8]
        slug = f"project-{digest}"
    if slug == "home":
        slug = "home-project"
    return slug


def _set_user_language(home_dir, owner, language):
    humans_path = home_dir / "config" / "humans.toml"
    if not humans_path.is_file():
        return False
    with locked(home_dir / ".wayslate-state" / "home.lock"):
        data = tomllib.loads(humans_path.read_text(encoding="utf-8"))
        login = _slug(owner)
        humans = data.get("humans", {})
        if login in humans:
            return False
        block = f"\n[humans.{login}]\nname = {json.dumps(owner, ensure_ascii=False)}\nlanguage = {json.dumps(language, ensure_ascii=False)}\n"
        with humans_path.open("a", encoding="utf-8") as stream:
            stream.write(block)
        return True


def _write_deployment(repo, slug, owner, language, mode):
    target = repo / "deployment.json"
    if target.exists():
        return False
    login = _slug(owner)
    topology = "GIT_REVIEWED_TEAM" if mode == "team" else "INDIVIDUAL_WORK"
    payload = {
        "version": 2,
        "deployment_id": slug,
        "mode": topology,
        "context_registry": "CONTEXT.toml",
        "framework_root": "wayslate:kit",
        "users": [{"user_id": login, "language": language}],
        "repositories": [{"repository_id": slug, "role": "PROJECT_CONTEXT", "location": ".", "authority": True}],
        "work_contexts": [{
            "context_id": slug,
            "repository_id": slug,
            "scope": "PROJECT",
            "context_ref": "context.md",
            "format": "TASK_CAPSULE_MARKDOWN",
        }],
        "runtime": {"discovery": "AT_EXECUTION"},
        "secrets": {"storage": "EXTERNAL_OWNER_SCOPED_STORE", "plaintext_git": False},
    }
    if topology == "GIT_REVIEWED_TEAM":
        payload["coordination"] = {
            "provider": "github",
            "project_repository_id": slug,
            "integration_branch": "main",
            "user_branch_prefix": "user/",
            "human_review_required": True,
            "agent_merge_allowed": False,
        }
    target.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return True


def _register_knowledge_root(home_dir, slug, repo):
    cfg = home_dir / "config" / "knowledge.toml"
    if not cfg.is_file():
        return None
    repo_resolved = repo.expanduser().resolve()
    with locked(home_dir / ".wayslate-state" / "home.lock"):
        data = tomllib.loads(cfg.read_text(encoding="utf-8"))
        roots = data.get("roots", {})
        for existing_spec in roots.values():
            if isinstance(existing_spec, dict) and isinstance(existing_spec.get("path"), str):
                existing_path = (home_dir / Path(existing_spec["path"]).expanduser()).resolve()
                if existing_path == repo_resolved:
                    return None
        key = re.sub(r"[^a-zA-Z0-9_-]+", "_", slug) or "project"
        if key == "home":
            key = "home-project"
        if key in roots:
            suffix = hashlib.sha256(str(repo_resolved).encode("utf-8")).hexdigest()[:6]
            key = f"{key}-{suffix}"
            while key in roots:
                key = f"{key}-x"
        block = (
            f"\n[roots.{key}]\n"
            f"path = {json.dumps(str(repo_resolved), ensure_ascii=False)}\n"
            'visibility = "shared"\n'
            'include = ["*.md", "templates/*.md", "decisions/*.md", "docs/*.md"]\n'
            'exclude = ["node_modules/*", "venv/*", "dist/*", "build/*", "target/*", "vendor/*"]\n'
        )
        with cfg.open("a", encoding="utf-8") as stream:
            stream.write(block)
        return key


def _commit_home_config(home_dir, message, *relative_paths):
    try:
        if git_root(home_dir) != home_dir:
            return
        with locked(home_dir / ".wayslate-state" / "home.lock"):
            existing = [p for p in relative_paths if (home_dir / p).is_file()]
            if not existing:
                return
            if not git(home_dir, "status", "--porcelain", "--", *existing).stdout:
                return
            git(home_dir, "add", "--", *existing)
            commit(home_dir, message, *existing)
    except (FileNotFoundError, OSError, subprocess.CalledProcessError):
        pass


def run(args):
    non_interactive = args.yes or not sys.stdin.isatty()
    repo = args.repo.expanduser().resolve()
    default_owner = getpass.getuser()
    default_name = repo.name or "My Project"

    print(BANNER)
    print("Welcome to Wayslate. Answer up to 4 short questions (press Enter for defaults).\n")

    owner = args.owner or _prompt("1/4 Your name", default_owner, non_interactive)
    language = args.language or _prompt("2/4 Language (auto detects what you write; or e.g. en, es, zh)", "auto", non_interactive)
    name = args.name or _prompt("3/4 Project name", default_name, non_interactive)
    mode = args.mode or _prompt("4/4 Working mode (solo or team)", "solo", non_interactive).lower()
    if mode not in ("solo", "team"):
        mode = "solo"
    slug = _slug(name)

    print("\nSetting up Wayslate...")
    init_home.run(argparse.Namespace(no_seed=False))
    home_dir = home()
    config_changed = []
    if _set_user_language(home_dir, owner, language):
        config_changed.append("config/humans.toml")

    if not args.no_sync:
        rc = sync_cmd.run(argparse.Namespace(only=None, dry_run=False))
        if rc != 0:
            print("Note: some provider skill links already existed and were kept untouched.")

    minimal = getattr(args, "minimal", False)
    init_project.run(argparse.Namespace(repo=repo, name=name, owner=owner, language=language, entry=[], adapters="core", minimal=minimal))
    if not minimal and _write_deployment(repo, slug, owner, language, mode):
        print(f"deployment: wrote {repo / 'deployment.json'} ({mode})")

    registered_key = _register_knowledge_root(home_dir, slug, repo)
    if registered_key:
        config_changed.append("config/knowledge.toml")
        print(f"knowledge: registered {registered_key} in {home_dir / 'config' / 'knowledge.toml'}")

    if config_changed:
        _commit_home_config(home_dir, f"start: configure {slug}", *config_changed)

    index_rc = index_cmd.run(argparse.Namespace(action="build"))
    if index_rc != 0:
        print("Note: knowledge index build reported a warning; run `wayslate index build` later.", file=sys.stderr)

    check_rc = check_cmd.run(argparse.Namespace(repo=repo, json=False))

    print("\nReady.")
    print(f"  Core rules (universal): {home_dir / 'rules' / 'core.md'}")
    print(f"  Your rules (grows with you): {home_dir / 'rules' / 'user.md'}")
    print(f"  Project entry point: {repo / 'AI_BOOTSTRAP.md'}")
    print("\nNext step: open any AI client (web chat, OpenCode, Copilot, OpenRouter, or a local model) in this folder and start working.")
    print('Try: wayslate ask "What is the current goal?"')
    return 0 if check_rc == 0 else check_rc
