#!/usr/bin/env python3
"""Framework deployment setup and topology-transition planner.

This development slice fully initializes SINGLE_SEAT. MULTI_SEAT is recognized as
an intentional topology but creation/cutover fails closed until the generic
multi-seat adapter is validated by the operational proving ground.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

TOOLS = Path(__file__).resolve().parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import workspace_mapper  # noqa: E402


class SetupError(RuntimeError):
    pass


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def write_new_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        raise SetupError(f"refusing to overwrite existing deployment state: {path}")
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def validate_with(root: Path, schema_ref: str, value: dict[str, Any], label: str) -> None:
    schema_path = root / schema_ref
    if not schema_path.is_file():
        raise SetupError(f"framework contract missing: {schema_ref}")
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    errors = sorted(
        Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(value),
        key=lambda error: list(error.absolute_path),
    )
    if errors:
        details = "; ".join(error.message for error in errors[:8])
        raise SetupError(f"{label} validation failed: {details}")


def init_single(root: Path, deployment_id: str, seat_id: str, registry_ref: str) -> dict[str, Any]:
    root = root.resolve()
    registry = root / registry_ref
    if not registry.is_file():
        raise SetupError(f"context registry does not exist: {registry_ref}")
    framework = root / "framework"
    if not framework.is_dir():
        raise SetupError("framework/ is not installed in target root")

    deployment = {
        "version": 1,
        "deployment_id": deployment_id,
        "mode": "SINGLE_SEAT",
        "context_registry": registry_ref,
        "framework_root": "framework",
        "active_seat_id": seat_id,
        "repositories": [
            {
                "repository_id": "framework-local",
                "role": "FRAMEWORK_RUNTIME",
                "location": ".",
                "authority": True,
            },
            {
                "repository_id": "seat-local",
                "role": "SEAT_CONTEXT",
                "location": "framework/state",
                "authority": True,
            },
        ],
        "seats": [
            {
                "seat_id": seat_id,
                "state_ref": "framework/state/seat-context.json",
                "private": True,
                "status": "ACTIVE",
            }
        ],
        "shared_contexts": [],
        "migration": {
            "single_to_multi": "FIRST_CLASS",
            "multi_to_single": "CONTROLLED_COLLAPSE",
            "stable_seat_identity": True,
        },
    }
    seat = {
        "version": 1,
        "deployment_id": deployment_id,
        "seat_id": seat_id,
        "state_version": 0,
        "updated_at": now_iso(),
        "active_topics": [],
        "recent_material_changes": [
            "Single-seat deployment initialized; no active WorkContext is bound yet."
        ],
        "environment_refs": [],
        "capability_refs": [],
        "promotion_candidate_refs": [],
        "next_action": "Bind the first active WorkContext through a material seat-state transition.",
    }
    validate_with(root, "framework/contracts/deployment.schema.json", deployment, "deployment")
    validate_with(root, "framework/contracts/seat-context.schema.json", seat, "seat context")

    # Create state first and manifest last. Until the manifest exists the new
    # deployment is not discoverable as initialized.
    state_path = root / "framework/state/seat-context.json"
    manifest_path = root / "framework/deployment.json"
    write_new_json(state_path, seat)
    try:
        write_new_json(manifest_path, deployment)
    except Exception:
        state_path.unlink(missing_ok=True)
        raise
    return {
        "status": "INITIALIZED",
        "mode": "SINGLE_SEAT",
        "deployment_id": deployment_id,
        "active_seat_id": seat_id,
        "manifest": "framework/deployment.json",
        "state_ref": "framework/state/seat-context.json",
    }


def plan_single_to_multi(root: Path, deployment_ref: str) -> dict[str, Any]:
    mapped = workspace_mapper.map_workspace(root, deployment_ref)
    deployment = mapped["deployment_map"]
    work = mapped["work_map"]
    if deployment["mode"] != "SINGLE_SEAT":
        raise SetupError("single-to-multi plan requires a SINGLE_SEAT source deployment")
    seat_id = deployment["active_seat_id"]
    return {
        "status": "PLAN_READY",
        "transition": "SINGLE_SEAT_TO_MULTI_SEAT",
        "source_deployment_id": deployment["deployment_id"],
        "stable_seat_id": seat_id,
        "source_state_version": work["state_version"],
        "classification": [
            {
                "source": "active seat context",
                "target": "private seat context",
                "rule": "preserve evolving work position and stable seat identity",
            },
            {
                "source": "accepted reusable project/domain context",
                "target": "shared context",
                "rule": "promote/copy only through the target domain authority and governance",
            },
            {
                "source": "private environment/capability references",
                "target": "private seat environment",
                "rule": "never copy secrets into shared context",
            },
            {
                "source": "unvalidated reusable learning",
                "target": "promotion candidate",
                "rule": "do not auto-promote during migration",
            },
        ],
        "cutover_gates": [
            "target multi-seat deployment manifest validates",
            "stable seat identity preserved",
            "active WorkContext resolves from the migrated seat",
            "private cross-seat isolation validated",
            "shared authority is unambiguous",
            "forced fresh-controller resume succeeds without transcript",
            "source deployment remains authoritative until all gates pass",
        ],
        "acceptance": {
            "context_loss": 0,
            "secret_leakage": 0,
            "authority_ambiguity": 0,
            "private_cross_seat_leakage": 0,
            "human_reconstruction": 0,
        },
        "cutover_status": "NOT_IMPLEMENTED_GENERICALLY",
        "next_owner": "multi-seat deployment adapter validated by an operational proving ground",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    sub = parser.add_subparsers(dest="command", required=True)

    init = sub.add_parser("init")
    init.add_argument("--mode", choices=["single", "multi"], required=True)
    init.add_argument("--deployment-id", default="default")
    init.add_argument("--seat-id", default="primary")
    init.add_argument("--context-registry", default="CONTEXT.toml")

    inspect = sub.add_parser("inspect")
    inspect.add_argument("--deployment", default="framework/deployment.json")

    migrate = sub.add_parser("migrate")
    migrate.add_argument("--to", choices=["single", "multi"], required=True)
    migrate.add_argument("--deployment", default="framework/deployment.json")
    migrate.add_argument("--plan-only", action="store_true")

    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()

    try:
        if args.command == "init":
            if args.mode == "multi":
                raise SetupError(
                    "MULTI_SEAT_ADAPTER_REQUIRED: generic multi-seat initialization is intentionally "
                    "blocked until the operational proving ground validates isolation/reconciliation"
                )
            result = init_single(root, args.deployment_id, args.seat_id, args.context_registry)
        elif args.command == "inspect":
            result = workspace_mapper.map_workspace(root, args.deployment)
        else:
            if args.to == "single":
                raise SetupError(
                    "MULTI_TO_SINGLE_REQUIRES_CONTROLLED_COLLAPSE: blind private-context merging is forbidden"
                )
            result = plan_single_to_multi(root, args.deployment)
            if not args.plan_only:
                result = dict(result)
                result["status"] = "CUTOVER_BLOCKED"
                result["error"] = (
                    "Generic single-to-multi cutover is not implemented yet; use --plan-only and "
                    "validate the target multi-seat adapter first."
                )
    except (SetupError, workspace_mapper.MapError, json.JSONDecodeError) as exc:
        payload = {"status": "FAIL", "error": str(exc)}
        if args.json:
            print(json.dumps(payload, indent=2))
        else:
            print("FRAMEWORK_SETUP=FAIL")
            print(f"ERROR: {exc}")
        return 1

    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"FRAMEWORK_SETUP={result.get('status', 'RESOLVED')}")
        if "mode" in result:
            print(f"MODE={result['mode']}")
        if "transition" in result:
            print(f"TRANSITION={result['transition']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
