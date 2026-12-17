#!/usr/bin/env python3
"""Pure uint64 context epoch codec and transition verifier (candidate #33).

No store access, writes, allocation, identity grants or commit operations.
An authoritative reducer must determine material change and commit atomically.
"""
from __future__ import annotations

import argparse
import json
import re
from typing import Any

UINT64_MAX = (1 << 64) - 1
_HEX = re.compile(r"0[xX][0-9a-fA-F]{1,16}\Z", re.ASCII)


class EpochError(ValueError):
    """Fail-closed malformed, inconsistent or exhausted epoch."""


def _uint64(value: Any) -> int:
    if type(value) is not int or not 0 <= value <= UINT64_MAX:
        raise EpochError("epoch must be an unsigned 64-bit integer")
    return value


def parse_epoch(value: str) -> int:
    """Accept explicit 0x-prefixed hex (canonical or compact), no coercion."""
    if not isinstance(value, str) or not _HEX.fullmatch(value):
        raise EpochError("epoch must be 0x-prefixed hexadecimal with 1..16 digits")
    return _uint64(int(value[2:], 16))


def format_epoch(value: int, *, compact: bool = False) -> str:
    number = _uint64(value)
    return f"0x{number:X}" if compact else f"0x{number:016X}"


def epoch_from_state_version(value: int) -> str:
    """Migration view only; do not persist a second independent counter."""
    return format_epoch(_uint64(value))


def verify_state_version_alias(epoch: str, state_version: int) -> None:
    if parse_epoch(epoch) != _uint64(state_version):
        raise EpochError("EPOCH_ALIAS_MISMATCH")


def check_base(*, base_epoch: str, current_epoch: str) -> None:
    if parse_epoch(base_epoch) != parse_epoch(current_epoch):
        raise EpochError("STALE_BASE")


def verify_transition(*, base_epoch: str, result_epoch: str, changed: bool) -> None:
    """Verify one logical committed change (+1), or a true NOOP (+0).

    Caller establishes authoritative change/materiality and atomic durability.
    This verifier cannot grant commit success or prove concurrent serialization.
    """
    if type(changed) is not bool:
        raise EpochError("changed must be boolean")
    before = parse_epoch(base_epoch)
    after = parse_epoch(result_epoch)
    if changed and before == UINT64_MAX:
        raise EpochError("EPOCH_EXHAUSTED")
    expected = before + (1 if changed else 0)
    if after != expected:
        raise EpochError("INVALID_EPOCH_TRANSITION")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_subparsers(dest="action", required=True)
    inspect = action.add_parser("inspect", help="render an epoch without modifying state")
    inspect.add_argument("epoch")
    check = action.add_parser("check-base", help="compare a proposed base to current epoch")
    check.add_argument("--base", required=True)
    check.add_argument("--current", required=True)
    verify = action.add_parser("verify", help="verify a proposed transition")
    verify.add_argument("--base", required=True)
    verify.add_argument("--result", required=True)
    mode = verify.add_mutually_exclusive_group(required=True)
    mode.add_argument("--changed", action="store_true")
    mode.add_argument("--noop", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.action == "inspect":
            value = parse_epoch(args.epoch)
            result = {
                "status": "OK",
                "epoch": format_epoch(value),
                "display": format_epoch(value, compact=True),
                "decimal": str(value),
            }
        elif args.action == "check-base":
            check_base(base_epoch=args.base, current_epoch=args.current)
            result = {"status": "BASE_MATCH", "epoch": format_epoch(parse_epoch(args.current))}
        else:
            verify_transition(base_epoch=args.base, result_epoch=args.result, changed=args.changed)
            result = {"status": "VALID_TRANSITION", "result_epoch": format_epoch(parse_epoch(args.result))}
    except EpochError as exc:
        print(json.dumps({"status": "FAIL", "error": str(exc)}))
        return 2
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
