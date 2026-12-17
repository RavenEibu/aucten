#!/usr/bin/env python3
"""Optional Private-State Adapter: Provider-Neutral Identity/ACL Gateway (F-022).

OPTIONAL ADAPTER ONLY — NOT required for default INDIVIDUAL_WORK or
GIT_REVIEWED_TEAM mode.

Provides a provider-neutral IdentityGateway interface and reference
implementation enforcing:
  - principal-to-seat binding
  - effective ACL evaluation at access time
  - cross-user private-read isolation
  - credential revocation and freshness checks (fail-closed)
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

VISIBILITIES = frozenset({"PRIVATE", "SHARED_SEAT", "TEAM_READ"})
ACTIONS = frozenset({"read", "write"})


@dataclass(frozen=True)
class Principal:
    principal_id: str
    provider: str
    token_id: str
    authenticated_at: datetime


@dataclass(frozen=True)
class SeatBinding:
    principal_id: str
    seat_id: str
    roles: tuple[str, ...] = ("member",)
    active: bool = True


@dataclass(frozen=True)
class ACLRule:
    resource_id: str
    owner_seat_id: str
    visibility: str = "PRIVATE"
    allowed_read_seats: frozenset[str] = field(default_factory=frozenset)
    allowed_write_seats: frozenset[str] = field(default_factory=frozenset)


@dataclass(frozen=True)
class AccessDecision:
    allowed: bool
    decision: str  # "ALLOW" or "DENY"
    reason_code: str
    seat_id: str | None = None
    resource_id: str | None = None
    action: str | None = None


class IdentityGateway(ABC):
    """Provider-neutral Identity/ACL Gateway interface."""

    @abstractmethod
    def bind_principal(self, binding: SeatBinding) -> None:
        raise NotImplementedError

    @abstractmethod
    def register_resource(self, rule: ACLRule) -> None:
        raise NotImplementedError

    @abstractmethod
    def revoke(self, *, principal_id: str | None = None, token_id: str | None = None, reason: str = "revoked") -> None:
        raise NotImplementedError

    @abstractmethod
    def evaluate_access(
        self,
        principal: Principal,
        resource_id: str,
        action: str,
        *,
        now: datetime | None = None,
        max_freshness_seconds: int = 3600,
    ) -> AccessDecision:
        raise NotImplementedError


class ReferenceACLGateway(IdentityGateway):
    """Fail-closed reference implementation of Identity/ACL Gateway."""

    def __init__(self) -> None:
        self._bindings: dict[str, SeatBinding] = {}
        self._resources: dict[str, ACLRule] = {}
        self._revoked_principals: dict[str, str] = {}
        self._revoked_tokens: dict[str, str] = {}

    def bind_principal(self, binding: SeatBinding) -> None:
        self._bindings[binding.principal_id] = binding

    def register_resource(self, rule: ACLRule) -> None:
        if rule.visibility not in VISIBILITIES:
            raise ValueError(f"invalid visibility: {rule.visibility!r}")
        self._resources[rule.resource_id] = rule

    def revoke(self, *, principal_id: str | None = None, token_id: str | None = None, reason: str = "revoked") -> None:
        if principal_id:
            self._revoked_principals[principal_id] = reason
        if token_id:
            self._revoked_tokens[token_id] = reason

    def evaluate_access(
        self,
        principal: Principal,
        resource_id: str,
        action: str,
        *,
        now: datetime | None = None,
        max_freshness_seconds: int = 3600,
    ) -> AccessDecision:
        if action not in ACTIONS:
            return AccessDecision(False, "DENY", "INVALID_ACTION", resource_id=resource_id, action=action)

        # 1. Revocation check at access time
        if principal.principal_id in self._revoked_principals or principal.token_id in self._revoked_tokens:
            return AccessDecision(False, "DENY", "REVOKED", resource_id=resource_id, action=action)

        # 2. Credential freshness check
        current_time = now or datetime.now(timezone.utc)
        auth_ts = principal.authenticated_at
        if auth_ts.tzinfo is None or current_time.tzinfo is None:
            return AccessDecision(False, "DENY", "STALE_CREDENTIAL", resource_id=resource_id, action=action)
        age_seconds = (current_time - auth_ts).total_seconds()
        if age_seconds < 0 or age_seconds > max_freshness_seconds:
            return AccessDecision(False, "DENY", "STALE_CREDENTIAL", resource_id=resource_id, action=action)

        # 3. Principal-to-seat binding check
        binding = self._bindings.get(principal.principal_id)
        if binding is None or not binding.active:
            return AccessDecision(False, "DENY", "UNBOUND_PRINCIPAL", resource_id=resource_id, action=action)

        seat_id = binding.seat_id

        # 4. Resource existence check (fail-closed)
        rule = self._resources.get(resource_id)
        if rule is None:
            return AccessDecision(False, "DENY", "UNKNOWN_RESOURCE", seat_id=seat_id, resource_id=resource_id, action=action)

        # 5. Cross-user private-read/write isolation
        if rule.visibility == "PRIVATE":
            if seat_id != rule.owner_seat_id:
                return AccessDecision(
                    False,
                    "DENY",
                    "CROSS_USER_PRIVATE_ISOLATION",
                    seat_id=seat_id,
                    resource_id=resource_id,
                    action=action,
                )
            return AccessDecision(True, "ALLOW", "OWNER_PRIVATE_ACCESS", seat_id=seat_id, resource_id=resource_id, action=action)

        # 6. Effective ACL check for shared/team resources
        if seat_id == rule.owner_seat_id:
            return AccessDecision(True, "ALLOW", "OWNER_ACCESS", seat_id=seat_id, resource_id=resource_id, action=action)

        if action == "read":
            if rule.visibility == "TEAM_READ" or seat_id in rule.allowed_read_seats or seat_id in rule.allowed_write_seats:
                return AccessDecision(True, "ALLOW", "ACL_READ_GRANTED", seat_id=seat_id, resource_id=resource_id, action=action)
            return AccessDecision(False, "DENY", "ACL_READ_DENIED", seat_id=seat_id, resource_id=resource_id, action=action)

        if seat_id in rule.allowed_write_seats:
            return AccessDecision(True, "ALLOW", "ACL_WRITE_GRANTED", seat_id=seat_id, resource_id=resource_id, action=action)
        return AccessDecision(False, "DENY", "ACL_WRITE_DENIED", seat_id=seat_id, resource_id=resource_id, action=action)
