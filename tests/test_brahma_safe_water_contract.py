"""Cycle 53 repository-backed safe-water contract and semantic regressions."""

from dataclasses import replace
from decimal import Decimal
from pathlib import Path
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
    SafeWaterRequest, ScaleLevel,
)
from src.brahma.schemas import (
    BrahmaResearchBlueprint, BrahmaResearchRequest, CandidatePathway,
    DecompositionNode, EvidenceState,
)

ROOT = Path(__file__).resolve().parents[1]


class BrahmaSafeWaterContractTests(unittest.TestCase):
    def setUp(self):
        self.receipt = load_evidence_package(ROOT)
        self.engine = SafeWaterBrahmaEngine(code_revision=self.receipt.code_revision)
        self.blueprint = self.engine.plan(SafeWaterRequest("REQ:WAT:C53:CONTROL"), self.receipt)

    def _replace_kind(self, kind, **changes):
        quantities = tuple(replace(q, **changes) if q.kind is kind else q
                           for q in self.blueprint.resource_ledger.quantities)
        return ResourceLedger("LEDGER:WAT:C53:ATTACK", self.blueprint.resource_ledger.boundary,
                              quantities, self.receipt.receipt_sha256)

    def test_repository_loader_binds_exact_revision_paths_blobs_bytes_and_ids(self):
        verify_evidence_receipt(self.receipt)
        self.assertEqual(self.receipt.manifest_revision, self.receipt.code_revision)
        self.assertEqual(self.receipt.source_revision, self.receipt.code_revision)
        self.assertEqual(self.receipt.repository, "dev091/Project-Om")
        self.assertEqual(self.receipt.source_body_limit,
                         "EXTERNAL_RESPONSE_BYTES_NOT_AUTHENTICATED")
        self.assertEqual(self.receipt.derived_evidence_state, EvidenceState.FRONTIER)
        self.assertEqual(len(self.receipt.code_blobs), 3)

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


if __name__ == "__main__":
    unittest.main()
