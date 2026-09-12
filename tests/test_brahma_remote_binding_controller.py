"""Regression tests for controller-only remote/local tuple aggregation."""

from copy import deepcopy
from datetime import datetime, timedelta, timezone
from pathlib import Path
import tempfile
import unittest

from src.brahma.evidence_adapter import load_evidence_package, local_comparison_tuple
from tests.remote_binding_controller import aggregate_authenticated_remote
import tests.test_brahma_safe_water_contract as btc


ROOT = Path(__file__).resolve().parents[1]
NOW = datetime(2026, 9, 12, 22, 30, tzinfo=timezone.utc)


class BrahmaRemoteBindingControllerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._authority_tmp = tempfile.TemporaryDirectory(prefix="project-om-c63-authority-")
        cls.authority_root = Path(cls._authority_tmp.name)
        original = btc.BrahmaSafeWaterContractTests.authority_root if hasattr(
            btc.BrahmaSafeWaterContractTests, "authority_root"
        ) else None
        btc.BrahmaSafeWaterContractTests.authority_root = cls.authority_root
        btc.BrahmaSafeWaterContractTests._materialize_exact_authority()
        if original is not None:
            btc.BrahmaSafeWaterContractTests.authority_root = original
        cls.receipt = load_evidence_package(
            ROOT, authority_repository_root=cls.authority_root
        )
        cls.local = local_comparison_tuple(cls.receipt)

    @classmethod
    def tearDownClass(cls):
        cls._authority_tmp.cleanup()

    def setUp(self):
        self.remote = {
            "authentication_state": "REMOTE_AUTHENTICATED",
            "draft": True,
            "expires_at": "2026-09-12T22:34:00Z",
            "issuer": "github-app-connector",
            "merged": False,
            "observation_id": "cycle63-exact-control",
            "observed_at": "2026-09-12T22:29:00Z",
            "parent": self.local["parent"],
            "pull_request": 24,
            "repository": self.local["repository"],
            "repository_id": 1362058380,
            "revision": self.local["revision"],
            "state": "open",
            "tree": self.local["tree"],
            "trusted_paths": self.local["trusted_paths"],
        }

    def test_exact_fresh_connector_control_matches(self):
        result = aggregate_authenticated_remote(
            self.local, self.remote, now=NOW, seen_observation_digests=set()
        )
        self.assertEqual(result["aggregation_state"], "REMOTE_AND_LOCAL_MATCH")
        self.assertEqual(result["pull_request"], "24")
        self.assertEqual(self.local["authentication_state"],
                         "LOCAL_CONSISTENCY_PENDING_REMOTE_AUTH")

    def test_stale_substituted_moving_and_path_mode_tuples_reject(self):
        attacks = []
        stale = deepcopy(self.remote)
        stale["observed_at"] = "2026-09-12T22:20:00Z"
        attacks.append(stale)
        for key, value in (
            ("repository", "attacker/Project-Om"),
            ("revision", "1" * 40),
            ("tree", "2" * 40),
            ("parent", "3" * 40),
        ):
            attack = deepcopy(self.remote)
            attack[key] = value
            attacks.append(attack)
        mode = deepcopy(self.remote)
        first = next(iter(mode["trusted_paths"]))
        mode["trusted_paths"][first]["mode"] = "100755"
        attacks.append(mode)
        blob = deepcopy(self.remote)
        first = next(iter(blob["trusted_paths"]))
        blob["trusted_paths"][first]["blob"] = "4" * 40
        attacks.append(blob)
        for index, attack in enumerate(attacks, 1):
            with self.subTest(index=index), self.assertRaises(ValueError):
                aggregate_authenticated_remote(
                    self.local, attack, now=NOW, seen_observation_digests=set()
                )

    def test_status_shortcut_extra_fields_and_replay_reject(self):
        for key, value in (
            ("authentication_state", "PASS"),
            ("issuer", "caller"),
            ("state", "closed"),
            ("draft", False),
            ("merged", True),
        ):
            attack = deepcopy(self.remote)
            attack[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                aggregate_authenticated_remote(
                    self.local, attack, now=NOW, seen_observation_digests=set()
                )
        extra = deepcopy(self.remote)
        extra["caller_authenticated"] = True
        with self.assertRaises(ValueError):
            aggregate_authenticated_remote(
                self.local, extra, now=NOW, seen_observation_digests=set()
            )
        seen: set[str] = set()
        aggregate_authenticated_remote(self.local, self.remote, now=NOW,
                                       seen_observation_digests=seen)
        with self.assertRaisesRegex(ValueError, "replay"):
            aggregate_authenticated_remote(self.local, self.remote, now=NOW,
                                           seen_observation_digests=seen)


if __name__ == "__main__":
    unittest.main()
