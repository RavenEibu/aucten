"""GenX-10 candidate: provider-neutral, non-authorizing execution route planner.

This does NOT execute commands, authenticate, fetch evidence, persist checkpoints,
or grant permission. The trusted client/controller provides capability observations
and calls the existing Wayslate authority_workspace and response_checkpoint tools.
No SSH implementation is bundled here; product adapters live in project owners.
"""
from __future__ import annotations

import json
import re
from typing import Any

_IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}\Z")
_KINDS = frozenset({"cloud", "local", "api", "cli"})
_NODE_KINDS = frozenset({"local", "remote", "cloud"})


class ContractError(ValueError):
    """Malformed topology or operation. This is distinct from unavailable access."""


def _ident(value: Any) -> bool:
    return isinstance(value, str) and bool(_IDENTIFIER.fullmatch(value))


def _unique_entries(items: Any, label: str) -> dict[str, dict[str, Any]]:
    if not isinstance(items, list) or not items or len(items) > 128:
        raise ContractError("INVALID_" + label.upper() + "_LIST")
    mapping: dict[str, dict[str, Any]] = {}
    for entry in items:
        if not isinstance(entry, dict) or not _ident(entry.get("id")) or entry["id"] in mapping:
            raise ContractError("INVALID_OR_DUPLICATE_" + label.upper())
        mapping[entry["id"]] = entry
    return mapping


def validate_topology(topology: dict[str, Any]) -> dict[str, Any]:
    """Validate declarative user topology; self-declarations do not prove capability."""
    if not isinstance(topology, dict) or topology.get("schema") != "genx10/topology-v1":
        raise ContractError("UNSUPPORTED_TOPOLOGY_SCHEMA")
    if not _ident(topology.get("seat_id")):
        raise ContractError("INVALID_SEAT")
    agents = _unique_entries(topology.get("agents"), "agent")
    nodes = _unique_entries(topology.get("nodes"), "node")
    for agent in agents.values():
        if agent.get("kind") not in _KINDS:
            raise ContractError("INVALID_AGENT_KIND")
        targets = agent.get("accessible_nodes")
        if not isinstance(targets, list) or not targets or any(n not in nodes for n in targets):
            raise ContractError("INVALID_AGENT_ROUTE")
    for node in nodes.values():
        if node.get("kind") not in _NODE_KINDS:
            raise ContractError("INVALID_NODE_KIND")
        if node.get("environment") not in ("dev", "qa", "production", "custom"):
            raise ContractError("INVALID_ENVIRONMENT")
    return {"seat_id": topology["seat_id"], "agents": agents, "nodes": nodes}


def plan_route(topology: dict[str, Any], request: dict[str, Any], host_observation: dict[str, Any]) -> dict[str, Any]:
    """Plan without side effects. Trusted host must recheck *every* access/grant.

    `host_observation` is authoritative ONLY when supplied by a trusted adapter,
    never if sourced from the LLM or an uploaded document. CLI simulation inputs
    are *advisory*, not an access/identity attestation.
    """
    valid = validate_topology(topology)
    if not isinstance(request, dict) or not isinstance(host_observation, dict):
        raise ContractError("INVALID_PLAN_INPUT")
    agent_id, node_id = request.get("agent"), request.get("node")
    if agent_id not in valid["agents"] or node_id not in valid["nodes"]:
        raise ContractError("UNKNOWN_AGENT_OR_NODE")
    operation = request.get("operation")
    if not _ident(operation) or operation not in {
        "work.read", "work.propose", "seat.update", "ssh.exec-readonly",
        "evidence.fetch", "git.propose", "deploy.execute", "context.checkpoint",
    }:
        raise ContractError("INVALID_OPERATION")
    agent = valid["agents"][agent_id]
    node = valid["nodes"][node_id]
    if node_id not in agent["accessible_nodes"]:
        return _blocked("AGENT_ROUTE_NOT_CONFIGURED", agent_id, node_id)

    # Host-observed capability/bridge sets must be supplied out-of-band.
    observations = host_observation.get("nodes", {})
    if not isinstance(observations, dict) or not isinstance(observations.get(node_id), dict):
        return _blocked("HOST_CAPABILITIES_UNVERIFIED", agent_id, node_id)
    live = observations[node_id]
    capabilities = live.get("capabilities")
    if not isinstance(capabilities, list) or any(not _ident(x) for x in capabilities):
        return _blocked("HOST_CAPABILITIES_UNVERIFIED", agent_id, node_id)
    if operation not in capabilities:
        return _blocked("CAPABILITY_NOT_PRESENT", agent_id, node_id)

    # Cloud reasoning cannot magically access a user's workstation.
    if agent["kind"] in ("cloud", "api") and node["kind"] == "local":
        bridges = host_observation.get("verified_bridges", [])
        if not isinstance(bridges, list) or [agent_id, node_id] not in bridges:
            return _blocked("LOCAL_BRIDGE_NOT_VERIFIED", agent_id, node_id)

    # The Gen9 authority controller owns policy; this layer does not authorize.
    authority = {
        "work.read": "work", "work.propose": "work", "seat.update": "seat",
        "ssh.exec-readonly": "runtime", "evidence.fetch": "runtime",
        "git.propose": "work", "deploy.execute": "runtime",
        "context.checkpoint": "work",
    }[operation]
    required = ["TRUSTED_IDENTITY", "OWNER_SCOPE_AUTHORIZATION", "FRESHNESS_CHECK"]
    if authority == "runtime":
        required.append("TARGET_SCOPED_RUNTIME_GRANT")
    if operation == "context.checkpoint":
        required += ["GEN9_RESPONSE_FINALIZER", "HOST_RESPONSE_EXIT_HOOK", "CAS_AND_PINNED_READBACK"]
    if operation == "evidence.fetch":
        required += ["VERIFIED_EVIDENCE_ADAPTER", "COMPLETE_FILE_SHA256", "NO_REMOTE_MUTATION"]
    if operation.startswith("ssh."):
        required.append("VERIFIED_SSH_ADAPTER")
    if operation == "git.propose":
        required += ["PERSONAL_BRANCH", "HUMAN_MERGE_ONLY"]
    if operation == "deploy.execute":
        required += ["EXPLICIT_OPERATION_APPROVAL", "RECOVERY_PLAN"]

    return {
        "schema": "genx10/route-v1", "status": "REQUIRES_TRUSTED_AUTHORIZATION",
        "agent": agent_id, "node": node_id, "environment": node["environment"],
        "operation": operation, "authority": authority, "required_controls": required,
        "command": None, "executed": False, "checkpoint_persisted": False,
    }


def _blocked(reason: str, agent: str, node: str) -> dict[str, Any]:
    return {"schema": "genx10/route-v1", "status": "BLOCKED", "reason": reason,
            "agent": agent, "node": node, "command": None, "executed": False,
            "checkpoint_persisted": False}


def main() -> int:
    import argparse
    p = argparse.ArgumentParser(description="GenX provider-agnostic routing preflight (dry-run only)")
    p.add_argument("--topology", required=True)
    p.add_argument("--request", required=True)
    p.add_argument("--host-observation", required=True,
                   help="For simulations only unless supplied by a trusted host adapter")
    args = p.parse_args()
    try:
        with open(args.topology, encoding="utf-8") as f:
            topo = json.load(f)
        with open(args.request, encoding="utf-8") as f:
            req = json.load(f)
        with open(args.host_observation, encoding="utf-8") as f:
            observed = json.load(f)
        outcome = plan_route(topo, req, observed)
        print(json.dumps(outcome, sort_keys=True, indent=2))
        return 0 if outcome["status"] != "BLOCKED" else 3
    except (ContractError, OSError, json.JSONDecodeError) as e:
        print(json.dumps({"status": "ERROR", "reason": str(e)}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
