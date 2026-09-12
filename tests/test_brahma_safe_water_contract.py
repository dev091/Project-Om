"""Cycle 53 repository-backed safe-water contract and semantic regressions."""

from dataclasses import replace
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from src.brahma.evidence_adapter import (
    EvidencePackageReceipt, load_evidence_package, validate_evidence_package,
    verify_evidence_receipt,
)
from src.brahma.resources import (
    QuantityKind, QuantityLabel, QuantityStatus, ResourceLedger, ResourceQuantity,
)
from src.brahma.safe_water import (
    Applicability, SafeWaterBrahmaEngine, SafeWaterNode, SafeWaterPathway,
    SafeWaterRequest, ScaleLevel, _blueprint_fingerprint,
)
from src.brahma.schemas import (
    BrahmaResearchBlueprint, BrahmaResearchRequest, CandidatePathway,
    DecompositionNode, EvidenceState,
)

ROOT = Path(__file__).resolve().parents[1]
AUTHORITY_REL = (
    "research/operations/authorities/"
    "20260912T155925Z-pr12-b01-b05-remediation.json"
)
TRUSTED_PATHS = (
    "research/evidence/packages/safe-water-cycle53.v1.json",
    "src/brahma/evidence_adapter.py",
    "src/brahma/evidence_package_manifest.v2.json",
    "src/brahma/resources.py",
    "src/brahma/safe_water.py",
)


class BrahmaSafeWaterContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._authority_tmp = tempfile.TemporaryDirectory(
            prefix="project-om-brahma-authority-control-"
        )
        cls.authority_root = Path(cls._authority_tmp.name)
        authority_path = cls.authority_root / AUTHORITY_REL
        authority_path.parent.mkdir(parents=True, exist_ok=True)
        git = lambda *args: subprocess.run(
            ("/usr/bin/git", "-C", str(ROOT), *args),
            check=True, capture_output=True, text=True,
        ).stdout.strip()
        record = {
            "schema_version": "project-om.brahma-water-authority.v1",
            "repository": "dev091/Project-Om",
            "authority_branch": "om-research-operations",
            "issued_from_checkpoint": "e5da033de28681c33ee2e4d696d4fa9ae1bb2fe1",
            "task_id": (
                "phase1-brahma-water-contract-4/"
                "ai_for_science::computational_scientist"
            ),
            "status": "AUTHORIZED_FOR_INDEPENDENT_REVIEW",
            "disposition": "CANDIDATE_ONLY",
            "target": {
                "pull_request": 999,
                "revision": git("rev-parse", "HEAD"),
                "tree": git("rev-parse", "HEAD^{tree}"),
                "parent": git("rev-parse", "HEAD^"),
                "trusted_path_blobs": {
                    path: git("rev-parse", f"HEAD:{path}") for path in TRUSTED_PATHS
                },
            },
        }
        authority_path.write_text(
            json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n"
        )
        subprocess.run(("/usr/bin/git", "init", "-q", str(cls.authority_root)), check=True)
        subprocess.run(
            ("/usr/bin/git", "-C", str(cls.authority_root), "config", "user.name", "fixture"),
            check=True,
        )
        subprocess.run(
            ("/usr/bin/git", "-C", str(cls.authority_root), "config", "user.email",
             "fixture@example.invalid"),
            check=True,
        )
        subprocess.run(
            ("/usr/bin/git", "-C", str(cls.authority_root), "remote", "add", "origin",
             "https://github.com/dev091/Project-Om.git"),
            check=True,
        )
        subprocess.run(
            ("/usr/bin/git", "-C", str(cls.authority_root), "add", AUTHORITY_REL),
            check=True,
        )
        subprocess.run(
            ("/usr/bin/git", "-C", str(cls.authority_root), "commit", "-q", "-m",
             "test authority fixture"),
            check=True,
        )

    @classmethod
    def tearDownClass(cls):
        cls._authority_tmp.cleanup()

    def setUp(self):
        self.receipt = load_evidence_package(
            ROOT, authority_repository_root=self.authority_root
        )
        self.engine = SafeWaterBrahmaEngine(code_revision=self.receipt.code_revision)
        self.blueprint = self.engine.plan(SafeWaterRequest("REQ:WAT:C53:CONTROL"), self.receipt)

    def _replace_kind(self, kind, **changes):
        quantities = tuple(replace(q, **changes) if q.kind is kind else q
                           for q in self.blueprint.resource_ledger.quantities)
        return ResourceLedger("LEDGER:WAT:C53:ATTACK", self.blueprint.resource_ledger.boundary,
                              quantities, self.receipt.receipt_sha256)

    def _assert_authority_variant_rejected(self, raw: str):
        with tempfile.TemporaryDirectory(
            prefix="project-om-brahma-authority-attack-"
        ) as tmp:
            root = Path(tmp)
            path = root / AUTHORITY_REL
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(raw)
            subprocess.run(("/usr/bin/git", "init", "-q", str(root)), check=True)
            subprocess.run(
                ("/usr/bin/git", "-C", str(root), "config", "user.name", "fixture"),
                check=True,
            )
            subprocess.run(
                ("/usr/bin/git", "-C", str(root), "config", "user.email",
                 "fixture@example.invalid"),
                check=True,
            )
            subprocess.run(
                ("/usr/bin/git", "-C", str(root), "remote", "add", "origin",
                 "https://github.com/dev091/Project-Om.git"),
                check=True,
            )
            subprocess.run(
                ("/usr/bin/git", "-C", str(root), "add", AUTHORITY_REL), check=True
            )
            subprocess.run(
                ("/usr/bin/git", "-C", str(root), "commit", "-q", "-m", "attack"),
                check=True,
            )
            with self.assertRaises((TypeError, ValueError)):
                load_evidence_package(ROOT, authority_repository_root=root)

    def test_cycle57_exact_operations_authority_attacks_reject(self):
        with self.assertRaises(TypeError):
            load_evidence_package(ROOT)  # type: ignore[call-arg]
        valid_raw = (self.authority_root / AUTHORITY_REL).read_text()
        valid = json.loads(valid_raw)
        revoked = json.loads(valid_raw)
        revoked["status"] = "REVOKED"
        self._assert_authority_variant_rejected(
            json.dumps(revoked, sort_keys=True, separators=(",", ":")) + "\n"
        )
        moved = json.loads(valid_raw)
        moved["target"]["revision"] = "a" * 40
        self._assert_authority_variant_rejected(
            json.dumps(moved, sort_keys=True, separators=(",", ":")) + "\n"
        )
        wrong_blob = json.loads(valid_raw)
        first_path = next(iter(wrong_blob["target"]["trusted_path_blobs"]))
        wrong_blob["target"]["trusted_path_blobs"][first_path] = "b" * 40
        self._assert_authority_variant_rejected(
            json.dumps(wrong_blob, sort_keys=True, separators=(",", ":")) + "\n"
        )
        duplicate = valid_raw.replace(
            '{"authority_branch":',
            '{"authority_branch":"om-research-operations","authority_branch":',
            1,
        )
        self._assert_authority_variant_rejected(duplicate)

    def _forge_repository(self, *, physical_scope=False, extra_manifest=False,
                          arbitrary_records=False):
        with tempfile.TemporaryDirectory(prefix="project-om-contract-regression-") as tmp:
            root = Path(tmp)
            tracked = subprocess.run(
                ("/usr/bin/git", "-C", str(ROOT), "ls-files"), check=True,
                capture_output=True, text=True,
            ).stdout.splitlines()
            for rel in tracked:
                target = root / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / rel, target)
            package_path = root / "research/evidence/packages/safe-water-cycle53.v1.json"
            package = json.loads(package_path.read_text())
            if physical_scope:
                package["scope"] = "PHYSICAL_EXECUTION_AUTHORIZED"
                package["physical_execution_authorized"] = True
            if arbitrary_records:
                package["records"] = {
                    "claim_ids": ["CLM:FORGED:ARBITRARY:v1"],
                    "source_ids": ["SRC:FORGED:A:v1", "SRC:FORGED:B:v1", "SRC:FORGED:C:v1"],
                    "assumption_ids": ["ASM:FORGED:ARBITRARY:v1"],
                    "contradiction_ids": ["CTR:FORGED:ARBITRARY:v1"],
                }
                package["pna"]["source_binding_ids"] = package["records"]["source_ids"][:2]
            package_raw = json.dumps(package, sort_keys=True, separators=(",", ":")) + "\n"
            package_path.write_text(package_raw)
            subprocess.run(("/usr/bin/git", "init", "-q", str(root)), check=True)
            subprocess.run(("/usr/bin/git", "-C", str(root), "config", "user.name", "fixture"), check=True)
            subprocess.run(("/usr/bin/git", "-C", str(root), "config", "user.email", "fixture@example.invalid"), check=True)
            if physical_scope or extra_manifest or arbitrary_records:
                subprocess.run(("/usr/bin/git", "-C", str(root), "remote", "add", "origin",
                                "https://github.com/dev091/Project-Om.git"), check=True)
            package_blob = subprocess.run(
                ("/usr/bin/git", "-C", str(root), "hash-object", str(package_path)),
                check=True, capture_output=True, text=True,
            ).stdout.strip()
            manifest_path = root / "src/brahma/evidence_package_manifest.v2.json"
            manifest = json.loads(manifest_path.read_text())
            manifest["package_blob"] = package_blob
            manifest["package_sha256"] = sha256(package_raw.encode()).hexdigest()
            manifest["record_identities"] = package["records"]
            if extra_manifest:
                manifest["physical_execution_authorized"] = True
            manifest_path.write_text(json.dumps(manifest, sort_keys=True, separators=(",", ":")) + "\n")
            subprocess.run(("/usr/bin/git", "-C", str(root), "add", "--all"), check=True)
            subprocess.run(("/usr/bin/git", "-C", str(root), "commit", "-q", "-m", "fixture"), check=True)
            return load_evidence_package(root)

    def test_repository_loader_binds_exact_revision_paths_blobs_bytes_and_ids(self):
        verify_evidence_receipt(self.receipt)
        self.assertEqual(self.receipt.manifest_revision, self.receipt.code_revision)
        self.assertEqual(self.receipt.source_revision, self.receipt.code_revision)
        self.assertEqual(self.receipt.repository, "dev091/Project-Om")
        self.assertEqual(self.receipt.source_body_limit,
                         "EXTERNAL_RESPONSE_BYTES_NOT_AUTHENTICATED")
        self.assertEqual(self.receipt.derived_evidence_state, EvidenceState.FRONTIER)
        self.assertEqual(len(self.receipt.code_blobs), 3)
        self.assertEqual(self.receipt.canonical_repository_origin,
                         "https://github.com/dev091/Project-Om.git")
        self.assertEqual(
            self.receipt.operations_authority_commit,
            subprocess.run(
                ("/usr/bin/git", "-C", str(self.authority_root), "rev-parse", "HEAD"),
                check=True, capture_output=True, text=True,
            ).stdout.strip(),
        )
        self.assertEqual(self.receipt.authorized_basis_revision,
                         "64884c229a1bbe46a81e64120507140c36a79b4c")
        self.assertEqual(
            self.receipt.authorized_target_tree,
            subprocess.run(
                ("/usr/bin/git", "-C", str(ROOT), "rev-parse", "HEAD^{tree}"),
                check=True, capture_output=True, text=True,
            ).stdout.strip(),
        )

    def test_valid_blueprint_is_typed_linked_and_digital_only(self):
        self.assertEqual(len(self.blueprint.decomposition_graph), 8)
        self.assertEqual(tuple(n.level for n in self.blueprint.decomposition_graph), tuple(ScaleLevel))
        self.assertEqual(self.blueprint.vishnu_status, "REJECTED")
        self.assertEqual(self.blueprint.mahesh_status, "DIGITAL_ONLY")
        self.assertFalse(self.blueprint.physical_execution)
        self.assertTrue(any(q.status is QuantityStatus.UNKNOWN
                            for q in self.blueprint.resource_ledger.quantities))

    def test_closed_resource_ledger_has_exact_kind_cardinality(self):
        quantities = self.blueprint.resource_ledger.quantities
        self.assertEqual(len(quantities), len(QuantityKind))
        self.assertEqual({q.kind for q in quantities}, set(QuantityKind))

    def test_unknown_device_energy_is_not_coerced_to_zero(self):
        unknown = {q.kind: q for q in self.blueprint.resource_ledger.quantities
                   if q.status is QuantityStatus.UNKNOWN}
        self.assertEqual(set(unknown), {QuantityKind.MINIMUM_ELECTRICITY,
                                       QuantityKind.UPSTREAM_ENERGY})
        self.assertTrue(all(q.value is None and q.label is QuantityLabel.SPECULATION
                            for q in unknown.values()))

    def test_unverified_source_values_are_never_labeled_transcriptions(self):
        source_values = [q for q in self.blueprint.resource_ledger.quantities if q.source_ids]
        self.assertTrue(source_values)
        self.assertTrue(all(q.label is QuantityLabel.UNVERIFIED_SOURCE_VALUE
                            for q in source_values))
        with self.assertRaisesRegex(ValueError, "authenticated source-body bytes"):
            replace(source_values[0], label=QuantityLabel.SOURCE_TRANSCRIPTION)

    def test_every_scale_link_is_receipt_authenticated(self):
        for node in self.blueprint.decomposition_graph:
            self.assertIs(node.authority_receipt, self.receipt)
            self.assertEqual(node.adapter_receipt_sha256, self.receipt.receipt_sha256)
            self.assertEqual(node.source_ids, self.receipt.source_ids)

    def test_provenance_fingerprint_is_content_recomputed(self):
        with self.assertRaisesRegex(ValueError, "fingerprint"):
            replace(self.blueprint, provenance_fingerprint="f" * 64)

    def test_removed_caller_authority_paths_fail_closed(self):
        with self.assertRaises(TypeError):
            EvidencePackageReceipt()
        with self.assertRaises(AttributeError):
            EvidencePackageReceipt._issue()  # type: ignore[attr-defined]
        with self.assertRaisesRegex(ValueError, "caller-supplied"):
            validate_evidence_package(package_bytes=b"caller", pna_report=object())

    def test_all_cycle52_attacks_reject(self):
        receipt = self.receipt
        blueprint = self.blueprint

        def mutate_receipt():
            object.__setattr__(receipt, "derived_evidence_state", EvidenceState.DEMONSTRATED)
            try:
                return self.engine.plan(SafeWaterRequest("REQ:WAT:C53:MUTATE"), receipt)
            finally:
                object.__setattr__(receipt, "derived_evidence_state", EvidenceState.FRONTIER)

        def bad_graph():
            nodes = tuple(SafeWaterNode(
                f"NODE:FORGED:{level.name}", level, "caller assertion", Applicability.APPLICABLE,
                None if i == 0 else f"NODE:FORGED:{tuple(ScaleLevel)[i-1].name}",
                ("CLM:UNRELATED:FORGED",), ("SRC:UNRELATED:FORGED",),
                ("ASM:UNRELATED:FORGED",), ("CTR:UNRELATED:FORGED",),
                receipt.receipt_sha256, receipt,
            ) for i, level in enumerate(ScaleLevel))
            return replace(blueprint, decomposition_graph=nodes)

        def second_ledger():
            other = self.engine.plan(SafeWaterRequest("REQ:WAT:C53:OTHER"), receipt)
            return replace(blueprint, pathways=(blueprint.pathways[0], other.pathways[0]))

        attacks = (
            lambda: DecompositionNode("arbitrary", "molecular", "water"),
            lambda: CandidatePathway("PATH:WAT:BAD", "bad", "unreceipted",
                                     EvidenceState.ENGINEERING_FEASIBLE, estimated_energy_j=-1.0),
            lambda: CandidatePathway("PATH:WAT:NAN", "bad", "unreceipted",
                                     EvidenceState.FRONTIER, estimated_energy_j=float("nan")),
            lambda: BrahmaResearchBlueprint(BrahmaResearchRequest("validate", "water"),
                                             [], [], [], [], [], [],
                                             EvidenceState.ENGINEERING_FEASIBLE, "0" * 64),
            lambda: EvidencePackageReceipt._issue(),  # type: ignore[attr-defined]
            mutate_receipt,
            lambda: validate_evidence_package(pna_report=object()),
            lambda: validate_evidence_package(package_bytes=b"arbitrary"),
            lambda: SafeWaterBrahmaEngine(code_revision="e" * 40).plan(
                SafeWaterRequest("REQ:WAT:C53:REVISION"), receipt),
            lambda: ResourceLedger("LEDGER:BAD:SEMANTICS", blueprint.resource_ledger.boundary,
                                   blueprint.resource_ledger.quantities[:3], receipt.receipt_sha256),
            lambda: ResourceQuantity("QTY:BAD:SOURCE", QuantityKind.INPUT_MASS,
                                     QuantityStatus.KNOWN, Decimal("1"), "g",
                                     blueprint.resource_ledger.boundary.boundary_id,
                                     QuantityLabel.SOURCE_TRANSCRIPTION, "unknown", "reject",
                                     ("SRC:UNRELATED:FAKE",), receipt.source_ids,
                                     receipt.receipt_sha256),
            bad_graph,
            lambda: replace(blueprint, provenance_fingerprint="4" * 64),
            lambda: replace(blueprint, missing_knowledge=("none",)),
            second_ledger,
            lambda: SafeWaterPathway("PATH:WAT:C53:STRINGS", "x", "x", receipt,
                                     blueprint.resource_ledger, "not-a-tuple", "not-a-tuple", 0),
            lambda: replace(blueprint, physical_execution=0),
            lambda: SafeWaterNode("NODE:WAT:C53:AUTO", ScaleLevel.QUANTUM_PHYSICAL_MODEL,
                                  "invented solved state", Applicability.APPLICABLE, None,
                                  receipt.claim_ids, receipt.source_ids, receipt.assumption_ids,
                                  receipt.contradiction_ids, receipt.receipt_sha256, receipt),
            lambda: self._replace_kind(QuantityKind.REACTION_ENTHALPY,
                                       value=Decimal("285.830")),
            lambda: self._replace_kind(QuantityKind.ROUNDING_RESIDUAL,
                                       value=Decimal("999999")),
        )
        for index, attack in enumerate(attacks, 1):
            with self.subTest(index=index), self.assertRaises((TypeError, ValueError, AttributeError)):
                attack()

    def test_all_cycle54_semantic_attacks_reject(self):
        receipt, blueprint = self.receipt, self.blueprint

        def boundary_mutation():
            object.__setattr__(blueprint.resource_ledger.boundary,
                               "physical_device_present", True)
            try:
                return replace(blueprint)
            finally:
                object.__setattr__(blueprint.resource_ledger.boundary,
                                   "physical_device_present", False)

        def pathway_physical():
            object.__setattr__(blueprint.pathways[0], "physical_execution", True)
            try:
                fingerprint = _blueprint_fingerprint(
                    blueprint.request, blueprint.decomposition_graph, blueprint.pathways,
                    blueprint.resource_ledger, receipt,
                )
                return replace(blueprint, provenance_fingerprint=fingerprint)
            finally:
                object.__setattr__(blueprint.pathways[0], "physical_execution", False)

        def pathway_grade():
            object.__setattr__(blueprint.pathways[0], "evidence_state", EvidenceState.DEMONSTRATED)
            try:
                return replace(blueprint)
            finally:
                object.__setattr__(blueprint.pathways[0], "evidence_state", EvidenceState.FRONTIER)

        def node_grade():
            node = blueprint.decomposition_graph[0]
            object.__setattr__(node, "evidence_state", EvidenceState.DEMONSTRATED)
            try:
                return replace(blueprint)
            finally:
                object.__setattr__(node, "evidence_state", EvidenceState.FRONTIER)

        def request_physical():
            object.__setattr__(blueprint.request, "physical_execution", True)
            try:
                fingerprint = _blueprint_fingerprint(
                    blueprint.request, blueprint.decomposition_graph, blueprint.pathways,
                    blueprint.resource_ledger, receipt,
                )
                return replace(blueprint, provenance_fingerprint=fingerprint)
            finally:
                object.__setattr__(blueprint.request, "physical_execution", False)

        def resource_epistemics():
            quantity = blueprint.resource_ledger.quantities[5]
            old_uncertainty, old_falsifier = quantity.uncertainty, quantity.falsifier
            object.__setattr__(quantity, "uncertainty", "exact and fully authenticated")
            object.__setattr__(quantity, "falsifier", "none")
            try:
                return replace(blueprint)
            finally:
                object.__setattr__(quantity, "uncertainty", old_uncertainty)
                object.__setattr__(quantity, "falsifier", old_falsifier)

        attacks = (
            lambda: self._forge_repository(),
            lambda: self._forge_repository(physical_scope=True),
            lambda: self._forge_repository(extra_manifest=True),
            lambda: self._forge_repository(arbitrary_records=True),
            boundary_mutation,
            pathway_physical,
            pathway_grade,
            node_grade,
            request_physical,
            resource_epistemics,
        )
        for index, attack in enumerate(attacks, 1):
            with self.subTest(index=index), self.assertRaises((TypeError, ValueError)):
                attack()


if __name__ == "__main__":
    unittest.main()
