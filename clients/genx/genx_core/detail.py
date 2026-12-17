"""GX-033: 3-level operator output detail for the genx CLI (stderr status lines only).

  1 / concise   one short line per outcome
  2 / normal    default; the historical messages
  3 / detailed  normal + diagnostic fields (scope, operator, status, reason, receipts, pending)

Precedence: --detail flag > GENX_DETAIL env > $GENX_HOME/config.json {"detail": ...} > normal.
The level only changes how much is explained. EVERY failure kind keeps its marker and the fact that the
answer was withheld at every level (errors are never suppressed), and the level never touches stdout
(the gated model answer is printed by `publish`, independent of detail). Pure module: no genx/Wayslate imports.
"""
from __future__ import annotations

import json
from pathlib import Path

CONCISE, NORMAL, DETAILED = 1, 2, 3
DEFAULT = NORMAL
NAMES = {"1": CONCISE, "concise": CONCISE, "2": NORMAL, "normal": NORMAL, "3": DETAILED, "detailed": DETAILED}
ENV_VAR = "GENX_DETAIL"
CHOICES = sorted(NAMES)


def parse(value) -> int:
    key = str(value).strip().lower()
    if key not in NAMES:
        raise ValueError(f"invalid detail {value!r} (use 1|2|3 or concise|normal|detailed)")
    return NAMES[key]


def read_config(home) -> str | None:
    p = Path(home) / "config.json"
    if not p.is_file():
        return None
    try:
        v = json.loads(p.read_text()).get("detail")
    except (OSError, ValueError, AttributeError) as e:
        raise ValueError(f"unreadable config {p}: {e}")
    return None if v is None else str(v)


def resolve(flag=None, env=None, config=None) -> int:
    """Return the effective level; raises ValueError for any invalid explicit setting (never silently ignored)."""
    for v in (flag, env, config):
        if v not in (None, ""):
            return parse(v)
    return DEFAULT


_MARK = {  # Normal and concise wording for each outcome.
    "ok": None,
    "partial_publication": (
        "[genx] WARNING: the checkpoint was persisted, but publication failed and output may be partial. "
        "Retrying this turn would duplicate its records. Exit code 4.",
        "[genx] WARNING: checkpoint persisted, publication failed (exit 4). Avoid retrying this turn."),
    "revoked_before_publish": (
        "[genx] REVOKED: the work grant was withdrawn before publication. Response WITHHELD. "
        "Any records already committed will be visible when access is restored.",
        "[genx] REVOKED: work grant withdrawn before publication. Response WITHHELD."),
    "revoked_during": (
        "[genx] REVOKED: the work grant was withdrawn during the turn. Response WITHHELD. "
        "No writes were committed after revocation.",
        "[genx] REVOKED: work grant withdrawn during the turn. Response WITHHELD."),
    "conflict": (
        "[genx] CONFLICT: another writer changed the context during the turn. Response WITHHELD. "
        "No writes were committed. Retry the turn.",
        "[genx] CONFLICT: context changed during the turn. Response WITHHELD. Retry the turn."),
    "partial_write": (
        "[genx] PARTIAL WRITE: persisted {done}, pending {pending}. Response WITHHELD. "
        "Correct the grant and run `genx reconcile`.",
        "[genx] PARTIAL WRITE: pending {pending}. Response WITHHELD. Run `genx reconcile`."),
    "blocked": (
        "[genx] BLOCKED ({reason}): response WITHHELD. Possible causes include an unavailable agent "
        "or session, a timeout (GENX_TIMEOUT), a failed CAS or readback, or missing permission. "
        "Details are hidden because they may contain model output.",
        "[genx] BLOCKED ({reason}): response WITHHELD."),
}
FAILURE_KINDS = tuple(k for k, v in _MARK.items() if v)


def message(level: int, kind: str, **f) -> str:
    """Status line for one outcome. `f` keys: reason, done, pending, checkpoint, scope, operator, status, receipts."""
    f = {"reason": "CHECKPOINT_NOT_CONFIRMED", "done": "", "pending": "", **f}
    if kind == "ok":
        label, revs = f.get("checkpoint", "persisted"), f.get("revs", "")
        if level == CONCISE:
            return "[genx] ok"
        line = f"[genx] checkpoint {label}" + (f" ({revs})" if revs else "")
        if level == DETAILED:
            line += f" scope={f.get('scope', '?')} operator={f.get('operator', '?')} status={f.get('status', '?')}"
        return line
    normal, concise = _MARK[kind]
    line = (concise if level == CONCISE else normal).format(**f)
    if level == DETAILED:
        line += (f"\n[genx] detail: kind={kind} status={f.get('status', '?')} reason={f['reason']} "
                 f"scope={f.get('scope', '?')} operator={f.get('operator', '?')} "
                 f"receipts={f.get('receipts', '-') or '-'} pending={f['pending'] or '-'}")
    return line
