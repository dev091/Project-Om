"""Stable PNA Phase 1 controls and Cycle 38 G/W regression attacks."""

from copy import deepcopy
from dataclasses import replace
from fractions import Fraction
from hashlib import sha256
import unittest

from src.brahma.pna import (
    ElementAmount,
    ElementIdentity,
    IsotopeState,
    PNAValidationRequest,
    ProcessIdentity,
    ReceiptStatus,
    RunArtifactBinding,
    SourceBinding,
    SpeciesIdentity,
    ValidationReceipt,
    validate_pna_request,
    verify_artifact_bytes,
    verify_source_bytes,
)
from src.brahma.schemas import (
    BrahmaResearchBlueprint,
    BrahmaResearchRequest,
    DecompositionNode,
    EvidenceState,
)
from src.council.evidence import (
    ClaimLedger,
    ClaimRecord,
    EvidenceGrade,
    EvidenceModality,
    SourceRecord,
    SupportRecord,
)
from src.simulation.water_reference import BenchmarkValidationError, evaluate, load_manifest


class PNAContractTests(unittest.TestCase):
    ARTIFACT_PAYLOAD = b"cycle39-typed-pna-contract"

    def valid_request(self) -> PNAValidationRequest:
        elements = (
            ElementIdentity("EL:H", "H", "hydrogen", 1),
            ElementIdentity("EL:O", "O", "oxygen", 8),
        )
        species = (
            SpeciesIdentity(
                "SP:H2:GAS", "H2", "gas", "reactant", Fraction(-1), 0,
                (ElementAmount("EL:H", 2),), 2,
            ),
            SpeciesIdentity(
                "SP:O2:GAS", "O2", "gas", "reactant", Fraction(-1, 2), 0,
                (ElementAmount("EL:O", 2),), 16,
            ),
            SpeciesIdentity(
                "SP:H2O:LIQUID", "H2O", "liquid", "product", Fraction(1), 0,
                (ElementAmount("EL:H", 2), ElementAmount("EL:O", 1)), 10,
            ),
        )
        return PNAValidationRequest(
            benchmark_id="water-reference-1mol-v1",
            elements=elements,
            species=species,
            isotope_state=IsotopeState(),
            process=ProcessIdentity(),
            sources=(
                SourceBinding(
                    "SRC:PNA:CIAAW:2024",
                    "https://ciaaw.org/atomic-weights.htm",
                    "2026-09-11",
                    content_hash_status="EXPLICITLY_UNAVAILABLE",
                    retrieval_authenticated=True,
                ),
            ),
            artifact=RunArtifactBinding(
                "20260911T230822Z-scicomp-pna-contract",
                "/root/c39_pna_contract_impl",
                "tests/test_pna_contract.py",
                sha256(self.ARTIFACT_PAYLOAD).hexdigest(),
                "7ff36f13825f40adbd424b4e1eaa691b32e1b982",
            ),
        )

    def test_valid_analytical_water_control_has_separate_non_boolean_receipts(self):
        report = validate_pna_request(
            self.valid_request(), artifact_payload=self.ARTIFACT_PAYLOAD
        )
        self.assertEqual(report.element_balance.status, ReceiptStatus.PASS)
        self.assertEqual(report.charge_balance.status, ReceiptStatus.PASS)
        self.assertEqual(report.isotope_identity.status, ReceiptStatus.UNRESOLVED)
        self.assertEqual(report.nuclide_balance.status, ReceiptStatus.NOT_EVALUATED)
        self.assertEqual(report.derived_evidence_state, EvidenceState.FRONTIER)
        self.assertFalse(report.physical_execution)
        self.assertIn("explicitly unavailable/unverified", report.provenance_binding.basis)
        with self.assertRaisesRegex(TypeError, "not booleans"):
            bool(report.nuclide_balance)
        self.assertFalse(report.nuclide_balance.passed)

    def test_typed_identity_charge_formula_isotope_process_and_binding_reject(self):
        mutations = (
            lambda: ElementIdentity("EL:H", "H", "hydrogen", 8),
            lambda: SpeciesIdentity(
                "SP:H2:GAS", "H2", "gas", "reactant", -1, 0,
                (ElementAmount("EL:H", 1),), 1,
            ),
            lambda: SpeciesIdentity(
                "SP:H2:GAS", "H2", "gas", "reactant", -1, 1,
                (ElementAmount("EL:H", 2),), 2,
            ),
            lambda: IsotopeState(status="UNRESOLVED", mass_number_a=1),
            lambda: ProcessIdentity(nuclear_transformation_claim=True),
            lambda: SourceBinding(
                "SRC:PNA:BAD", "https://ciaaw.org/atomic-weights.htm?alias=1",
                "2026-09-11", content_hash_status="EXPLICITLY_UNAVAILABLE",
            ),
            lambda: RunArtifactBinding("run", "/root/test", "../escape", "0" * 64, "0" * 40),
        )
        for index, mutation in enumerate(mutations, 1):
            with self.subTest(index=index), self.assertRaises((TypeError, ValueError)):
                value = mutation()
                if isinstance(value, SpeciesIdentity):
                    request = self.valid_request()
                    validate_pna_request(
                        PNAValidationRequest(
                            request.benchmark_id,
                            request.elements,
                            (value, *request.species[1:]),
                            request.isotope_state,
                            request.process,
                            request.sources,
                            request.artifact,
                        ),
                        artifact_payload=self.ARTIFACT_PAYLOAD,
                    )

    @staticmethod
    def promoted_pna_ledger(statement, locators):
        claim_id = "CLM:PNA:ATTACK"
        source_ids = ("SRC:PNA:ONE", "SRC:PNA:TWO")
        support_ids = ("SUP:PNA:ONE", "SUP:PNA:TWO")
        return ClaimLedger(
            sources=tuple(
                SourceRecord(source_id, "unverified assertion", locator=locator)
                for source_id, locator in zip(source_ids, locators)
            ),
            claims=(ClaimRecord(
                claim_id, statement, EvidenceGrade.DEMONSTRATED,
                support_ids=support_ids,
                falsification_criteria="Reject if a future check disagrees.",
            ),),
            supports=tuple(
                SupportRecord(support_id, claim_id, source_id, EvidenceModality.OBSERVATION)
                for support_id, source_id in zip(support_ids, source_ids)
            ),
        )

    def test_pna_atk_g01_through_g12_all_reject_without_unexpected_errors(self):
        attacks = (
            ("G01", lambda: BrahmaResearchRequest(
                "validate", "water", {"element": "hydrogen", "atomic_number": 8}
            )),
            ("G02", lambda: BrahmaResearchRequest(
                "validate", "water", {"nuclide": "hydrogen-0", "mass_number": 0}
            )),
            ("G03", lambda: BrahmaResearchRequest(
                "validate", "water", {"isotope_status": "RESOLVED", "isotopes": []}
            )),
            ("G04", lambda: BrahmaResearchRequest(
                "validate ordinary H2O", "water", {"isotopologue": "D2O"}
            )),
            ("G05", lambda: DecompositionNode(
                "water", "molecular", "neutral water", properties={"net_charge_e": -99}
            )),
            ("G06", lambda: BrahmaResearchRequest(
                "chemical synthesis", "water", constraints={"process_class": "nuclear_transmutation"}
            )),
            ("G07", lambda: BrahmaResearchRequest(
                "validate", "water", constraints={
                    "source_id": "SRC:PNA:FAKE", "source_url": "javascript:fake",
                    "content_sha256": "not-a-digest",
                }
            )),
            ("G08", lambda: DecompositionNode(
                "hydrogen", "atomic", "hydrogen", properties={},
                evidence_state=EvidenceState.DEMONSTRATED,
            )),
            ("G09", lambda: BrahmaResearchBlueprint(
                BrahmaResearchRequest("validate", "water"), [], [], [], [], [], [],
                EvidenceState.DEMONSTRATED, "",
            )),
            ("G10", lambda: self.promoted_pna_ledger(
                "Hydrogen has atomic number 1.",
                ("https://physics.nist.gov/value", "https://physics.nist.gov/value?alias=1"),
            )),
            ("G11", lambda: self.promoted_pna_ledger(
                "Water isotopologue identity is exactly resolved.",
                ("https://example.invalid/a", "https://example.invalid/b"),
            )),
            ("G12", lambda: self.promoted_pna_ledger(
                "Hydrogen has atomic number 8.",
                ("https://example.invalid/one", "https://example.invalid/two"),
            )),
        )
        for attack_id, attack in attacks:
            with self.subTest(attack_id=attack_id), self.assertRaises((TypeError, ValueError)):
                attack()

    def test_authenticated_alias_and_element_contradiction_are_independently_rejected(self):
        def source(source_id, locator):
            return SourceRecord(
                source_id,
                "authenticated authoritative retrieval",
                locator=locator,
                accessed_date="2026-09-11",
                content_hash_status="EXPLICITLY_UNAVAILABLE",
                retrieval_authenticated=True,
            )

        claim_id = "CLM:PNA:AUTHENTICATED"
        support_ids = ("SUP:PNA:AUTH:ONE", "SUP:PNA:AUTH:TWO")
        claim = ClaimRecord(
            claim_id,
            "Hydrogen has atomic number 1.",
            EvidenceGrade.FRONTIER,
            support_ids=support_ids,
            falsification_criteria="Reject if evaluated element identity disagrees.",
        )

        def ledger(statement, locators):
            sources = (
                source("SRC:PNA:AUTH:ONE", locators[0]),
                source("SRC:PNA:AUTH:TWO", locators[1]),
            )
            supports = tuple(
                SupportRecord(support_id, claim_id, item.source_id, EvidenceModality.OBSERVATION)
                for support_id, item in zip(support_ids, sources)
            )
            candidate = ClaimRecord(
                claim_id,
                statement,
                EvidenceGrade.FRONTIER,
                support_ids=support_ids,
                falsification_criteria=claim.falsification_criteria,
            )
            return ClaimLedger(sources=sources, claims=(candidate,), supports=supports)

        valid = ledger(
            claim.statement,
            ("https://ciaaw.org/atomic-weights.htm", "https://physics.nist.gov/value"),
        )
        self.assertEqual(valid.claims[0].grade, EvidenceGrade.FRONTIER)
        with self.assertRaisesRegex(ValueError, "alias"):
            ledger(
                claim.statement,
                ("https://physics.nist.gov/value", "https://physics.nist.gov/value?alias=1"),
            )
        with self.assertRaisesRegex(ValueError, "identity contradiction"):
            ledger(
                "Hydrogen has atomic number 8.",
                ("https://ciaaw.org/atomic-weights.htm", "https://physics.nist.gov/value"),
            )

    def test_pna_atk_w01_through_w12_remain_strict_rejections(self):
        manifest = load_manifest()
        attacks = []

        def add(mutate):
            candidate = deepcopy(manifest)
            mutate(candidate)
            attacks.append(candidate)

        add(lambda m: m["reaction"]["species"][0].update(atomic_number=8))
        add(lambda m: m["composition"].update(mass_number=0))
        add(lambda m: m["composition"].update(isotope_status="RESOLVED"))
        add(lambda m: m["reaction"]["species"][2].update(formula="D2O"))
        add(lambda m: m["composition"].update(charge_state="charged_species"))
        add(lambda m: m.update(process_class="nuclear_transmutation"))
        add(lambda m: m["sources"][0].update(source_id="SRC-WAT-999"))
        add(lambda m: m["sources"][0].update(url=m["sources"][0]["url"] + "&alias=1"))
        add(lambda m: m["sources"][0].update(content_sha256="fabricated"))
        add(lambda m: m["claims"][0].update(claim_type="demonstrated"))
        add(lambda m: m["unknowns"].remove("isotopic_composition_and_sample_provenance"))
        add(lambda m: m["boundary"].update(physical_device_present=True))
        for attack_id, candidate in enumerate(attacks, 1):
            with self.subTest(attack_id=f"W{attack_id:02d}"), self.assertRaises(BenchmarkValidationError):
                evaluate(candidate)

    def test_validation_receipt_never_coerces_not_evaluated_to_pass(self):
        receipt = ValidationReceipt(ReceiptStatus.NOT_EVALUATED, "unresolved nuclides")
        self.assertFalse(receipt.passed)
        with self.assertRaises(TypeError):
            bool(receipt)

    def test_bound_bytes_are_verified_and_unavailable_source_hash_stays_unknown(self):
        payload = b"reviewable-pna-artifact"
        binding = RunArtifactBinding(
            "run-id", "/root/test", "artifact.json", sha256(payload).hexdigest(), "0" * 40
        )
        verify_artifact_bytes(binding, payload)
        with self.assertRaisesRegex(ValueError, "do not match"):
            verify_artifact_bytes(binding, b"tampered")
        with self.assertRaisesRegex(ValueError, "explicitly unavailable"):
            verify_source_bytes(self.valid_request().sources[0], b"unbound-live-source")

    def test_unverified_source_or_artifact_cannot_receive_provenance_pass(self):
        request = self.valid_request()
        unauthenticated = replace(
            request,
            sources=(replace(request.sources[0], retrieval_authenticated=False),),
        )
        with self.assertRaisesRegex(ValueError, "not authenticated"):
            validate_pna_request(
                unauthenticated, artifact_payload=self.ARTIFACT_PAYLOAD
            )
        with self.assertRaises(TypeError):
            validate_pna_request(request)  # type: ignore[call-arg]
        with self.assertRaisesRegex(ValueError, "artifact bytes do not match"):
            validate_pna_request(request, artifact_payload=b"tampered")

    def test_available_source_digest_requires_and_verifies_source_bytes(self):
        source_payload = b"authenticated-source-response"
        source = SourceBinding(
            "SRC:PNA:CIAAW:HASHED",
            "https://ciaaw.org/atomic-weights.htm",
            "2026-09-11",
            content_sha256=sha256(source_payload).hexdigest(),
            retrieval_authenticated=True,
        )
        request = replace(self.valid_request(), sources=(source,))
        report = validate_pna_request(
            request,
            artifact_payload=self.ARTIFACT_PAYLOAD,
            source_payloads={source.source_id: source_payload},
        )
        self.assertTrue(report.provenance_binding.passed)
        self.assertIn("source bytes verified", report.provenance_binding.basis)
        with self.assertRaisesRegex(ValueError, "required for digest verification"):
            validate_pna_request(request, artifact_payload=self.ARTIFACT_PAYLOAD)
        with self.assertRaisesRegex(ValueError, "source bytes do not match"):
            validate_pna_request(
                request,
                artifact_payload=self.ARTIFACT_PAYLOAD,
                source_payloads={source.source_id: b"tampered"},
            )


if __name__ == "__main__":
    unittest.main()
