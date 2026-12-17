"""Unified read-only repository check: routing, lint, doctor, and manifest gate."""
import json
import subprocess
import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parents[1]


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


def run(args):
    repo = args.repo.expanduser().resolve()
    checks = []
    if (repo / "MANIFEST.toml").is_file() and (repo / "tools" / "manifest_check.py").is_file():
        checks.append(_run_tool(repo / "tools" / "manifest_check.py", [], repo))
    if (repo / "CONTEXT.toml").is_file():
        route_script = TOOLS_DIR / "route_context.py"
        if route_script.is_file():
            checks.append(_run_tool(route_script, ["--root", str(repo), "--check"], repo))
        lint_script = TOOLS_DIR / "context_lint.py"
        if lint_script.is_file():
            checks.append(_run_tool(lint_script, ["--root", str(repo)], repo))
    doctor_script = TOOLS_DIR / "context_doctor.py"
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
