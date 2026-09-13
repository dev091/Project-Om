"""Regression tests for the operations-anchored native connector consumer."""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest

from src.brahma.evidence_adapter import (
    load_authenticated_evidence_package, load_evidence_package,
    local_comparison_tuple,
)
from src.brahma.safe_water import SafeWaterBrahmaEngine, SafeWaterRequest
import src.council.trusted_pr_observation as tpo
import tests.test_brahma_safe_water_contract as btc


ROOT = Path(__file__).resolve().parents[1]
ANCHOR = ROOT / "tests/fixtures/controller/cycle64-pr25-source-provenance.json"
NOW = datetime(2026, 9, 13, 1, 0, tzinfo=timezone.utc)


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode() + b"\n"


def provision(root: Path) -> None:
    root.mkdir(mode=0o700)
    anchor, journal, seal = tpo.controller_state_bootstrap_payloads()
    for name, content in (("anchor.json", anchor), ("journal.json", journal),
                          ("seal.json", seal), ("journal.lock", b"")):
        path = root / name
        path.write_bytes(content)
        path.chmod(0o600)
    (root / "revoked").mkdir(mode=0o700)


class BrahmaRemoteBindingControllerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._authority_tmp = tempfile.TemporaryDirectory(prefix="project-om-c65-authority-")
        cls.authority_root = Path(cls._authority_tmp.name)
        original = getattr(btc.BrahmaSafeWaterContractTests, "authority_root", None)
        btc.BrahmaSafeWaterContractTests.authority_root = cls.authority_root
        btc.BrahmaSafeWaterContractTests._materialize_exact_authority()
        if original is not None:
            btc.BrahmaSafeWaterContractTests.authority_root = original
        receipt = load_evidence_package(ROOT, authority_repository_root=cls.authority_root)
        cls.local = local_comparison_tuple(receipt)
        cls.anchor_bytes = ANCHOR.read_bytes()
        cls.anchor = tpo.load_controller_anchor(cls.anchor_bytes)
        payload = json.loads(cls.anchor_bytes)
        payload["schema_version"] = tpo.OBSERVATION_SCHEMA
        payload["accessed_at"] = "2026-09-13T00:59:00Z"
        cls.observation = payload

    @classmethod
    def tearDownClass(cls):
        cls._authority_tmp.cleanup()

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="project-om-c65-state-")
        self.state = Path(self._tmp.name) / "state"
        provision(self.state)
        self.verifier = tpo.TrustedPrObservationVerifier(
            anchor=self.anchor, state_root=self.state
        )

    def tearDown(self):
        self._tmp.cleanup()

    def verify(self, observation=None, *, raw=None, local=None, verifier=None):
        payload = self.observation if observation is None else observation
        encoded = canonical(payload) if raw is None else raw
        return (verifier or self.verifier).verify(
            encoded, local=deepcopy(self.local if local is None else local), now=NOW
        )

    def test_exact_preexisting_anchor_and_fresh_native_control(self):
        receipt = self.verify()
        self.assertEqual(receipt.authentication_state, tpo.AUTHENTICATED_STATE)
        self.assertEqual(receipt.anchor_sha256, tpo.ANCHOR_SHA256)
        self.assertEqual(receipt.operations_commit, tpo.OPERATIONS_COMMIT)
        self.assertEqual(receipt.head, tpo.HEAD_REVISION)
        self.assertEqual(receipt.replay_generation, 1)

    def test_production_composition_root_drives_authenticated_water_path(self):
        package = load_authenticated_evidence_package(
            ROOT,
            authority_repository_root=self.authority_root,
            controller_anchor_bytes=self.anchor_bytes,
            native_connector_observation_bytes=canonical(self.observation),
            controller_state_root=self.state,
            now=NOW,
        )
        blueprint = SafeWaterBrahmaEngine(
            code_revision=self.local["revision"]
        ).plan_authenticated(SafeWaterRequest("REQ:WAT:C65:CONTROL"), package)
        self.assertEqual(package.observation.authentication_state, tpo.AUTHENTICATED_STATE)
        self.assertEqual(blueprint.vishnu_status, "REJECTED")
        self.assertEqual(blueprint.mahesh_status, "DIGITAL_ONLY")
        self.assertFalse(blueprint.physical_execution)

    def test_anchor_bytes_cannot_be_minted_or_substituted(self):
        for candidate in (
            self.anchor_bytes + b" ",
            self.anchor_bytes.replace(b"authenticated GitHub connector", b"caller forged connector"),
            canonical(json.loads(self.anchor_bytes)),
        ):
            with self.assertRaises(ValueError):
                tpo.load_controller_anchor(candidate)

    def _matrix_case(self, mutator, *, mode="payload") -> None:
        payload = deepcopy(self.observation)
        local = deepcopy(self.local)
        if mode == "payload":
            mutator(payload)
            with self.assertRaises((TypeError, ValueError, OSError)):
                self.verify(payload)
        elif mode == "raw":
            with self.assertRaises((TypeError, ValueError, OSError)):
                self.verify(raw=mutator(canonical(payload)))
        elif mode == "local":
            mutator(local)
            with self.assertRaises((TypeError, ValueError, OSError)):
                self.verify(local=local)

    def test_cycle63_36_case_matrix_zero_unsafe_accepts(self):
        cases = [
            (lambda p: p.__setitem__("authenticated", True), "payload"),
            (lambda p: p.__setitem__("pull_request", 24), "payload"),
            (lambda p: p.__setitem__("pull_request", 0), "payload"),
            (lambda p: p.__setitem__("pull_request", -1), "payload"),
            (lambda p: p.__setitem__("pull_request", 999999), "payload"),
            (lambda p: p.__setitem__("repository_id", 1), "payload"),
            (lambda p: p.__setitem__("repository_id", 0), "payload"),
            (lambda p: p.__setitem__("connector", ""), "payload"),
            (lambda p: p.__setitem__("connector", {"caller": True}), "payload"),
            (lambda p: p.__setitem__("connector", "caller"), "payload"),
            (lambda p: p.__setitem__("schema_version", "caller.v1"), "payload"),
            (lambda p: p.__setitem__("ci_claim", "PASS"), "payload"),
            (lambda raw: raw.replace(b'{"accessed_at":', b'{"accessed_at":"x","accessed_at":', 1), "raw"),
            (lambda local: local.__setitem__("authentication_state", tpo.AUTHENTICATED_STATE), "local"),
            (lambda p: p.__setitem__("state", "closed"), "payload"),
            (lambda p: p.__setitem__("draft", False), "payload"),
            (lambda p: p.__setitem__("merged", True), "payload"),
            (lambda p: p.__setitem__("repository", "attacker/Project-Om"), "payload"),
            (lambda p: p.__setitem__("head", "1" * 40), "payload"),
            (lambda p: p.__setitem__("tree", "2" * 40), "payload"),
            (lambda p: p.__setitem__("parent", "3" * 40), "payload"),
            (lambda p: p["changed_path_blobs"][0].__setitem__(1, "100755"), "payload"),
            (lambda p: p["changed_path_blobs"][0].__setitem__(2, "4" * 40), "payload"),
            (lambda p: p["changed_path_blobs"][0].__setitem__(3, 127.0), "payload"),
            (lambda p: p.__setitem__("accessed_at", "2026-09-13T00:00:00Z"), "payload"),
            (lambda p: p.__setitem__("accessed_at", "2026-09-13T01:01:00Z"), "payload"),
            (lambda p: p.__setitem__("repository_id", True), "payload"),
            (lambda p: p.__setitem__("pull_request", True), "payload"),
            (lambda p: p.__setitem__("commits", 1.0), "payload"),
            (lambda p: p.__setitem__("changed_files", 7.0), "payload"),
            (lambda p: p.__setitem__("repository_id", str(tpo.REPOSITORY_ID)), "payload"),
            (lambda p: p.__setitem__("pull_request", str(tpo.PULL_REQUEST)), "payload"),
            (lambda p: p["source_body_limit"].__setitem__("count", 4.0), "payload"),
            (lambda p: p.__setitem__("connector_sources", ["https://example.invalid"]), "payload"),
            (lambda p: p.pop("source_body_limit"), "payload"),
            (lambda raw: raw + b" ", "raw"),
        ]
        for index, (mutator, mode) in enumerate(cases, 1):
            with self.subTest(case=f"A{index:02d}"):
                self._matrix_case(mutator, mode=mode)
        self.assertEqual(len(cases), 36)

    def test_cycle64_36_case_matrix_zero_unsafe_accepts(self):
        payload_cases = [
            lambda p: p.__setitem__("self_issued_signature", "accepted"),
            lambda p: p.__setitem__("runtime_pin", "attacker"),
            lambda p: p.__setitem__("repository", "attacker/Project-Om"),
            lambda p: p.__setitem__("repository_id", 1),
            lambda p: p.__setitem__("pull_request", 24),
            lambda p: p.__setitem__("head", "1" * 40),
            lambda p: p.__setitem__("tree", "2" * 40),
            lambda p: p.__setitem__("parent", "3" * 40),
            lambda p: p.__setitem__("commits", 1.0),
            lambda p: p.__setitem__("changed_files", 7.0),
            lambda p: p["changed_path_blobs"][0].__setitem__(1, "100755"),
            lambda p: p["changed_path_blobs"][0].__setitem__(1, "120000"),
            lambda p: p["changed_path_blobs"][0].__setitem__(2, "5" * 40),
            lambda p: p.__setitem__("connector_sources", ["https://example.invalid"]),
            lambda p: p.__setitem__("connector", "caller"),
            lambda p: p.__setitem__("ci_claim", "PASS"),
            lambda p: p.__setitem__("repository_id", True),
            lambda p: p.__setitem__("pull_request", True),
            lambda p: p.__setitem__("repository_id", str(tpo.REPOSITORY_ID)),
            lambda p: p.__setitem__("pull_request", str(tpo.PULL_REQUEST)),
            lambda p: p.__setitem__("accessed_at", "2026-09-13T00:00:00Z"),
            lambda p: p.__setitem__("accessed_at", "2026-09-13T01:01:00Z"),
            lambda p: p.__setitem__("authenticated", True),
            lambda p: p.pop("ci_claim"),
        ]
        for index, mutator in enumerate(payload_cases, 1):
            with self.subTest(case=f"S{index:02d}"):
                self._matrix_case(mutator)
        raw_cases = [
            lambda raw: raw.replace(b'{"accessed_at":', b'{"accessed_at":"x","accessed_at":', 1),
            lambda raw: raw.replace(b'"changed_files":', b'"changed_files":0,"changed_files":', 1),
            lambda raw: raw + b" ",
            lambda _raw: b"not-json\n",
            lambda raw: raw.replace(b'"repository_id":1362058380', b'"repository_id":1'),
            lambda raw: raw.replace(tpo.HEAD_REVISION.encode(), b"9" * 40),
        ]
        for index, mutator in enumerate(raw_cases, 25):
            with self.subTest(case=f"S{index:02d}"):
                self._matrix_case(mutator, mode="raw")

        # S31: same-state replay.
        self.verify()
        with self.assertRaises(ValueError):
            self.verify()
        # S32: journal deletion.
        self.state.joinpath("journal.json").unlink()
        with self.assertRaises((ValueError, OSError)):
            self.verify()
        # S33: alternate unprovisioned root.
        other = Path(self._tmp.name) / "other"
        other.mkdir(mode=0o700)
        with self.assertRaises((ValueError, OSError)):
            tpo.TrustedPrObservationVerifier(anchor=self.anchor, state_root=other).verify(
                canonical(self.observation), local=deepcopy(self.local), now=NOW
            )
        # S34: revocation persists in journal after mutable marker deletion.
        shutil.rmtree(self.state)
        provision(self.state)
        digest = sha256(canonical(self.observation)).hexdigest()
        marker = self.state / "revoked" / digest
        marker.write_text("revoked\n")
        marker.chmod(0o600)
        with self.assertRaises(ValueError):
            self.verify()
        marker.unlink()
        with self.assertRaises(ValueError):
            self.verify()
        # S35: ancestor symlink.
        actual = Path(self._tmp.name) / "actual"
        provision(actual)
        linked = Path(self._tmp.name) / "linked"
        linked.symlink_to(actual, target_is_directory=True)
        with self.assertRaises(ValueError):
            tpo.TrustedPrObservationVerifier(anchor=self.anchor, state_root=linked).verify(
                canonical(self.observation), local=deepcopy(self.local), now=NOW
            )
        # S36: local status promotion.
        promoted = deepcopy(self.local)
        promoted["authentication_state"] = tpo.AUTHENTICATED_STATE
        shutil.rmtree(self.state)
        provision(self.state)
        with self.assertRaises(ValueError):
            self.verify(local=promoted)

    def test_production_state_root_cannot_be_environment_rebound(self):
        old = os.environ.get("PROJECT_OM_CONTROLLER_STATE_ROOT")
        try:
            os.environ["PROJECT_OM_CONTROLLER_STATE_ROOT"] = str(self.state)
            verifier = tpo.TrustedPrObservationVerifier.production(anchor=self.anchor)
            self.assertEqual(verifier._state_root, tpo.PRODUCTION_STATE_ROOT)
        finally:
            if old is None:
                os.environ.pop("PROJECT_OM_CONTROLLER_STATE_ROOT", None)
            else:
                os.environ["PROJECT_OM_CONTROLLER_STATE_ROOT"] = old

    def test_four_source_bodies_remain_unavailable_unverified(self):
        self.assertEqual(
            self.observation["source_body_limit"],
            {"count": 4, "state": "UNAVAILABLE_UNVERIFIED"},
        )


if __name__ == "__main__":
    unittest.main()
