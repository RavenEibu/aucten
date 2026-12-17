#!/usr/bin/env python3
"""Fail-closed evidence-layer gate for deployment/runtime claims.

This generic helper prevents weaker evidence layers such as source presence or
administrative reports from being silently promoted into verified deployment,
active-runtime, or observed-effect claims.
"""
from __future__ import annotations

import argparse
import json
from typing import Any

CLAIM_LEVELS = (
    "SOURCE_OR_ARTIFACT_PRESENT",
    "DEPLOYMENT_REPORTED",
    "DEPLOYED_IN_TARGET",
    "ACTIVE_IN_TARGET_RUNTIME",
    "RUNTIME_EFFECT_CONFIRMED",
)

EVIDENCE_STATES = {"VERIFIED", "REPORTED", "PENDING", "ABSENT", "NOT_APPLICABLE"}

_REQUIRED = {
    "SOURCE_OR_ARTIFACT_PRESENT": (("source_or_artifact", {"VERIFIED"}),),
    "DEPLOYMENT_REPORTED": (("administrative_deployment_claim", {"REPORTED", "VERIFIED"}),),
    "DEPLOYED_IN_TARGET": (("deployment_identity", {"VERIFIED"}),),
    "ACTIVE_IN_TARGET_RUNTIME": (
        ("deployment_identity", {"VERIFIED"}),
        ("active_runtime", {"VERIFIED"}),
    ),
    "RUNTIME_EFFECT_CONFIRMED": (
        ("deployment_identity", {"VERIFIED"}),
        ("active_runtime", {"VERIFIED"}),
        ("runtime_effect", {"VERIFIED"}),
    ),
}


class EvidenceClaimGateError(RuntimeError):
    pass


def _normalize_evidence(evidence: dict[str, Any]) -> dict[str, str]:
    if not isinstance(evidence, dict):
        raise EvidenceClaimGateError("evidence must be an object")
    normalized: dict[str, str] = {}
    for key in (
        "source_or_artifact",
        "administrative_deployment_claim",
        "deployment_identity",
        "active_runtime",
        "runtime_effect",
    ):
        value = evidence.get(key, "PENDING")
        if not isinstance(value, str) or value not in EVIDENCE_STATES:
            raise EvidenceClaimGateError(f"invalid evidence state for {key}: {value!r}")
        normalized[key] = value
    return normalized


def _supported(claim: str, evidence: dict[str, str]) -> bool:
    return all(evidence[key] in allowed for key, allowed in _REQUIRED[claim])


def _safe_projection(desired: str, evidence: dict[str, str], target: str) -> str:
    target_label = target or "target environment"
    if desired == "SOURCE_OR_ARTIFACT_PRESENT":
        return "source/artifact presence is not verified"
    if desired == "DEPLOYMENT_REPORTED":
        return f"deployment to {target_label} is not established even as an administrative report"
    if desired == "DEPLOYED_IN_TARGET":
        if evidence["administrative_deployment_claim"] in {"REPORTED", "VERIFIED"}:
            return f"deployment to {target_label} is reported but deployment identity remains pending verification"
        return f"deployment to {target_label} is not proven"
    if desired == "ACTIVE_IN_TARGET_RUNTIME":
        if evidence["deployment_identity"] == "VERIFIED":
            return f"deployed identity in {target_label} is verified; active runtime remains pending verification"
        if evidence["administrative_deployment_claim"] in {"REPORTED", "VERIFIED"}:
            return f"deployment to {target_label} is reported; deployed identity and active runtime remain pending verification"
        return f"active runtime in {target_label} is not proven"
    if desired == "RUNTIME_EFFECT_CONFIRMED":
        if evidence["active_runtime"] == "VERIFIED":
            return f"active runtime in {target_label} is verified; the claimed runtime effect remains pending observation"
        return f"runtime effect in {target_label} is not proven"
    raise EvidenceClaimGateError(f"unknown claim level: {desired}")


def evaluate(
    desired_claim: str,
    evidence: dict[str, Any],
    *,
    target_environment: str = "target environment",
) -> dict[str, Any]:
    if desired_claim not in CLAIM_LEVELS:
        raise EvidenceClaimGateError(f"invalid desired_claim: {desired_claim}")
    normalized = _normalize_evidence(evidence)
    missing = [
        key
        for key, allowed in _REQUIRED[desired_claim]
        if normalized[key] not in allowed
    ]
    if not missing:
        return {
            "status": "PASS",
            "desired_claim": desired_claim,
            "supported_claim": desired_claim,
            "target_environment": target_environment,
            "missing_evidence": [],
            "evidence": normalized,
        }

    supported_claim = None
    for candidate in reversed(CLAIM_LEVELS[: CLAIM_LEVELS.index(desired_claim)]):
        if _supported(candidate, normalized):
            supported_claim = candidate
            break

    return {
        "status": "BLOCK",
        "reason": "EVIDENCE_LAYER_PROMOTION_WITHOUT_PROOF",
        "desired_claim": desired_claim,
        "supported_claim": supported_claim,
        "target_environment": target_environment,
        "missing_evidence": missing,
        "safe_projection": _safe_projection(desired_claim, normalized, target_environment),
        "evidence": normalized,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--claim", required=True, choices=CLAIM_LEVELS)
    parser.add_argument("--target-environment", default="target environment")
    parser.add_argument("--evidence-json", required=True)
    args = parser.parse_args()

    try:
        evidence = json.loads(args.evidence_json)
        result = evaluate(args.claim, evidence, target_environment=args.target_environment)
    except (json.JSONDecodeError, EvidenceClaimGateError) as exc:
        result = {"status": "FAIL_CLOSED", "reason": str(exc)}

    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
