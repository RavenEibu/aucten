#!/usr/bin/env python3
"""Manifest-first framework topology/work mapper.

The mapper deliberately does not crawl arbitrary filesystem roots. It reads one
explicit deployment manifest and only the resources that manifest/state directly
references. The normalized output is the controller-facing boundary shared by
single-seat and multi-seat deployments.

Real private multi-seat state is resolved only through an explicitly supplied
authorized active-seat adapter. The generic mapper never enumerates or opens
inactive private seat state.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Callable

from jsonschema import Draft202012Validator, FormatChecker

DEFAULT_DEPLOYMENT = "framework/deployment.json"
DEPLOYMENT_SCHEMA = "framework/contracts/deployment.schema.json"
SEAT_SCHEMA = "framework/contracts/seat-context.schema.json"
WORK_SCHEMA = "framework/contracts/work-context.schema.json"

SeatStateLoader = Callable[[dict[str, Any]], dict[str, Any]]


class MapError(RuntimeError):
    pass


def read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise MapError(f"cannot read JSON {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise MapError(f"JSON root must be an object: {path}")
    return value


def validator(root: Path, relative_schema: str) -> Draft202012Validator:
    schema = read_json(safe_local_ref(root, relative_schema, must_exist=True))
    return Draft202012Validator(schema, format_checker=FormatChecker())


def validate(instance: dict[str, Any], checker: Draft202012Validator, label: str) -> None:
    errors = sorted(checker.iter_errors(instance), key=lambda error: list(error.absolute_path))
    if errors:
        details = "; ".join(
            f"{'.'.join(str(p) for p in error.absolute_path) or '<root>'}: {error.message}"
            for error in errors[:8]
        )
        raise MapError(f"{label} validation failed: {details}")


def safe_local_ref(root: Path, ref: str, *, must_exist: bool) -> Path:
    """Resolve one declared repository-local reference without path escape."""
    candidate = Path(ref)
    if candidate.is_absolute():
        raise MapError(f"absolute local reference is not allowed by this mapper: {ref}")
    resolved = (root / candidate).resolve()
    try:
        resolved.relative_to(root)
    except ValueError as exc:
        raise MapError(f"reference escapes deployment root: {ref}") from exc
    if must_exist and not resolved.exists():
        raise MapError(f"declared reference does not exist: {ref}")
    return resolved


def unique_ids(items: list[dict[str, Any]], key: str, label: str) -> None:
    seen: set[str] = set()
    for item in items:
        value = item.get(key)
        if not isinstance(value, str):
            continue
        if value in seen:
            raise MapError(f"duplicate {label} id: {value}")
        seen.add(value)


def resolve_active_seat_state(
    root: Path,
    deployment: dict[str, Any],
    active_meta: dict[str, Any],
    repositories: list[dict[str, Any]],
    seat_state_loader: SeatStateLoader | None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Resolve exactly one active seat state without reading other private seats."""
    repository_by_id = {item["repository_id"]: item for item in repositories}
    repository_id = active_meta.get("state_repository_id")
    access = active_meta.get("state_access", "LOCAL_DECLARED")

    if deployment["mode"] == "MULTI_SEAT" and not repository_id:
        raise MapError("multi-seat active seat must declare state_repository_id")
    if repository_id is not None:
        repository = repository_by_id.get(repository_id)
        if repository is None:
            raise MapError(f"active seat references unknown state repository: {repository_id}")
        if repository["role"] != "SEAT_CONTEXT":
            raise MapError(f"active seat state repository is not SEAT_CONTEXT: {repository_id}")

    if access == "LOCAL_DECLARED":
        state_path = safe_local_ref(root, active_meta["state_ref"], must_exist=True)
        state = read_json(state_path)
        source = {
            "access": "LOCAL_DECLARED",
            "repository_id": repository_id,
            "state_ref": active_meta["state_ref"],
        }
        return state, source

    if access != "AUTHORIZED_ADAPTER":
        raise MapError(f"unsupported active-seat state access mode: {access}")
    if seat_state_loader is None:
        raise MapError(
            "AUTHORIZED_ACTIVE_SEAT_ADAPTER_REQUIRED: active private seat state cannot be "
            "resolved by the generic mapper without an authorized adapter"
        )

    # The adapter receives only the already-selected active seat metadata. The
    # generic mapper never invokes it for inactive seats.
    try:
        state = seat_state_loader(dict(active_meta))
    except Exception as exc:  # Adapter internals may be provider-specific.
        raise MapError("authorized active-seat adapter failed") from exc
    if not isinstance(state, dict):
        raise MapError("authorized active-seat adapter must return a SeatContext object")
    source = {
        "access": "AUTHORIZED_ADAPTER",
        "repository_id": repository_id,
        "state_ref": active_meta["state_ref"],
    }
    return state, source


def map_workspace(
    root: Path,
    deployment_ref: str = DEFAULT_DEPLOYMENT,
    *,
    seat_state_loader: SeatStateLoader | None = None,
) -> dict[str, Any]:
    root = root.resolve()
    deployment_path = safe_local_ref(root, deployment_ref, must_exist=True)
    deployment = read_json(deployment_path)
    validate(deployment, validator(root, DEPLOYMENT_SCHEMA), "deployment")

    repositories = deployment["repositories"]
    seats = deployment["seats"]
    shared = deployment["shared_contexts"]
    unique_ids(repositories, "repository_id", "repository")
    unique_ids(seats, "seat_id", "seat")
    unique_ids(shared, "context_id", "shared context")

    repo_ids = {item["repository_id"] for item in repositories}
    for item in shared:
        if item["repository_id"] not in repo_ids:
            raise MapError(
                f"shared context {item['context_id']} references unknown repository "
                f"{item['repository_id']}"
            )

    registry_path = safe_local_ref(root, deployment["context_registry"], must_exist=True)
    framework_root = safe_local_ref(root, deployment["framework_root"], must_exist=True)
    if not framework_root.is_dir():
        raise MapError("framework_root must resolve to a directory")

    active_id = deployment["active_seat_id"]
    active_matches = [seat for seat in seats if seat["seat_id"] == active_id]
    if len(active_matches) != 1:
        raise MapError(f"active_seat_id must resolve exactly once: {active_id}")
    active_meta = active_matches[0]
    if active_meta["status"] != "ACTIVE":
        raise MapError(f"active seat is not ACTIVE: {active_id}")

    seat_state, seat_source = resolve_active_seat_state(
        root,
        deployment,
        active_meta,
        repositories,
        seat_state_loader,
    )
    validate(seat_state, validator(root, SEAT_SCHEMA), "active seat context")
    if seat_state["deployment_id"] != deployment["deployment_id"]:
        raise MapError("seat context deployment_id does not match deployment manifest")
    if seat_state["seat_id"] != active_id:
        raise MapError("seat context seat_id does not match active seat")

    work_validator = validator(root, WORK_SCHEMA)
    normalized_topics: list[dict[str, Any]] = []
    seen_topic_ids: set[str] = set()
    for topic in seat_state["active_topics"]:
        topic_id = topic["topic_id"]
        if topic_id in seen_topic_ids:
            raise MapError(f"duplicate active topic id: {topic_id}")
        seen_topic_ids.add(topic_id)
        work_path = safe_local_ref(root, topic["work_context_ref"], must_exist=True)
        work_context = read_json(work_path)
        validate(work_context, work_validator, f"work context {topic_id}")
        if work_context["project"] != topic["project"]:
            raise MapError(f"topic {topic_id} project does not match WorkContext")
        if work_context["task"] != topic["task"]:
            raise MapError(f"topic {topic_id} task does not match WorkContext")
        normalized_topics.append({
            "topic": topic,
            "work_context": work_context,
        })

    return {
        "version": 1,
        "status": "RESOLVED",
        "deployment_map": {
            "deployment_id": deployment["deployment_id"],
            "mode": deployment["mode"],
            "manifest": deployment_ref,
            "context_registry": str(registry_path.relative_to(root)),
            "framework_root": str(framework_root.relative_to(root)),
            "active_seat_id": active_id,
            "active_seat_state_resolution": seat_source,
            "repositories": repositories,
            "seats": seats,
            "shared_contexts": shared,
            "migration": deployment["migration"],
        },
        "work_map": {
            "seat_id": active_id,
            "state_version": seat_state["state_version"],
            "updated_at": seat_state["updated_at"],
            "active_topics": normalized_topics,
            "recent_material_changes": seat_state["recent_material_changes"],
            "environment_refs": seat_state["environment_refs"],
            "capability_refs": seat_state["capability_refs"],
            "promotion_candidate_refs": seat_state["promotion_candidate_refs"],
            "next_action": seat_state["next_action"],
        },
    }


def print_human(result: dict[str, Any]) -> None:
    deployment = result["deployment_map"]
    work = result["work_map"]
    print("WORKSPACE_MAP=RESOLVED")
    print(f"DEPLOYMENT_ID={deployment['deployment_id']}")
    print(f"MODE={deployment['mode']}")
    print(f"ACTIVE_SEAT={deployment['active_seat_id']}")
    print(f"SEAT_STATE_ACCESS={deployment['active_seat_state_resolution']['access']}")
    print(f"STATE_VERSION={work['state_version']}")
    print(f"ACTIVE_TOPICS={len(work['active_topics'])}")
    print(f"NEXT_ACTION={work['next_action']}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--deployment", default=DEFAULT_DEPLOYMENT)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    try:
        result = map_workspace(args.root, args.deployment)
    except MapError as exc:
        if args.json:
            print(json.dumps({"status": "FAIL", "error": str(exc)}, indent=2))
        else:
            print("WORKSPACE_MAP=FAIL")
            print(f"ERROR: {exc}")
        return 1

    if args.check:
        if args.json:
            print(json.dumps({"status": "PASS"}, indent=2))
        else:
            print("WORKSPACE_MAP=PASS")
        return 0

    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print_human(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
