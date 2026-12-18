"""Unified read-only repository check: routing, lint, doctor, and manifest gate.

Security invariant: never execute scripts or code from the target repository.
Always run Wayslate's own bundled validators against the target directory.
"""
import json
import subprocess
import sys
from pathlib import Path

from .common import tools_dir


def register(commands):
    p = commands.add_parser("check", help="run read-only repository checks (routing, lint, doctor, manifest)")
    p.add_argument("repo", nargs="?", type=Path, default=Path.cwd(), help="repository root to check")
    p.add_argument("--json", action="store_true", help="emit JSON report")
    p.set_defaults(run=run)


def _run_tool(script, argv, cwd):
    proc = subprocess.run([sys.executable, str(script), *argv], cwd=str(cwd), capture_output=True, text=True)
    return {
        "script": script.name,
        "exit_code": proc.returncode,
        "ok": proc.returncode == 0,
        "stdout": proc.stdout.strip(),
        "stderr": proc.stderr.strip(),
    }


def _run_manifest_check(repo: Path, bundled_tools: Path) -> dict:
    manifest_script = bundled_tools / "manifest_check.py"
    if manifest_script.is_file():
        return _run_tool(manifest_script, ["--root", str(repo)], repo)
    import manifest_check

    rc, output = manifest_check.check_root(repo)
    return {
        "script": "manifest_check.py",
        "exit_code": rc,
        "ok": rc == 0,
        "stdout": output.strip(),
        "stderr": "",
    }


def run(args):
    repo = args.repo.expanduser().resolve()
    bundled_tools = tools_dir()
    checks = []
    if (repo / "MANIFEST.toml").is_file():
        checks.append(_run_manifest_check(repo, bundled_tools))
    if (repo / "CONTEXT.toml").is_file():
        route_script = bundled_tools / "route_context.py"
        if route_script.is_file():
            checks.append(_run_tool(route_script, ["--root", str(repo), "--check"], repo))
        lint_script = bundled_tools / "context_lint.py"
        if lint_script.is_file():
            checks.append(_run_tool(lint_script, ["--root", str(repo)], repo))
    doctor_script = bundled_tools / "context_doctor.py"
    if doctor_script.is_file():
        checks.append(_run_tool(doctor_script, [str(repo), "--json"], repo))

    all_ok = all(item["ok"] for item in checks)
    report = {"repo": str(repo), "status": "PASS" if all_ok else "FAIL", "checks": checks}
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"WAYSLATE_CHECK={report['status']} ({len(checks)} checks)")
        for item in checks:
            mark = "OK" if item["ok"] else "FAIL"
            print(f"- {item['script']}: {mark} (exit {item['exit_code']})")
    return 0 if all_ok else 1
