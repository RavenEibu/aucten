"""Claude Code adapter: maps a prompt to the argv of a non-interactive, tool-less `claude -p` run.

Host-specific on purpose. The generic core never names a provider. The agent runs with no tools,
no user/project settings (so no user hooks are loaded) and no slash commands. The prompt is the
first positional argument (a variadic flag placed before it would swallow it).
"""
import os

NAME = "claude_code"
REQUIRED_BINARY = "claude"


def argv(prompt: str) -> list[str]:
    return ["claude", "-p", prompt, "--model", os.environ.get("GENX_MODEL", "haiku"), "--tools", "",
            "--setting-sources", "", "--disable-slash-commands", "--no-session-persistence"]
