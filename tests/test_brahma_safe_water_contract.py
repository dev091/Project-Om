"""Cycle 51 safe-water contract controls and exact fail-open regressions."""

from dataclasses import replace
from decimal import Decimal
from hashlib import sha256
import unittest

from src.brahma.evidence_adapter import EvidencePackageReceipt, validate_evidence_package
from src.brahma.resources import (
    QuantityKind,
    QuantityLabel,
    QuantityStatus,
    ResourceLedger,
    ResourceQuantity,
    SystemBoundary,
)
from src.brahma.safe_water import (
    Applicability,
    SafeWaterBrahmaEngine,
    SafeWaterNode,
    SafeWaterRequest,
)
from src.brahma.schemas import (
    BrahmaResearchBlueprint,
    BrahmaResearchRequest,
    CandidatePathway,
    DecompositionNode,
    EvidenceState,
)
from tests import test_pna_contract as pna_tests


class BrahmaSafeWaterContractTests(unittest.TestCase):
    REVISION = "d2800e79b6cea92058e587e860553d44f3442fcf"
    PACKAGE = b'{"package":"cycle51-safe-water","scope":"digital-only"}'

    def setUp(self):
        pna = pna_tests.PNAContractTests()
        self.report = pna.validate_valid()
        self.receipt = validate_evidence_package(
            package_id="PKG:WAT:C51:v1",
            package_bytes=self.PACKAGE,
            package_sha256=sha256(self.PACKAGE).hexdigest(),
            source_revision=self.REVISION,
            pna_report=self.report,
            claim_ids=("CLM:WAT:ANALYTICAL:v1",),
            source_ids=(*self.report.source_binding_ids, "SRC:WAT:TRANSCRIPTION:v1"),
            assumption_ids=("ASM:WAT:EXISTING_FEEDSTOCK:v1",),
            contradiction_ids=("CTR:WAT:SOURCE_BODY:v1",),
        )

    def quantity(self, **changes):
        values = {
            "quantity_id": "QTY:WAT:TEST:v1",
            "kind": QuantityKind.INPUT_MASS,
            "status": QuantityStatus.KNOWN,
            "value": Decimal("1"),
            "unit": "g",
            "boundary_id": "BOUNDARY:WAT:TEST:v1",
            "label": QuantityLabel.MODEL_OUTPUT,
            "uncertainty": "bounded test uncertainty",
            "falsifier": "reject if arithmetic disagrees",
            "evidence_receipt_sha256": self.receipt.receipt_sha256,
        }
        values.update(changes)
        return ResourceQuantity(**values)

    def test_receipt_is_validator_issued_and_binds_exact_bytes(self):
        with self.assertRaises(TypeError):
            EvidencePackageReceipt()
        with self.assertRaisesRegex(ValueError, "do not match"):
            validate_evidence_package(
                package_id="PKG:WAT:C51:v1",
                package_bytes=b"tampered",
                package_sha256=sha256(self.PACKAGE).hexdigest(),
                source_revision=self.REVISION,
                pna_report=self.report,
                claim_ids=("CLM:WAT:ANALYTICAL:v1",),
                source_ids=self.report.source_binding_ids,
                assumption_ids=("ASM:WAT:EXISTING_FEEDSTOCK:v1",),
                contradiction_ids=("CTR:WAT:SOURCE_BODY:v1",),
            )
        with self.assertRaises(AttributeError):
            self.receipt.receipt_sha256 = "0" * 64

    def test_valid_blueprint_has_typed_linked_eight_scale_graph(self):
        request = SafeWaterRequest("REQ:WAT:C51:v1")
        blueprint = SafeWaterBrahmaEngine(code_revision=self.REVISION).plan(
            request, self.receipt
        )
        self.assertEqual(len(blueprint.decomposition_graph), 8)
        self.assertEqual(blueprint.evidence_state, EvidenceState.FRONTIER)
        self.assertEqual(blueprint.pathways[0].evidence_receipt, self.receipt)
        self.assertIs(blueprint.resource_ledger, blueprint.pathways[0].resource_ledger)
        for index, node in enumerate(blueprint.decomposition_graph):
            self.assertTrue(node.node_id.startswith("NODE:WAT:"))
            self.assertEqual(node.adapter_receipt_sha256, self.receipt.receipt_sha256)
            self.assertTrue(node.claim_ids and node.source_ids)
            self.assertTrue(node.assumption_ids and node.contradiction_ids)
            if index:
                self.assertEqual(node.parent_id, blueprint.decomposition_graph[index - 1].node_id)
        applicability = {node.applicability for node in blueprint.decomposition_graph}
        self.assertIn(Applicability.NOT_APPLICABLE, applicability)
        self.assertIn(Applicability.UNKNOWN, applicability)
        self.assertNotEqual(Applicability.NOT_APPLICABLE, Applicability.UNKNOWN)
        quantities = blueprint.resource_ledger.quantities
        self.assertTrue(all(item.value is None or isinstance(item.value, Decimal) for item in quantities))
        self.assertFalse(any(item.label is QuantityLabel.MEASUREMENT for item in quantities))
        self.assertTrue(any(item.status is QuantityStatus.UNKNOWN for item in quantities))

    def test_cycle51_exact_fail_open_probes_now_reject(self):
        attacks = (
            lambda: DecompositionNode("arbitrary", "molecular", "water"),
            lambda: CandidatePathway(
                "PATH:WAT:BAD:v1", "bad", "unreceipted", EvidenceState.ENGINEERING_FEASIBLE,
                estimated_energy_j=-1.0,
            ),
            lambda: CandidatePathway(
                "PATH:WAT:NAN:v1", "bad", "unreceipted", EvidenceState.FRONTIER,
                estimated_energy_j=float("nan"),
            ),
            lambda: BrahmaResearchBlueprint(
                BrahmaResearchRequest("validate", "water"), [], [], [], [], [], [],
                EvidenceState.ENGINEERING_FEASIBLE, "0" * 64,
            ),
        )
        for index, attack in enumerate(attacks, 1):
            with self.subTest(index=index), self.assertRaises((TypeError, ValueError)):
                attack()

    def test_quantity_domain_and_provenance_attacks_reject(self):
        attacks = (
            lambda: self.quantity(value=Decimal("-1")),
            lambda: self.quantity(value=Decimal("NaN")),
            lambda: self.quantity(value=Decimal("Infinity")),
            lambda: self.quantity(unit=""),
            lambda: self.quantity(status=QuantityStatus.UNKNOWN, value=Decimal("0")),
            lambda: self.quantity(evidence_receipt_sha256="0" * 64),
            lambda: self.quantity(label=QuantityLabel.MEASUREMENT),
            lambda: self.quantity(
                kind=QuantityKind.MINIMUM_ELECTRICITY,
                value=Decimal("285.830"),
                unit="kJ",
                label=QuantityLabel.MODEL_OUTPUT,
            ),
        )
        for index, attack in enumerate(attacks, 1):
            with self.subTest(index=index), self.assertRaises((TypeError, ValueError)):
                attack()

    def test_missing_feedstock_and_ambiguous_unknowns_reject(self):
        boundary = SystemBoundary(
            "BOUNDARY:WAT:TEST:v1", "digital test", ("mass",), ("equipment",)
        )
        with self.assertRaisesRegex(ValueError, "missing required H2/O2"):
            ResourceLedger(
                "LEDGER:WAT:BAD:v1",
                boundary,
                (self.quantity(),),
                self.receipt.receipt_sha256,
            )
        with self.assertRaisesRegex(ValueError, "requires explicit existing H2 and O2"):
            SafeWaterRequest("REQ:WAT:BAD:v1", feedstocks=("H2",))
        with self.assertRaisesRegex(ValueError, "digital-only"):
            SafeWaterRequest("REQ:WAT:PHYSICAL:v1", physical_execution=True)
        with self.assertRaisesRegex(ValueError, "distinct"):
            SafeWaterNode(
                "NODE:WAT:COMPONENT:v1",
                "component",
                "UNRESOLVED",
                Applicability.NOT_APPLICABLE,
                None,
                self.receipt.claim_ids,
                self.receipt.source_ids,
                self.receipt.assumption_ids,
                self.receipt.contradiction_ids,
                self.receipt.receipt_sha256,
            )


if __name__ == "__main__":
    unittest.main()
