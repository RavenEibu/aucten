"""Codex adapter: maps a prompt to the argv of a non-interactive, tool-less `codex exec` run.

Host-specific on purpose. The generic core never names a provider. Codex has no `--tools ""` flag, so
tool-lessness is enforced by disabling every tool-bearing feature, skipping user config/rules (no user hooks),
a read-only sandbox and an ephemeral session. The prompt is the last positional argument.
"""
import os

NAME = "codex"
REQUIRED_BINARY = "codex"

# Features that give the agent tools or external reach; each is switched off for the run.
DISABLED_FEATURES = ("shell_tool", "unified_exec", "hooks", "plugins", "apps", "browser_use",
                     "computer_use", "image_generation", "view_image")


def argv(prompt: str) -> list[str]:
    args = ["codex", "exec", "--sandbox", "read-only", "--ephemeral", "--ignore-user-config",
            "--ignore-rules", "--skip-git-repo-check", "-c", 'web_search="disabled"']
    for feature in DISABLED_FEATURES:
        args += ["--disable", feature]
    model = os.environ.get("GENX_MODEL")
    if model:
        args += ["-m", model]
    return args + [prompt]
