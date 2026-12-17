"""Host-side AuthorizedStore for the genx CLI: a private git repository with atomic CAS.

Identity is the local OS account (uid + name) recorded at `genx init`; the state directory must
be owned by that uid with mode 0700. Authorization is read live from grants.json on every call,
so `genx grant seat off` takes effect immediately. The accepted baseline is never writable.
This is single-user local trust: it does not authenticate a second operator or a remote caller.
"""
from __future__ import annotations

import contextlib
import fcntl
import json
import os
import pwd
import re
import stat
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ZERO = "0" * 40
SCOPE_RE = re.compile(r"sandbox-[a-z0-9][a-z0-9-]{0,39}\Z")  # sandbox scopes only; never real task ids


class HostError(RuntimeError):
    """Stable code only."""


def current_operator() -> tuple[str, int]:
    uid = os.geteuid()
    return pwd.getpwuid(uid).pw_name, uid


def verify_home(home: Path) -> None:
    if home.is_symlink() or not home.is_dir():
        raise HostError("HOME_MISSING_OR_SYMLINK")
    st = home.stat()
    if st.st_uid != os.geteuid() or stat.S_IMODE(st.st_mode) & 0o077:
        raise HostError("HOME_NOT_PRIVATE_0700_OWNED_BY_CALLER")


def load_grants(home: Path) -> dict:
    try:
        data = json.loads((home / "grants.json").read_text())
    except (OSError, ValueError):
        raise HostError("GRANTS_MISSING_RUN_GENX_INIT") from None
    name, uid = current_operator()
    if data.get("operator") != name or data.get("uid") != uid:
        raise HostError("OPERATOR_IDENTITY_MISMATCH")
    return data


def save_grants(home: Path, data: dict) -> None:
    tmp = home / f"grants.json.tmp.{os.getpid()}"
    tmp.write_text(json.dumps(data, sort_keys=True, indent=1))
    os.chmod(tmp, 0o600)
    os.replace(tmp, home / "grants.json")  # atomic: readers see the old or the new file, never a mix


def work_enabled(grants: dict) -> bool:
    """`work` is absent in 0.1.0 state files; absent means granted (backward compatible)."""
    return bool(grants.get("work", True))


@contextlib.contextmanager
def _flock(path: Path, mode: int, timeout: float | None = None):
    """Advisory lock on a private file in the state directory. timeout=None blocks; else raises HostError."""
    fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o600)
    try:
        deadline = None if timeout is None else time.monotonic() + timeout
        while True:
            try:
                fcntl.flock(fd, mode | (0 if timeout is None else fcntl.LOCK_NB))
                break
            except BlockingIOError:
                if time.monotonic() >= deadline:
                    raise HostError("LOCK_TIMEOUT") from None
                time.sleep(0.02)
        yield
    finally:
        os.close(fd)  # closing releases the lock


def op_guard(home: Path):
    """Shared lock held by every critical section that commits a write or shows an answer."""
    return _flock(home / "ops.lock", fcntl.LOCK_SH)


def set_grant(home: Path, key: str, value: bool, drain_seconds: float = 10.0) -> dict:
    """Atomically change one grant. Turning a grant OFF also drains in-flight critical sections.

    Order matters: (1) publish the new grants (every later check sees them), (2) wait for sections
    that started before to finish. When this returns drained=True, nothing can commit or publish
    under the revoked grant any more. Only the enrolled local identity can call this (load_grants).
    """
    verify_home(home)
    with _flock(home / "grants.lock", fcntl.LOCK_EX, timeout=10):
        data = load_grants(home)
        data[key] = bool(value)
        data[f"{key}_changed_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        save_grants(home, data)
    drained = True
    if not value:
        try:
            with _flock(home / "ops.lock", fcntl.LOCK_EX, timeout=drain_seconds):
                pass
        except HostError:
            drained = False
    return {"grants": data, "drained": drained}


def permissions_summary(home: Path) -> dict:
    """Safe view: identity, scopes and flags only; never reads the store or any ledger content."""
    verify_home(home)
    g = load_grants(home)
    return {"operator": g["operator"], "uid": g["uid"], "scopes": g["scopes"], "work": work_enabled(g),
            "seat": bool(g.get("seat")), "work_changed_at": g.get("work_changed_at"),
            "seat_changed_at": g.get("seat_changed_at")}


class HostStore:
    def __init__(self, home: Path, rc):
        self.home, self.rc = home, rc
        verify_home(home)
        self.repo = home / "store.git"
        self.operator, _ = current_operator()

    # -- resources ------------------------------------------------------------------------
    def resources(self, scope: str):
        rc = self.rc
        return (rc.Resource("work", scope, "accepted"), rc.Resource("work", scope, "working"),
                rc.Resource("seat", self.operator, "private"))

    def _git(self, *args, data=None, check=True):
        return subprocess.run(["git", "-C", str(self.repo), *args], input=data, capture_output=True, check=check)

    def _ref(self, r):
        return f"refs/genx/{r.authority}/{r.scope}/{r.key}"

    def _head(self, r):
        p = self._git("rev-parse", "--verify", "-q", self._ref(r), check=False)
        return p.stdout.decode().strip() if p.returncode == 0 else ZERO

    def _commit(self, content: bytes, parent: str, message: str) -> str:
        blob = self._git("hash-object", "-w", "--stdin", data=content).stdout.decode().strip()
        tree = self._git("mktree", data=f"100644 blob {blob}\tcontent\n".encode()).stdout.decode().strip()
        args = ["-c", "user.name=genx", "-c", "user.email=genx@localhost", "commit-tree", tree, "-m", message]
        if parent != ZERO:
            args += ["-p", parent]
        return self._git(*args).stdout.decode().strip()

    def init_repo(self, scope: str, seat_resource) -> None:
        subprocess.run(["git", "init", "-q", "--bare", str(self.repo)], check=True)
        acc, wrk, seat = self.resources(scope)
        for r, c in ((acc, b"accepted-baseline"), (wrk, b'{"v":1,"entries":[]}'), (seat, b'{"v":1,"preferences":[]}')):
            self._git("update-ref", self._ref(r), self._commit(c, ZERO, "seed"))

    # -- AuthorizedStore protocol ---------------------------------------------------------
    def authenticate(self, binding) -> bool:
        try:
            grants = load_grants(self.home)
        except HostError:
            return False
        acc, wrk, seat = self.resources(binding.accepted.scope)
        return (binding.operator == self.operator and binding.accepted.scope in grants["scopes"]
                and work_enabled(grants) and binding.accepted == acc and binding.working == wrk and binding.seat in (None, seat))

    def _require_work(self, r) -> None:
        """Work-scope data is unreadable while `work` is revoked, for every process, at every call."""
        if r.authority == "work" and not work_enabled(load_grants(self.home)):
            raise HostError("WORK_SCOPE_REVOKED")

    def read(self, r):
        self._require_work(r)
        head = self._head(r)
        if head == ZERO:
            raise HostError("RESOURCE_MISSING")
        return self.rc.Snapshot(r, head, self._git("cat-file", "blob", f"{head}:content").stdout)

    def authorize(self, r, operator, operation_id) -> bool:
        try:
            grants = load_grants(self.home)
        except HostError:
            return False
        if operator != self.operator or r.key == "accepted":  # accepted baseline is never writable
            return False
        if r.authority == "work":
            return r.key == "working" and r.scope in grants["scopes"] and work_enabled(grants)
        return r.authority == "seat" and r.scope == self.operator and bool(grants.get("seat"))

    def write_cas(self, snap, content, operation_id, operator) -> str:
        commit = self._commit(content, snap.revision, f"checkpoint {operation_id}")
        # Authorization is re-checked INSIDE the critical section that moves the ref: a revocation
        # either lands before (this write is refused) or waits for this section to end (it drains).
        with op_guard(self.home):
            if not self.authorize(snap.resource, operator, operation_id):
                raise HostError("AUTHORIZATION_LOST")
            self._git("update-ref", self._ref(snap.resource), commit, snap.revision)  # atomic CAS
        return commit

    def read_at(self, r, revision) -> bytes:
        self._require_work(r)
        return self._git("cat-file", "blob", f"{revision}:content").stdout

    def is_ancestor(self, r, revision) -> bool:
        self._require_work(r)
        return self._git("merge-base", "--is-ancestor", revision, self._ref(r), check=False).returncode == 0
