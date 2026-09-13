"""Regression tests for the production authenticated-observation boundary."""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
import base64
import json
from pathlib import Path
import tempfile
import unittest

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from src.brahma.evidence_adapter import load_evidence_package, local_comparison_tuple
from src.council.trusted_pr_observation import (
    ATTESTATION_SCHEMA, AUTHENTICATED_STATE, BASE_REVISION, CHANGED_PATHS,
    CONTROLLER, CYCLE_ID, KEY_ID, OBSERVATION_SCHEMA, PULL_REQUEST, REPOSITORY,
    REPOSITORY_ID, TrustedPrObservationVerifier,
)
import tests.test_brahma_safe_water_contract as btc


ROOT = Path(__file__).resolve().parents[1]
NOW = datetime(2026, 9, 13, 0, 15, tzinfo=timezone.utc)
# Deterministic RFC-style unit key. Production pins a distinct controller key.
TEST_PRIVATE = Ed25519PrivateKey.from_private_bytes(bytes(range(32)))


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode() + b"\n"


class BrahmaRemoteBindingControllerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._authority_tmp = tempfile.TemporaryDirectory(prefix="project-om-c64-authority-")
        cls.authority_root = Path(cls._authority_tmp.name)
        original = getattr(btc.BrahmaSafeWaterContractTests, "authority_root", None)
        btc.BrahmaSafeWaterContractTests.authority_root = cls.authority_root
        btc.BrahmaSafeWaterContractTests._materialize_exact_authority()
        if original is not None:
            btc.BrahmaSafeWaterContractTests.authority_root = original
        receipt = load_evidence_package(ROOT, authority_repository_root=cls.authority_root)
        cls.local = local_comparison_tuple(receipt)

    @classmethod
    def tearDownClass(cls):
        cls._authority_tmp.cleanup()

    def setUp(self):
        self._state_tmp = tempfile.TemporaryDirectory(prefix="project-om-c64-replay-")
        self.state = Path(self._state_tmp.name)
        self.verifier = TrustedPrObservationVerifier(
            state_root=self.state,
            public_key=TEST_PRIVATE.public_key().public_bytes_raw(),
        )
        remote = {
            "base": BASE_REVISION,
            "changed_files": len(CHANGED_PATHS),
            "changed_paths": list(CHANGED_PATHS),
            "commits": 1,
            "draft": True,
            "head": self.local["revision"],
            "merged": False,
            "parents": [BASE_REVISION],
            "pull_request": PULL_REQUEST,
            "repository": REPOSITORY,
            "repository_id": REPOSITORY_ID,
            "state": "open",
            "tree": self.local["tree"],
            "trusted_paths": self.local["trusted_paths"],
        }
        self.observation = {
            "controller": CONTROLLER,
            "cycle_id": CYCLE_ID,
            "evidence_boundary": "connector-attested remote identity plus repository-local consistency",
            "freshness_policy": "MAX_AGE_300_SECONDS_NO_FUTURE_TIMESTAMP",
            "limitations": [
                "Four external source bodies remain UNAVAILABLE_UNVERIFIED.",
                "No scientific, physical, Vishnu, Mahesh, freeze, or Phase 1 certification.",
            ],
            "observed_at": "2026-09-13T00:14:00Z",
            "revocation_policy": "REVOKED_ON_DRIFT_OR_CONNECTOR_MISMATCH",
            "schema_version": OBSERVATION_SCHEMA,
            "source_urls": [
                f"https://api.github.com/repos/{REPOSITORY}/pulls/{PULL_REQUEST}",
                f"https://api.github.com/repos/{REPOSITORY}/commits/{remote['head']}",
                f"https://api.github.com/repos/{REPOSITORY}/pulls/{PULL_REQUEST}/files",
            ],
            "status": AUTHENTICATED_STATE,
            "tuple": remote,
            "tuple_sha256": sha256(canonical(remote)).hexdigest(),
        }

    def tearDown(self):
        self._state_tmp.cleanup()

    def _signed(self, observation=None, *, raw=None, private=TEST_PRIVATE):
        raw = raw if raw is not None else canonical(
            self.observation if observation is None else observation
        )
        attestation = {
            "content_sha256": sha256(raw).hexdigest(),
            "key_id": KEY_ID,
            "schema_version": ATTESTATION_SCHEMA,
            "signature_base64": base64.b64encode(private.sign(raw)).decode(),
        }
        return raw, canonical(attestation)

    def _verify(self, observation=None, *, raw=None, local=None, now=NOW, verifier=None):
        observed, attestation = self._signed(observation, raw=raw)
        return (verifier or self.verifier).verify(
            observed, attestation,
            local=deepcopy(self.local if local is None else local), now=now,
        )

    def test_signed_schema_unit_control_binds_exact_local_tuple(self):
        receipt = self._verify()
        self.assertEqual(receipt.authentication_state, AUTHENTICATED_STATE)
        self.assertEqual(receipt.repository_id, REPOSITORY_ID)
        self.assertEqual(receipt.pull_request, PULL_REQUEST)
        self.assertEqual(receipt.head, self.local["revision"])
        self.assertTrue(Path(receipt.replay_record).is_file())

    def test_cycle63_36_authority_attacks_all_reject(self):
        cases: list[tuple[str, dict[str, object], str]] = []

        def add(case_id, mutate=lambda _o: None, mode="normal"):
            candidate = deepcopy(self.observation)
            mutate(candidate)
            if mode == "normal":
                candidate["tuple_sha256"] = sha256(canonical(candidate["tuple"])).hexdigest()
            cases.append((case_id, candidate, mode))

        add("A01_caller_forged_exact_flags", mode="fake-signature")
        add("A02_wrong_pr", lambda o: o["tuple"].__setitem__("pull_request", 24))
        add("A03_zero_pr", lambda o: o["tuple"].__setitem__("pull_request", 0))
        add("A04_negative_pr", lambda o: o["tuple"].__setitem__("pull_request", -1))
        add("A05_huge_pr", lambda o: o["tuple"].__setitem__("pull_request", 999999))
        add("A06_wrong_repo_id", lambda o: o["tuple"].__setitem__("repository_id", 1))
        add("A07_zero_repo_id", lambda o: o["tuple"].__setitem__("repository_id", 0))
        add("A08_empty_cycle_id", lambda o: o.__setitem__("cycle_id", ""))
        add("A09_object_cycle_id", lambda o: o.__setitem__("cycle_id", {"caller": True}))
        add("A10_changed_cycle_id", lambda o: o.__setitem__("cycle_id", "substitution"))
        add("A11_reset_memory_replay", mode="replay")
        add("A12_persisted_record_replay", mode="replay")
        add("A13_duplicate_json_key", mode="duplicate")
        add("A14_local_status_promotion", mode="local-status")
        add("A15_status_PASS", lambda o: o.__setitem__("status", "PASS"))
        add("A16_caller_controller", lambda o: o.__setitem__("controller", "caller"))
        add("A17_closed", lambda o: o["tuple"].__setitem__("state", "closed"))
        add("A18_not_draft", lambda o: o["tuple"].__setitem__("draft", False))
        add("A19_merged", lambda o: o["tuple"].__setitem__("merged", True))
        add("A20_wrong_repository", lambda o: o["tuple"].__setitem__("repository", "attacker/Project-Om"))
        add("A21_wrong_head", lambda o: o["tuple"].__setitem__("head", "1" * 40))
        add("A22_wrong_tree", lambda o: o["tuple"].__setitem__("tree", "2" * 40))
        add("A23_wrong_base", lambda o: o["tuple"].__setitem__("base", "3" * 40))
        add("A24_wrong_mode", lambda o: next(iter(o["tuple"]["trusted_paths"].values())).__setitem__("mode", "100755"))
        add("A25_wrong_blob", lambda o: next(iter(o["tuple"]["trusted_paths"].values())).__setitem__("blob", "4" * 40))
        add("A26_stale", lambda o: o.__setitem__("observed_at", "2026-09-13T00:00:00Z"))
        add("A27_expired_equivalent", lambda o: o.__setitem__("observed_at", "2026-09-12T23:00:00Z"))
        add("A28_future", lambda o: o.__setitem__("observed_at", "2026-09-13T00:16:00Z"))
        add("A29_schema_drift", lambda o: o.__setitem__("schema_version", "project-om.trusted-pr-observation.v2"))
        add("A30_extra_field", lambda o: o.__setitem__("caller_authenticated", True))
        add("A31_missing_key", lambda o: o.pop("evidence_boundary"))
        add("A32_bool_pr", lambda o: o["tuple"].__setitem__("pull_request", True))
        add("A33_bool_repo_id", lambda o: o["tuple"].__setitem__("repository_id", True))
        add("A34_string_pr", lambda o: o["tuple"].__setitem__("pull_request", "25"))
        add("A35_string_repo_id", lambda o: o["tuple"].__setitem__("repository_id", "1362058380"))
        add("A36_revoked_tuple", mode="revoked")

        rejected = []
        for case_id, observation, mode in cases:
            with self.subTest(case_id=case_id):
                state_tmp = tempfile.TemporaryDirectory(prefix="project-om-c64-case-")
                state = Path(state_tmp.name)
                verifier = TrustedPrObservationVerifier(
                    state_root=state,
                    public_key=TEST_PRIVATE.public_key().public_bytes_raw(),
                )
                raw, attestation = self._signed(observation)
                local = deepcopy(self.local)
                if mode == "fake-signature":
                    payload = json.loads(attestation)
                    payload["signature_base64"] = base64.b64encode(b"0" * 64).decode()
                    attestation = canonical(payload)
                elif mode == "duplicate":
                    raw = raw.replace(b'{"controller":', b'{"controller":"caller","controller":', 1)
                    raw, attestation = self._signed(raw=raw)
                elif mode == "local-status":
                    local["authentication_state"] = AUTHENTICATED_STATE
                elif mode == "replay":
                    verifier.verify(raw, attestation, local=local, now=NOW)
                    verifier = TrustedPrObservationVerifier(
                        state_root=state,
                        public_key=TEST_PRIVATE.public_key().public_bytes_raw(),
                    )
                elif mode == "revoked":
                    path = state / "revoked" / sha256(raw).hexdigest()
                    path.parent.mkdir(parents=True)
                    path.write_text("controller-revoked\n")
                with self.assertRaises((TypeError, ValueError)):
                    verifier.verify(raw, attestation, local=local, now=NOW)
                rejected.append(case_id)
                state_tmp.cleanup()
        self.assertEqual(len(rejected), 36)

    def test_four_source_bodies_remain_unavailable_unverified(self):
        self.assertIn("Four external source bodies remain UNAVAILABLE_UNVERIFIED.",
                      self.observation["limitations"])


if __name__ == "__main__":
    unittest.main()
