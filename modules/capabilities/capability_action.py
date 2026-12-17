#!/usr/bin/env python3
"""Provider-neutral, fail-closed capability progression classifier."""
from __future__ import annotations

import argparse
import json
import sys

STATUSES = {
    "AVAILABLE",
    "STALE",
    "MISSING",
    "EXECUTION_ENVIRONMENT_REQUIRED",
    "NOT_IMPLEMENTED",
    "BLOCKED",
}
EFFECTS = {"READ_ONLY", "LOCAL_MUTATION", "REMOTE_MUTATION", "DEPLOY", "PRIVILEGE", "UNKNOWN"}


def decide(packet: dict) -> dict:
    capability_id = str(packet.get("capability_id", "")).strip()
    status = str(packet.get("status", "")).strip().upper()
    effect = str(packet.get("effect_class", "UNKNOWN")).strip().upper()
    authorized = packet.get("authorized") is True
    provider_can_execute = packet.get("provider_can_execute") is True
    operation_complete = packet.get("operation_complete") is True
    environment_known = packet.get("environment_known") is True

    errors: list[str] = []
    if not capability_id:
        errors.append("CAPABILITY_ID_MISSING")
    if status not in STATUSES:
        errors.append("CAPABILITY_STATUS_INVALID")
    if effect not in EFFECTS or effect == "UNKNOWN":
        errors.append("EFFECT_CLASS_NOT_PROVEN")
    if errors:
        return {"decision": "FAIL_CLOSED", "reasons": errors, "terminal_description_only": False}

    if not operation_complete:
        decision, reasons = "COMPLETE_OPERATION_CONTRACT", ["BOUNDED_OPERATION_OR_INPUTS_INCOMPLETE"]
    elif not authorized:
        decision, reasons = "AUTHORIZATION_REQUIRED", ["CAPABILITY_CONTRACT_DOES_NOT_GRANT_AUTHORITY"]
    elif status == "AVAILABLE" and provider_can_execute:
        decision, reasons = "EXECUTE_NOW", ["AUTHORIZED_AVAILABLE_CAPABILITY_IN_CURRENT_EXECUTION_SURFACE"]
    elif status in {"AVAILABLE", "EXECUTION_ENVIRONMENT_REQUIRED"} and environment_known:
        decision, reasons = "PREPARE_EXECUTION_HANDOFF", ["KNOWN_AUTHORIZED_EXECUTION_ENVIRONMENT_OUTSIDE_CURRENT_SURFACE"]
    elif status in {"AVAILABLE", "EXECUTION_ENVIRONMENT_REQUIRED"}:
        decision, reasons = "RESOLVE_EXECUTION_ENVIRONMENT", ["EXECUTION_ENVIRONMENT_NOT_RESOLVED"]
    elif status == "STALE":
        decision, reasons = "REVALIDATE_CAPABILITY", ["CAPABILITY_FRESHNESS_INSUFFICIENT"]
    elif status == "MISSING":
        decision, reasons = "REPAIR_OR_BOOTSTRAP_ENVIRONMENT", ["REQUIRED_CAPABILITY_MISSING"]
    elif status == "NOT_IMPLEMENTED":
        decision, reasons = "CAPABILITY_IMPLEMENTATION_GAP", ["NO_QUALIFIED_MACHINE_SAFE_ADAPTER"]
    else:
        decision, reasons = "TROUBLESHOOT_CAPABILITY", ["KNOWN_CAPABILITY_BLOCKING_CONDITION"]

    return {
        "decision": decision,
        "capability_id": capability_id,
        "status": status,
        "reasons": reasons,
        "terminal_description_only": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", help="Capability packet as JSON; stdin when omitted")
    args = parser.parse_args()
    try:
        packet = json.loads(args.json if args.json is not None else sys.stdin.read())
        if not isinstance(packet, dict):
            raise ValueError("packet must be an object")
    except (json.JSONDecodeError, ValueError) as exc:
        print(json.dumps({"decision": "FAIL_CLOSED", "reasons": [f"INVALID_PACKET:{exc}"]}))
        return 2
    result = decide(packet)
    print(json.dumps(result, sort_keys=True))
    return 0 if result["decision"] != "FAIL_CLOSED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
