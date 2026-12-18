"""End-to-end tests for the single-file wayslate.pyz zipapp."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_zipapp  # noqa: E402


class ZipappTests(unittest.TestCase):
    def test_zipapp_runs_isolated_outside_repo(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            pyz = build_zipapp.build_zipapp(base / "wayslate.pyz")
            self.assertTrue(pyz.is_file())
            self.assertLess(pyz.stat().st_size, 2_000_000, "zipapp should remain compact (<2 MB)")

            # Run from an isolated temp directory with clean environment (no repo on PYTHONPATH)
            env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "WAYSLATE_KIT")}
            env["WAYSLATE_HOME"] = str(base / "home")
            env["XDG_CACHE_HOME"] = str(base / "cache")

            ver = subprocess.run(
                [sys.executable, str(pyz), "--version"],
                cwd=base,
                env=env,
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("wayslate", ver.stdout)
            index = next((base / "cache/wayslate-zipapp").glob("kit-*/SKILLS_INDEX.md"))
            index.unlink()
            invalid = base / "invalid"
            invalid.mkdir()
            (invalid / "CONTEXT.toml").write_text("invalid toml", encoding="utf-8")
            result = subprocess.run([sys.executable, str(pyz), "check", str(invalid), "--json"],
                                    cwd=base, env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertEqual(len(json.loads(result.stdout)["checks"]), 3)
            self.assertTrue(index.is_file())

            rep = subprocess.run(
                [sys.executable, str(pyz), "replay"],
                cwd=base,
                env=env,
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("OK: 8/8 replay cases passed", rep.stdout)

            proj = base / "demo-app"
            proj.mkdir()
            started = subprocess.run(
                [
                    sys.executable,
                    str(pyz),
                    "start",
                    str(proj),
                    "--name",
                    "Demo App",
                    "--owner",
                    "Sam",
                    "--language",
                    "auto",
                    "--mode",
                    "solo",
                    "--yes",
                    "--no-sync",
                ],
                cwd=base,
                env=env,
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("WAYSLATE_CHECK=PASS", started.stdout)

            doc = subprocess.run(
                [sys.executable, str(pyz), "doctor", str(proj)],
                cwd=base,
                env=env,
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("0 findings", doc.stdout)

            # Verify MCP stdio also works directly from the single-file zipapp
            mcp_req = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list"}) + "\n"
            mcp = subprocess.run(
                [sys.executable, str(pyz), "mcp"],
                cwd=base,
                env=env,
                input=mcp_req,
                capture_output=True,
                text=True,
                check=True,
            )
            resp = json.loads(mcp.stdout.strip())
            tool_names = {t["name"] for t in resp["result"]["tools"]}
            self.assertIn("wayslate_ask", tool_names)
            self.assertIn("wayslate_replay", tool_names)


if __name__ == "__main__":
    unittest.main()
