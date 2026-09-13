"""Regression tests for fixed controller state and external monotonic replay."""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import time
import unittest
from unittest.mock import patch

from src.brahma.evidence_adapter import (
    AuthenticatedEvidencePackage, _authenticated_payload,
    load_authenticated_evidence_package, load_evidence_package,
    verify_authenticated_evidence_package,
)
from src.brahma.safe_water import SafeWaterBrahmaEngine, SafeWaterRequest
import src.council.trusted_pr_observation as tpo
import tests.test_brahma_safe_water_contract as btc


ROOT = Path(__file__).resolve().parents[1]
ANCHOR_FIXTURE = (
    ROOT / "tests/fixtures/controller/cycle68-pr28-safety-provenance.json"
)


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode() + b"\n"


def initial_journal() -> dict[str, object]:
    return {
        "entries": [], "generation": 0, "head_sha256": tpo._EMPTY_HEAD,
        "schema_version": "project-om.controller-journal.v2",
        "state_id": tpo.STATE_ID,
    }


class ExternalMonotonicFixture:
    """Test-only CAS model; never installed in the production path."""

    def __init__(self) -> None:
        self.generation = 0
        self.head = tpo._EMPTY_HEAD
        self.seen: set[str] = set()

    def reset(self) -> None:
        self.generation = 0
        self.head = tpo._EMPTY_HEAD
        self.seen.clear()

    def cas(self, previous_generation, previous_head, next_generation,
            next_head, digest, kind):
        if (
            previous_generation != self.generation
            or previous_head != self.head
            or digest in self.seen
            or next_generation != self.generation + 1
        ):
            raise ValueError("external authority did not atomically advance exact state")
        self.generation = next_generation
        self.head = next_head
        self.seen.add(digest)


class BrahmaRemoteBindingControllerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if tpo.CONTROLLER_ROOT.exists() or tpo.PRODUCTION_STATE_ROOT.exists():
            raise RuntimeError("fixed controller test paths already exist; refusing overwrite")
        tpo.CONTROLLER_ROOT.mkdir(parents=True, mode=0o700)
        tpo.PRODUCTION_STATE_ROOT.mkdir(parents=True, mode=0o700)
        anchor = ANCHOR_FIXTURE.read_bytes()
        if len(anchor) != tpo.ANCHOR_BYTES or sha256(anchor).hexdigest() != tpo.ANCHOR_SHA256:
            raise RuntimeError("Cycle68 Safety anchor fixture bytes mismatch")
        tpo.CONTROLLER_ANCHOR_FILE.write_bytes(anchor)
        tpo.CONTROLLER_ANCHOR_FILE.chmod(0o600)
        cls.service = ExternalMonotonicFixture()

        cls._authority_tmp = btc.tempfile.TemporaryDirectory(
            prefix="project-om-c68-authority-"
        )
        cls.authority_root = Path(cls._authority_tmp.name)
        original = getattr(btc.BrahmaSafeWaterContractTests, "authority_root", None)
        btc.BrahmaSafeWaterContractTests.authority_root = cls.authority_root
        btc.BrahmaSafeWaterContractTests._materialize_exact_authority()
        if original is not None:
            btc.BrahmaSafeWaterContractTests.authority_root = original

    @classmethod
    def tearDownClass(cls):
        cls._authority_tmp.cleanup()
        shutil.rmtree(tpo.PRODUCTION_STATE_ROOT, ignore_errors=True)
        shutil.rmtree(tpo.CONTROLLER_ROOT, ignore_errors=True)

    def setUp(self):
        self.service.reset()
        for child in tpo.PRODUCTION_STATE_ROOT.iterdir():
            if child.is_dir():
                shutil.rmtree(child)
            else:
                child.unlink()
        journal = initial_journal()
        seal = {
            "generation": 0, "head_sha256": tpo._EMPTY_HEAD,
            "state_id": tpo.STATE_ID,
        }
        for name, content in (
            ("journal.json", canonical(journal)),
            ("seal.json", canonical(seal)), ("journal.lock", b""),
        ):
            path = tpo.PRODUCTION_STATE_ROOT / name
            path.write_bytes(content); path.chmod(0o600)
        (tpo.PRODUCTION_STATE_ROOT / "revoked").mkdir(mode=0o700)
        self.write_observation()
        self.evidence = load_evidence_package(
            ROOT, authority_repository_root=self.authority_root
        )

    def write_observation(self, **changes: object) -> None:
        payload = tpo._expected(fresh=True)
        payload["accessed_at"] = (
            datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
        )
        payload.update(changes)
        tpo.CONTROLLER_OBSERVATION_FILE.write_bytes(canonical(payload))
        tpo.CONTROLLER_OBSERVATION_FILE.chmod(0o600)

    def load(self, *, test_authority: bool = False) -> AuthenticatedEvidencePackage:
        if not test_authority:
            return load_authenticated_evidence_package(
                ROOT, authority_repository_root=self.authority_root
            )
        with patch.object(tpo, "_external_cas", self.service.cas):
            return load_authenticated_evidence_package(
                ROOT, authority_repository_root=self.authority_root
            )

    def fork_verification(self, package: AuthenticatedEvidencePackage) -> dict[str, str]:
        """Verify inherited objects in a real child without sharing conclusions."""

        read_fd, write_fd = os.pipe()
        child_pid = os.fork()
        if child_pid == 0:
            os.close(read_fd)
            outcome: dict[str, str] = {}
            for name, operation in (
                ("observation", lambda: tpo.verify_observation_receipt(
                    package.observation
                )),
                ("package", lambda: verify_authenticated_evidence_package(package)),
            ):
                try:
                    operation()
                    outcome[name] = "accepted"
                except Exception as exc:
                    outcome[name] = f"rejected:{type(exc).__name__}:{exc}"
            os.write(write_fd, canonical(outcome))
            os.close(write_fd)
            os._exit(0)
        os.close(write_fd)
        payload = bytearray()
        while True:
            chunk = os.read(read_fd, 65536)
            if not chunk:
                break
            payload.extend(chunk)
        os.close(read_fd)
        waited, status = os.waitpid(child_pid, 0)
        self.assertEqual(waited, child_pid)
        self.assertEqual(status, 0)
        return json.loads(payload)

    def test_analytical_test_double_native_control(self):
        package = self.load(test_authority=True)
        self.assertEqual(package.observation.authentication_state, tpo.AUTHENTICATED_STATE)
        self.assertEqual(package.observation.head, tpo.HEAD_REVISION)
        blueprint = SafeWaterBrahmaEngine(
            code_revision=self.evidence.code_revision
        ).plan_authenticated(SafeWaterRequest("REQ:WAT:C68:CONTROL"), package)
        self.assertEqual(blueprint.vishnu_status, "REJECTED")
        self.assertEqual(blueprint.mahesh_status, "DIGITAL_ONLY")
        self.assertFalse(blueprint.physical_execution)

    def test_production_fails_closed_without_external_monotonic_authority(self):
        with self.assertRaisesRegex(ValueError, "external monotonic authority"):
            self.load()

    def test_f01_f06_caller_authority_and_state_inputs_reject(self):
        with self.assertRaises(TypeError):
            tpo.TrustedPrObservationVerifier(anchor=object(), state_root=Path("/tmp/x"))
        with self.assertRaises(TypeError):
            tpo.TrustedPrObservationVerifier.production(_state_root=Path("/tmp/x"))
        with self.assertRaises(TypeError):
            tpo.load_controller_anchor(b"caller", _expected_bytes=6)
        with self.assertRaises(TypeError):
            tpo.AuthenticatedObservationReceipt()
        self.assertFalse(hasattr(tpo, "controller_state_bootstrap_payloads"))

    def test_f07_f11_local_tuple_substitution_rejects(self):
        for name, value in (
            ("authorized_target_revision", "1" * 40),
            ("authorized_target_tree", "2" * 40),
            ("authorized_basis_revision", "3" * 40),
            ("trusted_path_bindings", (("caller.txt", "100644", "4" * 40),)),
        ):
            receipt = load_evidence_package(
                ROOT, authority_repository_root=self.authority_root
            )
            original = getattr(receipt, name)
            object.__setattr__(receipt, name, value)
            try:
                with self.assertRaises((TypeError, ValueError)):
                    tpo.TrustedPrObservationVerifier.production().verify_evidence(receipt)
            finally:
                object.__setattr__(receipt, name, original)

    def test_f02_f13_f14_timestamp_changes_do_not_change_replay_identity(self):
        self.load(test_authority=True)
        time.sleep(1.05)
        self.write_observation()
        with self.assertRaisesRegex(ValueError, "already accepted"):
            self.load(test_authority=True)

    def test_f15_revocation_is_semantic_not_timestamp_keyed(self):
        payload = json.loads(tpo.CONTROLLER_OBSERVATION_FILE.read_bytes())
        semantic = tpo._semantic_digest(payload)
        marker = tpo.PRODUCTION_STATE_ROOT / "revoked" / semantic
        marker.write_text("revoked\n"); marker.chmod(0o600)
        with self.assertRaisesRegex(ValueError, "revoked"):
            self.load(test_authority=True)
        marker.unlink()
        time.sleep(1.05); self.write_observation()
        with self.assertRaises((TypeError, ValueError)):
            self.load(test_authority=True)

    def test_pr28_retained_coordinated_journal_and_seal_rollback_rejects(self):
        journal0 = (tpo.PRODUCTION_STATE_ROOT / "journal.json").read_bytes()
        seal0 = (tpo.PRODUCTION_STATE_ROOT / "seal.json").read_bytes()
        self.load(test_authority=True)
        (tpo.PRODUCTION_STATE_ROOT / "journal.json").write_bytes(journal0)
        (tpo.PRODUCTION_STATE_ROOT / "seal.json").write_bytes(seal0)
        with self.assertRaisesRegex(ValueError, "did not atomically advance"):
            self.load(test_authority=True)

    def test_f17_deleted_and_reprovisioned_local_state_rejects(self):
        self.load(test_authority=True)
        journal = canonical(initial_journal())
        seal = canonical({
            "generation": 0, "head_sha256": tpo._EMPTY_HEAD,
            "state_id": tpo.STATE_ID,
        })
        for name, content in (("journal.json", journal), ("seal.json", seal)):
            path = tpo.PRODUCTION_STATE_ROOT / name
            path.write_bytes(content); path.chmod(0o600)
        with self.assertRaisesRegex(ValueError, "did not atomically advance"):
            self.load(test_authority=True)

    def test_pr28_retained_alternate_state_root_and_public_bootstrap_reject(self):
        other = Path("/tmp/project-om-c68-unprovisioned-state")
        with self.assertRaises(TypeError):
            tpo.TrustedPrObservationVerifier(
                anchor=tpo.load_controller_anchor(), state_root=other
            )
        self.assertEqual(
            tpo.TrustedPrObservationVerifier.production.__func__.__defaults__, None
        )

    def test_f18_caller_clock_and_f21_composition_inputs_reject(self):
        with self.assertRaises(TypeError):
            tpo.TrustedPrObservationVerifier.production().verify_evidence(
                self.evidence, now=datetime(2020, 1, 1, tzinfo=timezone.utc)
            )
        with self.assertRaises(TypeError):
            load_authenticated_evidence_package(
                ROOT, authority_repository_root=self.authority_root,
                controller_anchor_bytes=b"caller",
                native_connector_observation_bytes=b"caller",
                controller_state_root=Path("/tmp/caller"),
                now=datetime.now(timezone.utc),
            )

    def test_f19_public_receipt_forgery_and_f20_plan_bypass_reject(self):
        forged = object.__new__(tpo.AuthenticatedObservationReceipt)
        object.__setattr__(forged, "semantic_digest", "5" * 64)
        with self.assertRaisesRegex(ValueError, "not issued"):
            tpo.verify_observation_receipt(forged)
        package = object.__new__(AuthenticatedEvidencePackage)
        object.__setattr__(package, "evidence", self.evidence)
        object.__setattr__(package, "observation", forged)
        object.__setattr__(package, "receipt_sha256", "6" * 64)
        with self.assertRaises((TypeError, ValueError)):
            verify_authenticated_evidence_package(package)
        with self.assertRaisesRegex(ValueError, "requires authenticated"):
            SafeWaterBrahmaEngine(
                code_revision=self.evidence.code_revision
            ).plan(SafeWaterRequest("REQ:WAT:C68:BYPASS"), self.evidence)

    def test_cycle67_all_observation_authority_fields_are_issuance_bound(self):
        package = self.load(test_authority=True)
        replacements = {
            "tree": "1" * 40,
            "base": "2" * 40,
            "pull_request": 999,
            "repository_id": 1,
            "content_sha256": "3" * 64,
            "anchor_sha256": "4" * 64,
            "operations_commit": "5" * 40,
            "replay_generation": 999,
            "observed_at": "2000-01-01T00:00:00Z",
        }
        rejected = 0
        for field, replacement in replacements.items():
            with self.subTest(field=field):
                original = getattr(package.observation, field)
                original_digest = package.receipt_sha256
                object.__setattr__(package.observation, field, replacement)
                object.__setattr__(
                    package, "receipt_sha256",
                    sha256(canonical(_authenticated_payload(package))).hexdigest(),
                )
                with self.assertRaisesRegex(ValueError, "not controller-issued"):
                    verify_authenticated_evidence_package(package)
                rejected += 1
                object.__setattr__(package.observation, field, original)
                object.__setattr__(package, "receipt_sha256", original_digest)
        self.assertEqual(rejected, 9)
        verify_authenticated_evidence_package(package)

    def test_cycle67_fresh_package_wrapper_is_not_controller_issued(self):
        package = self.load(test_authority=True)
        wrapper = object.__new__(AuthenticatedEvidencePackage)
        object.__setattr__(wrapper, "evidence", package.evidence)
        object.__setattr__(wrapper, "observation", package.observation)
        object.__setattr__(
            wrapper, "receipt_sha256",
            sha256(canonical(_authenticated_payload(wrapper))).hexdigest(),
        )
        with self.assertRaisesRegex(ValueError, "not controller-issued"):
            verify_authenticated_evidence_package(wrapper)
        verify_authenticated_evidence_package(package)

    @unittest.skipUnless(hasattr(os, "fork"), "requires POSIX fork")
    def test_cycle68_parent_receipts_reject_in_repeated_fork_children(self):
        package = self.load(test_authority=True)
        for fork_index in range(3):
            with self.subTest(fork_index=fork_index):
                outcome = self.fork_verification(package)
                self.assertTrue(outcome["observation"].startswith("rejected:"))
                self.assertTrue(outcome["package"].startswith("rejected:"))
        verify_authenticated_evidence_package(package)

    @unittest.skipUnless(hasattr(os, "fork"), "requires POSIX fork")
    def test_cycle68_child_local_test_double_issuance_is_valid(self):
        read_fd, write_fd = os.pipe()
        child_pid = os.fork()
        if child_pid == 0:
            os.close(read_fd)
            try:
                package = self.load(test_authority=True)
                verify_authenticated_evidence_package(package)
                result = {
                    "accepted": True,
                    "issuer_pid": os.getpid(),
                    "parent_pid": os.getppid(),
                }
            except Exception as exc:
                result = {
                    "accepted": False,
                    "detail": f"{type(exc).__name__}:{exc}",
                }
            os.write(write_fd, canonical(result))
            os.close(write_fd)
            os._exit(0)
        os.close(write_fd)
        payload = bytearray()
        while True:
            chunk = os.read(read_fd, 65536)
            if not chunk:
                break
            payload.extend(chunk)
        os.close(read_fd)
        waited, status = os.waitpid(child_pid, 0)
        self.assertEqual(waited, child_pid)
        self.assertEqual(status, 0)
        result = json.loads(payload)
        self.assertTrue(result.get("accepted"), result)
        self.assertNotEqual(result["issuer_pid"], result["parent_pid"])

    def test_cycle68_no_public_registry_reset_or_issuance_api(self):
        import src.brahma.evidence_adapter as evidence_adapter

        self.assertFalse(hasattr(tpo, "reset_issuance_registries"))
        self.assertFalse(hasattr(tpo, "issue_observation_receipt"))
        self.assertFalse(hasattr(evidence_adapter, "reset_authenticated_packages"))
        self.assertFalse(hasattr(evidence_adapter, "issue_authenticated_package"))

    def test_retained_schema_and_identity_drift_matrix_rejects(self):
        mutations = [
            ("repository", "attacker/Project-Om"), ("repository_id", 1),
            ("repository_id", True), ("repository_id", str(tpo.REPOSITORY_ID)),
            ("pull_request", 25), ("pull_request", 0), ("pull_request", -1),
            ("pull_request", True), ("pull_request", str(tpo.PULL_REQUEST)),
            ("head", "1" * 40), ("tree", "2" * 40), ("parent", "3" * 40),
            ("state", "closed"), ("draft", False), ("merged", True),
            ("commits", 1.0), ("changed_files", 8.0),
            ("connector", "caller"), ("ci_claim", "PASS"),
            ("schema_version", "attacker.v1"), ("workflow_runs", ["claimed"]),
        ]
        rejected = 0
        for key, value in mutations:
            with self.subTest(key=key, value=value):
                self.write_observation(**{key: value})
                with self.assertRaises((TypeError, ValueError)):
                    self.load()
                rejected += 1
        self.assertEqual(rejected, 21)

    def test_four_source_bodies_remain_unavailable_unverified(self):
        self.assertEqual(
            tpo._expected(fresh=True)["source_body_limit"],
            {"count": 4, "state": "UNAVAILABLE_UNVERIFIED"},
        )


if __name__ == "__main__":
    unittest.main()
