#!/usr/bin/env python3
"""Provider-neutral WorkContext freshness gate.

The evaluator is intentionally pure with respect to external authorities: callers
obtain authorized observations and pass them in. This module performs no network,
repository, runtime or deployment mutation.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


class FreshnessError(ValueError):
    pass


def _result(status: str, classification: str, *, allow: bool, **extra: Any) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "schema": "work-context-freshness-result/v1",
        "status": status,
        "classification": classification,
        "allow": allow,
    }
    payload.update(extra)
    return payload


def _as_unique_strings(value: Any, label: str) -> list[str]:
    if not isinstance(value, list) or not all(isinstance(item, str) and item for item in value):
        raise FreshnessError(f"{label} must be a list of non-empty strings")
    if len(set(value)) != len(value):
        raise FreshnessError(f"{label} contains duplicates")
    return value


def _policy(work_context: dict[str, Any]) -> dict[str, Any] | None:
    policy = work_context.get("freshness_policy")
    if policy is None:
        return None
    if not isinstance(policy, dict):
        raise FreshnessError("freshness_policy must be an object")
    for key in ("required_actions", "dependencies", "reconciliation_targets"):
        if key not in policy:
            raise FreshnessError(f"freshness_policy missing {key}")
    return policy


def _validate_policy(policy: dict[str, Any]) -> tuple[list[str], list[dict[str, Any]], list[dict[str, Any]]]:
    required_actions = _as_unique_strings(policy["required_actions"], "required_actions")
    dependencies = policy["dependencies"]
    targets = policy["reconciliation_targets"]
    if not isinstance(dependencies, list) or not all(isinstance(item, dict) for item in dependencies):
        raise FreshnessError("dependencies must be a list of objects")
    if not isinstance(targets, list) or not all(isinstance(item, dict) for item in targets):
        raise FreshnessError("reconciliation_targets must be a list of objects")

    dep_ids: set[str] = set()
    for dep in dependencies:
        required = {
            "dependency_id",
            "authority",
            "dependency_kind",
            "logical_ref",
            "expected_revision_or_state",
            "comparison",
            "material_actions",
        }
        missing = required - set(dep)
        if missing:
            raise FreshnessError(f"dependency missing fields: {sorted(missing)}")
        dep_id = dep["dependency_id"]
        if not isinstance(dep_id, str) or not dep_id:
            raise FreshnessError("dependency_id must be a non-empty string")
        if dep_id in dep_ids:
            raise FreshnessError(f"duplicate dependency_id: {dep_id}")
        dep_ids.add(dep_id)
        if dep["comparison"] != "EXACT":
            raise FreshnessError(f"unsupported comparison for {dep_id}: {dep['comparison']}")
        for key in ("authority", "dependency_kind", "logical_ref", "expected_revision_or_state"):
            if not isinstance(dep[key], str) or not dep[key]:
                raise FreshnessError(f"{dep_id}.{key} must be a non-empty string")
        _as_unique_strings(dep["material_actions"], f"{dep_id}.material_actions")

    target_ids: set[str] = set()
    for target in targets:
        if set(target) != {"target_id", "material_actions"}:
            raise FreshnessError("reconciliation target must contain only target_id and material_actions")
        target_id = target["target_id"]
        if not isinstance(target_id, str) or not target_id:
            raise FreshnessError("target_id must be a non-empty string")
        if target_id in target_ids:
            raise FreshnessError(f"duplicate target_id: {target_id}")
        target_ids.add(target_id)
        _as_unique_strings(target["material_actions"], f"{target_id}.material_actions")

    return required_actions, dependencies, targets


def _material_dependencies(dependencies: list[dict[str, Any]], action: str) -> list[dict[str, Any]]:
    return [dep for dep in dependencies if action in dep["material_actions"]]


def _material_targets(targets: list[dict[str, Any]], action: str) -> list[str]:
    return [target["target_id"] for target in targets if action in target["material_actions"]]


def _observation_map(observations: Any) -> dict[str, dict[str, Any]]:
    if observations is None:
        return {}
    if not isinstance(observations, list) or not all(isinstance(item, dict) for item in observations):
        raise FreshnessError("observations must be a list of objects")
    result: dict[str, dict[str, Any]] = {}
    for item in observations:
        dep_id = item.get("dependency_id")
        if not isinstance(dep_id, str) or not dep_id:
            raise FreshnessError("observation dependency_id must be a non-empty string")
        if dep_id in result:
            raise FreshnessError(f"duplicate observation for dependency_id: {dep_id}")
        result[dep_id] = item
    return result


def evaluate(
    work_context: dict[str, Any],
    action: str,
    observations: list[dict[str, Any]] | None = None,
    *,
    material_change_observed: bool = False,
    reconciliation: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Evaluate whether one action may proceed from the supplied WorkContext."""
    if not isinstance(work_context, dict):
        raise FreshnessError("work_context must be an object")
    if not isinstance(action, str) or not action:
        raise FreshnessError("action must be a non-empty string")

    policy = _policy(work_context)
    if policy is None:
        return _result(
            "PASS",
            "NO_DECLARED_FRESHNESS_POLICY",
            allow=True,
            action=action,
            adopted=False,
        )

    try:
        required_actions, dependencies, targets = _validate_policy(policy)
    except FreshnessError as exc:
        return _result("BLOCK", "POLICY_INVALID", allow=False, action=action, reason=str(exc))

    if action not in required_actions:
        return _result(
            "PASS",
            "FRESHNESS_NOT_REQUIRED",
            allow=True,
            action=action,
            adopted=True,
        )

    material_deps = _material_dependencies(dependencies, action)
    material_targets = _material_targets(targets, action)
    if not material_deps and not material_targets:
        return _result(
            "BLOCK",
            "POLICY_INVALID",
            allow=False,
            action=action,
            reason="required action has no dependency or reconciliation binding",
        )

    try:
        observed_by_id = _observation_map(observations)
    except FreshnessError as exc:
        return _result("BLOCK", "POLICY_INVALID", allow=False, action=action, reason=str(exc))

    checked: list[str] = []
    for dep in material_deps:
        dep_id = dep["dependency_id"]
        observation = observed_by_id.get(dep_id)
        if observation is None or observation.get("available") is not True:
            return _result(
                "BLOCK",
                "FRESHNESS_UNVERIFIED",
                allow=False,
                action=action,
                dependency_id=dep_id,
                reason="material observation missing or unavailable",
            )
        if observation.get("authority") != dep["authority"]:
            return _result(
                "BLOCK",
                "FRESHNESS_UNVERIFIED",
                allow=False,
                action=action,
                dependency_id=dep_id,
                reason="observation authority does not match declared authority",
            )
        if observation.get("logical_ref") != dep["logical_ref"]:
            return _result(
                "BLOCK",
                "FRESHNESS_UNVERIFIED",
                allow=False,
                action=action,
                dependency_id=dep_id,
                reason="observation logical_ref does not match declared logical_ref",
            )
        observed = observation.get("observed_revision_or_state")
        if not isinstance(observed, str) or not observed:
            return _result(
                "BLOCK",
                "FRESHNESS_UNVERIFIED",
                allow=False,
                action=action,
                dependency_id=dep_id,
                reason="observation value missing",
            )
        if observed != dep["expected_revision_or_state"]:
            return _result(
                "BLOCK",
                "STALE_EXTERNAL_AUTHORITY",
                allow=False,
                action=action,
                dependency_id=dep_id,
                expected_revision_or_state=dep["expected_revision_or_state"],
                observed_revision_or_state=observed,
            )
        checked.append(dep_id)

    if material_change_observed:
        if reconciliation is None:
            return _result(
                "BLOCK",
                "RECONCILIATION_REQUIRED",
                allow=False,
                action=action,
                checked_dependencies=checked,
                required_targets=material_targets,
            )
        if not isinstance(reconciliation, dict):
            return _result(
                "BLOCK",
                "RECONCILIATION_BLOCKED",
                allow=False,
                action=action,
                reason="reconciliation must be an object",
            )
        if reconciliation.get("checkpoint_updated") is not True:
            return _result(
                "BLOCK",
                "RECONCILIATION_BLOCKED",
                allow=False,
                action=action,
                reason="durable checkpoint not updated",
                required_targets=material_targets,
            )
        completed = reconciliation.get("completed_targets", [])
        if not isinstance(completed, list) or not all(isinstance(item, str) for item in completed):
            return _result(
                "BLOCK",
                "RECONCILIATION_BLOCKED",
                allow=False,
                action=action,
                reason="completed_targets must be a list of strings",
            )
        missing_targets = sorted(set(material_targets) - set(completed))
        if missing_targets:
            return _result(
                "BLOCK",
                "RECONCILIATION_BLOCKED",
                allow=False,
                action=action,
                reason="reconciliation targets incomplete",
                missing_targets=missing_targets,
            )

    return _result(
        "PASS",
        "FRESH",
        allow=True,
        action=action,
        adopted=True,
        checked_dependencies=checked,
        required_targets=material_targets,
        reconciliation_verified=bool(material_change_observed),
    )


def _load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise FreshnessError(f"cannot read JSON {path}: {exc}") from exc


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Evaluate WorkContext freshness before a material action")
    parser.add_argument("--work-context", required=True, type=Path)
    parser.add_argument("--action", required=True)
    parser.add_argument("--observations", type=Path)
    parser.add_argument("--material-change-observed", action="store_true")
    parser.add_argument("--reconciliation", type=Path)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        work_context = _load_json(args.work_context)
        observations = _load_json(args.observations) if args.observations else None
        reconciliation = _load_json(args.reconciliation) if args.reconciliation else None
        result = evaluate(
            work_context,
            args.action,
            observations,
            material_change_observed=args.material_change_observed,
            reconciliation=reconciliation,
        )
    except FreshnessError as exc:
        print(json.dumps({"status": "ERROR", "classification": "INVALID_INPUT", "reason": str(exc)}))
        return 2

    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["allow"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
