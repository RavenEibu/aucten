#!/usr/bin/env python3
"""Apply/recover bounded single-seat DurableDelta events.

Write ordering is intentional:
  validate -> append immutable event -> fsync -> atomically replace current state.

Only SEAT_CONTEXT is implemented here. Other durable scopes require their own
owner/reconciliation gate and fail closed instead of being silently persisted.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import sys
from contextlib import contextmanager
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from jsonschema import Draft202012Validator

DEFAULT_DEPLOYMENT = "framework/deployment.json"
DEPLOYMENT_SCHEMA = "framework/contracts/deployment.schema.json"
SEAT_SCHEMA = "framework/contracts/seat-context.schema.json"
DELTA_SCHEMA = "framework/contracts/durable-delta.schema.json"


class SeatStateError(RuntimeError):
    pass


def canonical_bytes(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def digest(value: Any) -> str:
    return "sha256:" + hashlib.sha256(canonical_bytes(value)).hexdigest()


def read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SeatStateError(f"cannot read JSON {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise SeatStateError(f"JSON root must be an object: {path}")
    return value


def safe_local_ref(root: Path, ref: str, *, must_exist: bool) -> Path:
    candidate = Path(ref)
    if candidate.is_absolute():
        raise SeatStateError(f"absolute reference is not allowed by single-seat reducer: {ref}")
    resolved = (root / candidate).resolve()
    try:
        resolved.relative_to(root)
    except ValueError as exc:
        raise SeatStateError(f"reference escapes deployment root: {ref}") from exc
    if must_exist and not resolved.exists():
        raise SeatStateError(f"declared reference does not exist: {ref}")
    return resolved


def load_validator(root: Path, schema_ref: str) -> Draft202012Validator:
    from jsonschema import Draft202012Validator, FormatChecker

    schema = read_json(safe_local_ref(root, schema_ref, must_exist=True))
    return Draft202012Validator(schema, format_checker=FormatChecker())


def validate(instance: dict[str, Any], checker: Draft202012Validator, label: str) -> None:
    errors = sorted(checker.iter_errors(instance), key=lambda error: list(error.absolute_path))
    if errors:
        details = "; ".join(
            f"{'.'.join(str(p) for p in error.absolute_path) or '<root>'}: {error.message}"
            for error in errors[:8]
        )
        raise SeatStateError(f"{label} validation failed: {details}")


def fsync_dir(path: Path) -> None:
    if os.name == "nt":
        return
    fd = os.open(path, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def atomic_write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(value, indent=2, ensure_ascii=False) + "\n"
    temp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    try:
        with temp.open("w", encoding="utf-8", newline="\n") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp, path)
        fsync_dir(path.parent)
    finally:
        if temp.exists():
            temp.unlink()


def append_event(path: Path, record: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fsync_dir(path.parent.parent)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    fd = os.open(path, flags, 0o600)
    try:
        payload = (json.dumps(record, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
        with os.fdopen(fd, "wb", closefd=False) as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
    finally:
        os.close(fd)
    fsync_dir(path.parent)


def load_runtime(root: Path, deployment_ref: str) -> tuple[dict[str, Any], Path, Path, dict[str, Any]]:
    deployment = read_json(safe_local_ref(root, deployment_ref, must_exist=True))
    validate(deployment, load_validator(root, DEPLOYMENT_SCHEMA), "deployment")
    if deployment["mode"] != "SINGLE_SEAT":
        raise SeatStateError("seat_state.py reference reducer currently supports SINGLE_SEAT only")
    active = deployment["active_seat_id"]
    matches = [seat for seat in deployment["seats"] if seat["seat_id"] == active]
    if len(matches) != 1:
        raise SeatStateError("active seat does not resolve exactly once")
    state_path = safe_local_ref(root, matches[0]["state_ref"], must_exist=True)
    state = read_json(state_path)
    validate(state, load_validator(root, SEAT_SCHEMA), "seat context")
    if state["deployment_id"] != deployment["deployment_id"] or state["seat_id"] != active:
        raise SeatStateError("seat context identity does not match deployment")
    event_dir = event_directory(state_path)
    return deployment, state_path, event_dir, state


def event_directory(state_path: Path) -> Path:
    events = state_path.parent / "events"
    wal = state_path.parent / "wal"
    for directory in (events, wal):
        if directory.is_symlink() or (directory.exists() and not directory.is_dir()):
            raise SeatStateError(f"invalid event directory: {directory}")
    has_events = any(events.glob("*.json"))
    has_wal = any(wal.glob("*.json"))
    if has_events and has_wal:
        raise SeatStateError("both events and wal contain records")
    if has_events:
        return events
    if state_path.parent.name == "seat" or wal.is_dir():
        return wal
    return events


@contextmanager
def state_lock(state_path: Path):
    with state_path.with_name(f".{state_path.name}.lock").open("a+b") as stream:
        if os.name == "nt":
            import msvcrt

            stream.seek(0)
            msvcrt.locking(stream.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl

            fcntl.flock(stream.fileno(), fcntl.LOCK_EX)
        yield


def set_ref(values: list[str], value: str) -> list[str]:
    out = list(values)
    if value not in out:
        out.append(value)
    return out


def remove_ref(values: list[str], value: str) -> list[str]:
    return [item for item in values if item != value]


def apply_operations(state: dict[str, Any], delta: dict[str, Any]) -> dict[str, Any]:
    out = copy.deepcopy(state)
    for operation in delta["operations"]:
        op = operation["op"]
        key = operation["key"]
        value = operation["value"]

        if op == "UPSERT_TOPIC":
            if not isinstance(value, dict):
                raise SeatStateError("UPSERT_TOPIC value must be an object")
            topic_id = value.get("topic_id")
            if not isinstance(topic_id, str) or key != topic_id:
                raise SeatStateError("UPSERT_TOPIC key must equal value.topic_id")
            topics = [topic for topic in out["active_topics"] if topic["topic_id"] != key]
            topics.append(value)
            out["active_topics"] = topics
        elif op == "REMOVE_TOPIC":
            if not isinstance(key, str) or value is not None:
                raise SeatStateError("REMOVE_TOPIC requires string key and null value")
            out["active_topics"] = [topic for topic in out["active_topics"] if topic["topic_id"] != key]
        elif op == "SET_NEXT_ACTION":
            if key is not None or not isinstance(value, str):
                raise SeatStateError("SET_NEXT_ACTION requires null key and string value")
            out["next_action"] = value
        elif op == "ADD_MATERIAL_CHANGE":
            if key is not None or not isinstance(value, str):
                raise SeatStateError("ADD_MATERIAL_CHANGE requires null key and string value")
            changes = out["recent_material_changes"] + [value]
            out["recent_material_changes"] = changes[-16:]
        elif op in {"SET_ENVIRONMENT_REF", "REMOVE_ENVIRONMENT_REF"}:
            if key is not None or not isinstance(value, str):
                raise SeatStateError(f"{op} requires null key and string value")
            out["environment_refs"] = (
                set_ref(out["environment_refs"], value)
                if op == "SET_ENVIRONMENT_REF"
                else remove_ref(out["environment_refs"], value)
            )
        elif op in {"SET_CAPABILITY_REF", "REMOVE_CAPABILITY_REF"}:
            if key is not None or not isinstance(value, str):
                raise SeatStateError(f"{op} requires null key and string value")
            out["capability_refs"] = (
                set_ref(out["capability_refs"], value)
                if op == "SET_CAPABILITY_REF"
                else remove_ref(out["capability_refs"], value)
            )
        elif op in {"ADD_PROMOTION_CANDIDATE_REF", "REMOVE_PROMOTION_CANDIDATE_REF"}:
            if key is not None or not isinstance(value, str):
                raise SeatStateError(f"{op} requires null key and string value")
            out["promotion_candidate_refs"] = (
                set_ref(out["promotion_candidate_refs"], value)
                if op == "ADD_PROMOTION_CANDIDATE_REF"
                else remove_ref(out["promotion_candidate_refs"], value)
            )
        else:  # schema should make this unreachable; keep fail-closed behavior.
            raise SeatStateError(f"unsupported operation: {op}")

    out["updated_at"] = delta["observed_at"]
    out["state_version"] = state["state_version"] + 1
    return out


def event_path(event_dir: Path, new_version: int, event_id: str) -> Path:
    token = hashlib.sha256(event_id.encode("utf-8")).hexdigest()[:16]
    return event_dir / f"{new_version:020d}-{token}.json"


def validate_delta_for_state(
    delta: dict[str, Any],
    deployment: dict[str, Any],
    state: dict[str, Any],
    delta_validator: Draft202012Validator,
) -> None:
    validate(delta, delta_validator, "durable delta")
    if delta["deployment_id"] != deployment["deployment_id"]:
        raise SeatStateError("delta deployment_id does not match deployment")
    if delta["seat_id"] != state["seat_id"]:
        raise SeatStateError("delta seat_id does not match active seat")
    if delta["scope"] != "SEAT_CONTEXT":
        raise SeatStateError(
            f"scope {delta['scope']} requires its owner/reconciliation gate; "
            "single-seat reducer only owns SEAT_CONTEXT"
        )


def recover(root: Path, deployment_ref: str = DEFAULT_DEPLOYMENT) -> dict[str, Any]:
    root = root.resolve()
    _, state_path, _, _ = load_runtime(root, deployment_ref)
    with state_lock(state_path):
        return _recover(root, load_runtime(root, deployment_ref))


def _recover(root, runtime):
    deployment, state_path, event_dir, state = runtime
    if not event_dir.exists():
        return state
    seat_validator = load_validator(root, SEAT_SCHEMA)
    delta_validator = load_validator(root, DELTA_SCHEMA)

    records: list[tuple[int, Path, dict[str, Any]]] = []
    for path in event_dir.iterdir():
        if not path.is_file() or path.suffix != ".json":
            continue
        record = read_json(path)
        version = record.get("new_state_version")
        if type(version) is not int or version < 1:
            raise SeatStateError(f"invalid event record version: {path}")
        records.append((version, path, record))
    records.sort(key=lambda item: (item[0], item[1].name))

    seen_versions: set[int] = set()
    for version, _path, _record in records:
        if version in seen_versions:
            raise SeatStateError(f"multiple immutable events claim state version {version}")
        seen_versions.add(version)

    initial_version = state["state_version"]
    for version, path, record in records:
        if version <= state["state_version"]:
            continue
        if version != state["state_version"] + 1:
            raise SeatStateError(
                f"event gap: current state {state['state_version']} but next event is {version}"
            )
        delta = record.get("delta")
        if not isinstance(delta, dict):
            raise SeatStateError(f"event record has no delta object: {path}")
        validate_delta_for_state(delta, deployment, state, delta_validator)
        if delta["base_state_version"] != state["state_version"]:
            raise SeatStateError(f"event base version mismatch during recovery: {path}")
        if (record.get("record_version") != 1 or record.get("event_id") != delta["event_id"]
                or record.get("base_state_version") != delta["base_state_version"]
                or path != event_path(event_dir, version, delta["event_id"])
                or delta["materiality"] != "MATERIAL"):
            raise SeatStateError(f"invalid event record identity: {path}")
        if record.get("before_hash") != digest(state):
            raise SeatStateError(f"event before_hash mismatch during recovery: {path}")
        projected = apply_operations(state, delta)
        validate(projected, seat_validator, "recovered seat context")
        if record.get("after_hash") != digest(projected):
            raise SeatStateError(f"event after_hash mismatch during recovery: {path}")
        state = projected
    if state["state_version"] != initial_version:
        atomic_write_json(state_path, state)
    return state


def apply_delta(
    root: Path,
    delta: dict[str, Any],
    deployment_ref: str = DEFAULT_DEPLOYMENT,
    *,
    stop_after_event: bool = False,
) -> tuple[str, dict[str, Any]]:
    root = root.resolve()
    _, state_path, _, _ = load_runtime(root, deployment_ref)
    with state_lock(state_path):
        return _apply_delta(root, deployment_ref, delta, stop_after_event=stop_after_event)


def _apply_delta(root, deployment_ref, delta, *, stop_after_event):
    runtime = load_runtime(root, deployment_ref)
    state = _recover(root, runtime)
    deployment, state_path, event_dir, _ = runtime
    delta_validator = load_validator(root, DELTA_SCHEMA)
    seat_validator = load_validator(root, SEAT_SCHEMA)
    validate_delta_for_state(delta, deployment, state, delta_validator)

    if delta["materiality"] == "NOOP":
        if delta["base_state_version"] != state["state_version"]:
            raise SeatStateError(
                f"stale NOOP base version {delta['base_state_version']}; current is {state['state_version']}"
            )
        return "NOOP", state

    if delta["base_state_version"] != state["state_version"]:
        raise SeatStateError(
            f"STALE_WRITE: delta base {delta['base_state_version']} != current {state['state_version']}"
        )

    projected = apply_operations(state, delta)
    validate(projected, seat_validator, "projected seat context")
    new_version = projected["state_version"]
    path = event_path(event_dir, new_version, delta["event_id"])
    record = {
        "record_version": 1,
        "event_id": delta["event_id"],
        "base_state_version": state["state_version"],
        "new_state_version": new_version,
        "before_hash": digest(state),
        "after_hash": digest(projected),
        "delta": delta,
    }

    if path.exists():
        existing = read_json(path)
        if existing != record:
            raise SeatStateError(f"immutable event collision: {path}")
    else:
        append_event(path, record)

    if stop_after_event:
        return "EVENT_COMMITTED", state

    atomic_write_json(state_path, projected)
    return "COMMITTED", projected


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--deployment", default=DEFAULT_DEPLOYMENT)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--delta", type=Path, help="apply one DurableDelta JSON document")
    action.add_argument("--recover", action="store_true", help="replay append-first events not yet materialized")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    try:
        if args.recover:
            state = recover(args.root.resolve(), args.deployment)
            result = {"status": "RECOVERED", "state_version": state["state_version"], "state": state}
        else:
            delta_path = args.delta.expanduser().resolve()
            delta = read_json(delta_path)
            status, state = apply_delta(args.root.resolve(), delta, args.deployment)
            result = {"status": status, "state_version": state["state_version"], "state": state}
    except SeatStateError as exc:
        if args.json:
            print(json.dumps({"status": "FAIL", "error": str(exc)}, indent=2))
        else:
            print("SEAT_STATE=FAIL")
            print(f"ERROR: {exc}")
        return 1

    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"SEAT_STATE={result['status']}")
        print(f"STATE_VERSION={result['state_version']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
