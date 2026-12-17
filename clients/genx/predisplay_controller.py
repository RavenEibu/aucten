"""Trusted-host pre-display controller using the existing Generation 9 finalizer.

This module is generic. It does not hook Claude, T3Code, ChatGPT or a model UI.
Only a host that routes *all* visible turns through this boundary may claim
response withholding, after independent identity/event/authority validation.
"""
from __future__ import annotations

import re
from typing import Callable, Mapping, Sequence

from agent_process import run_agent_process
from response_checkpoint import (
    AuthorizedStore, Resource, ResponseWork, Session, TaskBinding, execute_task_response,
)

RELEASE_STATES = frozenset({"TASK_CHECKPOINT_PERSISTED", "TASK_CONTINUITY_UNCHANGED"})


class PreDisplayController:
    """Keep model stdout private until the accepted checkpoint is verified.

    The host supplies authenticated store/binding, trusted events, argv, parser
    and a publication callback. Workers never choose these authority controls.
    """

    def __init__(self, publish: Callable[[str], None]):
        if not callable(publish):
            raise TypeError("TRUSTED_PUBLISH_CALLBACK_REQUIRED")
        self._publish = publish

    def run_turn(
        self,
        *,
        store: AuthorizedStore,
        binding: TaskBinding,
        operation_id: str,
        agent_argv: Sequence[str],
        extract_work: Callable[[str, Session], ResponseWork],
        trusted_events: Callable[[], list[str]],
        private_needed: bool = False,
        timeout_seconds: float = 120,
        max_output_bytes: int = 2_097_152,
        cwd: str | None = None,
        env: Mapping[str, str] | None = None,
    ) -> dict:
        """Return status only. The response text is never returned to caller.

        The only possible text output to the user is the trusted host's publish
        callback, invoked AFTER complete CAS+readback in Gen9.
        """
        if not callable(extract_work) or not callable(trusted_events):
            return {"published": False, "checkpoint": {
                "contract": "TASK_RESPONSE_CHECKPOINT_REQUIRED",
                "status": "TASK_CHECKPOINT_BLOCKED", "reason": "INVALID_HOST_CALLBACKS"}}

        def work(session: Session) -> ResponseWork:
            captured = run_agent_process(
                agent_argv, timeout_seconds=timeout_seconds,
                max_output_bytes=max_output_bytes, cwd=cwd, env=env,
            )
            item = extract_work(captured, session)
            if not isinstance(item, ResponseWork):
                raise ValueError("INVALID_TRUSTED_RESPONSE_WORK")
            return item

        # Generic Gen9 is the *only* authoritative checkpoint implementation.
        response = execute_task_response(
            store=store, binding=binding, operation_id=operation_id,
            work=work, trusted_events=trusted_events,
            private_needed=private_needed,
        )
        receipt = response.get("checkpoint") if isinstance(response, dict) else None
        status = receipt.get("status") if isinstance(receipt, dict) else None
        text = response.get("text") if isinstance(response, dict) else None
        if (not isinstance(receipt, dict)
                or receipt.get("contract") != "TASK_RESPONSE_CHECKPOINT_REQUIRED"
                or not isinstance(status, str) or status not in RELEASE_STATES
                or not isinstance(text, str)):
            # Withhold model text and arbitrary diagnostics, but preserve scoped
            # reconciliation facts for writes verified before a later owner fails.
            safe_status = (status if isinstance(status, str) and status in
                           {"TASK_CHECKPOINT_BLOCKED", "TASK_CONTEXT_FRESHNESS_UNVERIFIED"}
                           else "TASK_CHECKPOINT_BLOCKED")
            blocked = {"contract": "TASK_RESPONSE_CHECKPOINT_REQUIRED",
                       "status": safe_status, "reason": "CHECKPOINT_NOT_CONFIRMED"}
            if (isinstance(receipt, dict)
                    and receipt.get("contract") == "TASK_RESPONSE_CHECKPOINT_REQUIRED"
                    and status == "TASK_CHECKPOINT_BLOCKED"
                    and isinstance(binding, TaskBinding)):
                candidates = [("work", binding.working)]
                if private_needed:
                    candidates.append(("seat", binding.seat))
                resources = [
                    resource for authority, resource in candidates
                    if isinstance(resource, Resource) and resource.authority == authority
                    and isinstance(resource.scope, str) and isinstance(resource.key, str)
                ]
                allowed = {(r.authority, r.scope, r.key) for r in resources}
                valid_receipts = []
                raw_receipts = receipt.get("receipts")
                if isinstance(raw_receipts, list) and len(raw_receipts) <= len(resources):
                    for entry in raw_receipts:
                        if not isinstance(entry, dict):
                            continue
                        identity = tuple(entry.get(k) for k in ("authority", "scope", "key"))
                        revision, digest = entry.get("revision"), entry.get("sha256")
                        if (all(isinstance(v, str) for v in identity)
                                and identity in allowed
                                and isinstance(revision, str) and re.fullmatch(r"[a-f0-9]{40}", revision)
                                and isinstance(digest, str) and re.fullmatch(r"[a-f0-9]{64}", digest)):
                            valid_receipts.append(dict(zip(("authority", "scope", "key", "revision", "sha256"),
                                                           (*identity, revision, digest))))
                            allowed.remove(identity)
                if valid_receipts:
                    blocked["receipts"] = valid_receipts
                pending = receipt.get("pending")
                selected = {r.authority for r in resources}
                done = {r["authority"] for r in valid_receipts}
                if (isinstance(pending, list) and len(pending) <= len(resources)
                        and all(isinstance(v, str) and v in {"work", "seat"} and v in selected
                                and v not in done for v in pending)
                        and len(set(pending)) == len(pending)):
                    blocked["pending"] = list(pending)
            return {"published": False, "checkpoint": blocked}

        # Publishing is a trusted host responsibility; once a sink displays any
        # text, it cannot be recalled. A partial sink failure is not atomic.
        try:
            self._publish(text)
        except Exception:
            return {"published": False, "checkpoint": receipt,
                    "publication_error": "HOST_PUBLICATION_FAILED_POSSIBLE_PARTIAL_DISPLAY"}
        return {"published": True, "checkpoint": receipt}
