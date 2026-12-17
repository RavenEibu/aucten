import importlib.util
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

PRIVATE_STATE_DIR = Path(__file__).resolve().parents[1]


def _load(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, PRIVATE_STATE_DIR / filename)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


reconcile = _load("private_state_reconcile", "reconcile.py")
acl_gateway = _load("private_state_acl_gateway", "acl_gateway.py")


class OptimisticReconcileTests(unittest.TestCase):
    def test_disjoint_concurrent_writers_reconcile_after_stale_base(self):
        rec = reconcile.OptimisticReconciler(initial_data={"topic_a": "v1", "topic_b": "v1"}, version=1)

        # Writer 1 advances state from v1 -> v2 on topic_a
        r1 = rec.apply(
            reconcile.DeltaProposal(
                writer_id="writer-1",
                base_version=1,
                operations=(reconcile.SemanticOperation("set", "topic_a", "v2"),),
            )
        )
        self.assertTrue(r1["ok"])
        self.assertEqual("APPLIED", r1["status"])
        self.assertEqual(2, r1["new_version"])

        # Writer 2 submits with stale base_version=1 on disjoint path topic_b
        r2 = rec.apply(
            reconcile.DeltaProposal(
                writer_id="writer-2",
                base_version=1,
                operations=(reconcile.SemanticOperation("set", "topic_b", "v2"),),
            )
        )
        self.assertTrue(r2["ok"])
        self.assertTrue(r2["stale_base_detected"])
        self.assertEqual("RECONCILED", r2["status"])
        self.assertEqual(3, r2["new_version"])
        self.assertEqual({"topic_a": "v2", "topic_b": "v2"}, rec.state.data)

    def test_overlapping_concurrent_writers_surface_conflict_without_silent_overwrite(self):
        rec = reconcile.OptimisticReconciler(initial_data={"agenda": {"focus": "alpha"}}, version=1)

        # Writer 1 updates agenda.focus at v1 -> v2
        r1 = rec.apply(
            reconcile.DeltaProposal(
                writer_id="writer-1",
                base_version=1,
                operations=(reconcile.SemanticOperation("set", "agenda.focus", "beta"),),
            )
        )
        self.assertTrue(r1["ok"])

        # Writer 2 attempts overlapping update to agenda.focus from stale base_version=1
        r2 = rec.apply(
            reconcile.DeltaProposal(
                writer_id="writer-2",
                base_version=1,
                operations=(reconcile.SemanticOperation("set", "agenda.focus", "gamma"),),
            )
        )
        self.assertFalse(r2["ok"])
        self.assertEqual("CONFLICT", r2["status"])
        self.assertEqual("STALE_BASE_CONFLICT", r2["code"])
        self.assertTrue(r2["stale_base_detected"])
        self.assertFalse(r2["state_mutated"])
        self.assertEqual(1, len(r2["conflicts"]))
        self.assertEqual("agenda.focus", r2["conflicts"][0]["path"])
        # State must remain beta (never silently overwritten)
        self.assertEqual("beta", rec.state.data["agenda"]["focus"])
        self.assertEqual(2, rec.state.version)


class ACLGatewayTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 16, 12, 0, 0, tzinfo=timezone.utc)
        self.gw = acl_gateway.ReferenceACLGateway()
        self.gw.bind_principal(acl_gateway.SeatBinding("p-alice", "seat-alice"))
        self.gw.bind_principal(acl_gateway.SeatBinding("p-bob", "seat-bob"))
        self.gw.register_resource(acl_gateway.ACLRule("seat-alice/private-notes", "seat-alice", visibility="PRIVATE"))
        self.gw.register_resource(
            acl_gateway.ACLRule(
                "team/shared-doc",
                "seat-alice",
                visibility="SHARED_SEAT",
                allowed_read_seats=frozenset({"seat-bob"}),
            )
        )

    def test_owner_can_read_own_private_resource(self):
        p = acl_gateway.Principal("p-alice", "idp-a", "tok-1", self.now - timedelta(minutes=5))
        dec = self.gw.evaluate_access(p, "seat-alice/private-notes", "read", now=self.now)
        self.assertTrue(dec.allowed)
        self.assertEqual("ALLOW", dec.decision)

    def test_cross_user_private_read_is_isolated(self):
        p_bob = acl_gateway.Principal("p-bob", "idp-a", "tok-2", self.now - timedelta(minutes=5))
        dec = self.gw.evaluate_access(p_bob, "seat-alice/private-notes", "read", now=self.now)
        self.assertFalse(dec.allowed)
        self.assertEqual("DENY", dec.decision)
        self.assertEqual("CROSS_USER_PRIVATE_ISOLATION", dec.reason_code)

    def test_revoked_principal_or_token_denied(self):
        p_alice = acl_gateway.Principal("p-alice", "idp-a", "tok-1", self.now - timedelta(minutes=5))
        self.gw.revoke(token_id="tok-1", reason="compromised")
        dec = self.gw.evaluate_access(p_alice, "seat-alice/private-notes", "read", now=self.now)
        self.assertFalse(dec.allowed)
        self.assertEqual("REVOKED", dec.reason_code)

    def test_stale_credential_denied(self):
        p_alice = acl_gateway.Principal("p-alice", "idp-a", "tok-3", self.now - timedelta(hours=2))
        dec = self.gw.evaluate_access(p_alice, "seat-alice/private-notes", "read", now=self.now, max_freshness_seconds=3600)
        self.assertFalse(dec.allowed)
        self.assertEqual("STALE_CREDENTIAL", dec.reason_code)

    def test_unbound_principal_denied(self):
        p_unknown = acl_gateway.Principal("p-stranger", "idp-a", "tok-4", self.now - timedelta(minutes=1))
        dec = self.gw.evaluate_access(p_unknown, "team/shared-doc", "read", now=self.now)
        self.assertFalse(dec.allowed)
        self.assertEqual("UNBOUND_PRINCIPAL", dec.reason_code)


if __name__ == "__main__":
    unittest.main()
