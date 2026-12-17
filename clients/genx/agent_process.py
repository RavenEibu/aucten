"""Bounded POSIX agent subprocess, with no live stdout/stderr forwarding.

This is *not* a sandbox or permission gateway. A trusted host owns the argv, env,
working directory and authorization. Never pass shell=True or model-supplied argv.
"""
from __future__ import annotations

import os
import selectors
import signal
import subprocess
import time
from typing import Mapping, Sequence


class AgentProcessError(RuntimeError):
    """Stable error code only; child stdout/stderr never enter the exception."""


def run_agent_process(
    argv: Sequence[str],
    *,
    timeout_seconds: float = 120,
    max_output_bytes: int = 2_097_152,
    cwd: str | None = None,
    env: Mapping[str, str] | None = None,
) -> str:
    """Return captured stdout only after a successful child exit.

    stdout and stderr are both drained under a combined byte cap. stdin is
    disconnected; the child runs in a new session with no controlling terminal.
    Failure, timeout, oversized output, malformed UTF-8 or unsupported host
    yields a fixed error code rather than child output.

    Cannot stop a process with arbitrary independent write permissions from
    leaking through some other channel; this is a *host-integration primitive*.
    """
    if os.name != "posix":
        raise AgentProcessError("AGENT_HOST_NOT_QUALIFIED")
    if (not isinstance(argv, (list, tuple)) or not argv
            or not isinstance(argv[0], str) or not argv[0]
            or any(not isinstance(v, str) or "\x00" in v for v in argv)):
        raise AgentProcessError("INVALID_TRUSTED_ARGV")
    if (type(timeout_seconds) not in (int, float)
            or not 0 < timeout_seconds <= 3600):
        raise AgentProcessError("INVALID_TIMEOUT")
    if (type(max_output_bytes) is not int or not 0 < max_output_bytes <= 8_388_608):
        raise AgentProcessError("INVALID_OUTPUT_LIMIT")
    if cwd is not None and (not isinstance(cwd, str) or not os.path.isabs(cwd)):
        raise AgentProcessError("INVALID_WORKDIR")
    if env is not None and (not isinstance(env, Mapping)
                            or any(not isinstance(k, str) or not isinstance(v, str)
                                   or "\x00" in k or "\x00" in v for k, v in env.items())):
        raise AgentProcessError("INVALID_HOST_ENV")

    proc = None
    sink = {1: bytearray(), 2: bytearray()}
    total = 0
    try:
        proc = subprocess.Popen(
            list(argv), stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            cwd=cwd, env=dict(env) if env is not None else None,
            shell=False, start_new_session=True, close_fds=True,
        )
        deadline = time.monotonic() + timeout_seconds
        with selectors.DefaultSelector() as poller:
            for pipe, fd_key in ((proc.stdout, 1), (proc.stderr, 2)):
                poller.register(pipe, selectors.EVENT_READ, fd_key)
            while poller.get_map():
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise AgentProcessError("AGENT_TIMEOUT")
                for key, _ in poller.select(min(remaining, 0.5)):
                    data = os.read(key.fd, 65536)
                    if not data:
                        poller.unregister(key.fileobj)
                        continue
                    total += len(data)
                    if total > max_output_bytes:
                        raise AgentProcessError("AGENT_OUTPUT_LIMIT")
                    sink[key.data].extend(data)
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise AgentProcessError("AGENT_TIMEOUT")
        if proc.wait(timeout=remaining) != 0:
            raise AgentProcessError("AGENT_FAILED")
        try:
            return sink[1].decode("utf-8", errors="strict")
        except UnicodeDecodeError:
            raise AgentProcessError("AGENT_OUTPUT_ENCODING") from None
    except AgentProcessError:
        raise
    except subprocess.TimeoutExpired:
        raise AgentProcessError("AGENT_TIMEOUT") from None
    except (OSError, subprocess.SubprocessError, ValueError):
        raise AgentProcessError("AGENT_START_OR_IO_FAILED") from None
    finally:
        if proc is not None:
            # Killing the process group covers children that have not detached.
            # It is not a general OS-level sandbox or arbitrary descendant kill.
            if proc.poll() is None:
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                except OSError:
                    try:
                        proc.kill()
                    except OSError:
                        pass
            try:
                proc.wait(timeout=3)
            except (OSError, subprocess.TimeoutExpired):
                pass
            if proc.stdout is not None:
                proc.stdout.close()
            if proc.stderr is not None:
                proc.stderr.close()
