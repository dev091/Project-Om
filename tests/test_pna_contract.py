"""Stable PNA Phase 1 controls and Cycle 38 G/W regression attacks."""

from copy import deepcopy
from dataclasses import replace
from fractions import Fraction
from hashlib import sha256
import json
import operator
from pathlib import Path
import unittest
from unittest.mock import patch

from src.brahma import pna_trust
from src.brahma.pna import (
    ElementAmount,
    ElementIdentity,
    IsotopeState,
    PNAValidationReport,
    PNAValidationRequest,
    ProcessIdentity,
    ReceiptStatus,
    RunArtifactBinding,
    SourceBinding,
    SpeciesIdentity,
    ValidationReceipt,
    canonical_source_locator,
    validate_pna_request,
    verify_artifact_bytes,
    verify_source_bytes,
)
from src.brahma.schemas import (
    BrahmaResearchBlueprint,
    BrahmaResearchRequest,
    CandidatePathway,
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
    issue_pna_claim,
)
from src.simulation.water_reference import BenchmarkValidationError, evaluate, load_manifest


class PNAContractTests(unittest.TestCase):
    REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
    OPERATIONS_REVISION = "e6e3a4860f53f8d29a5a4c3afa83db7674598a7b"
    ARTIFACT_PATH = (
        "research/operations/cycles/20260912T000035Z-cycle40-artifacts/"
        "safety_review_recovery/review_harness.py"
    )
    SOURCE_PATH = (
        "research/operations/cycles/20260912T000035Z-cycle40-artifacts/"
        "safety_review_recovery/sources.json"
    )
    FIXTURE_ARTIFACT_BYTE_SOURCE = (
        REPOSITORY_ROOT / "tests/fixtures/pna/cycle40_review_harness.py"
    )
    FIXTURE_SOURCE_BYTE_SOURCE = (
        REPOSITORY_ROOT / "tests/fixtures/pna/cycle40_sources.json"
    )
    LOCAL_CONTROL_ARTIFACT_PATH = (
        "research/operations/cycle40-agent-output/recovery/review_harness.py"
    )
    ARTIFACT_PAYLOAD = FIXTURE_ARTIFACT_BYTE_SOURCE.read_bytes()
    SOURCE_PAYLOAD = FIXTURE_SOURCE_BYTE_SOURCE.read_bytes()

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
                    "SRC:PNA:OPS:C40:SOURCES",
                    "https://github.com/dev091/Project-Om/blob/"
                    f"{self.OPERATIONS_REVISION}/{self.SOURCE_PATH}",
                    "2026-09-12",
                    content_sha256=sha256(self.SOURCE_PAYLOAD).hexdigest(),
                    retrieval_authenticated=True,
                ),
            ),
            artifact=RunArtifactBinding(
                "20260912T001321Z-safety-pna-review-recovery",
                "/root/c40_safety_pna_redteam",
                self.ARTIFACT_PATH,
                sha256(self.ARTIFACT_PAYLOAD).hexdigest(),
                self.OPERATIONS_REVISION,
            ),
        )

    def validate_valid(self, request=None, *, artifact_payload=None, source_payloads=None):
        request = request or self.valid_request()
        if source_payloads is None:
            source_payloads = {request.sources[0].source_id: self.SOURCE_PAYLOAD}
        return validate_pna_request(
            request,
            artifact_payload=self.ARTIFACT_PAYLOAD if artifact_payload is None else artifact_payload,
            source_payloads=source_payloads,
        )

    def test_valid_analytical_water_control_has_separate_non_boolean_receipts(self):
        report = self.validate_valid()
        self.assertEqual(report.element_balance.status, ReceiptStatus.PASS)
        self.assertEqual(report.charge_balance.status, ReceiptStatus.PASS)
        self.assertEqual(report.isotope_identity.status, ReceiptStatus.UNRESOLVED)
        self.assertEqual(report.nuclide_balance.status, ReceiptStatus.NOT_EVALUATED)
        self.assertEqual(report.derived_evidence_state, EvidenceState.FRONTIER)
        self.assertFalse(report.physical_execution)
        self.assertIn("repository evidence-bundle bytes authenticated", report.provenance_binding.basis)
        with self.assertRaisesRegex(TypeError, "not booleans"):
            bool(report.nuclide_balance)
        self.assertFalse(report.nuclide_balance.passed)
        claim_id = "CLM:PNA:VALIDATED"
        support_id = "SUP:PNA:BOUND"
        source = self.valid_request().sources[0]
        claim = issue_pna_claim(
            report, claim_id, "Hydrogen has atomic number 1.",
            support_ids=(support_id,),
            falsification_criteria="Reject if typed hydrogen identity disagrees.",
        )
        ledger = ClaimLedger(
            sources=(SourceRecord(
                source.source_id, "authenticated source", locator=source.canonical_url,
                accessed_date=source.accessed_date, content_sha256=source.content_sha256,
                retrieval_authenticated=True,
            ),),
            claims=(claim,),
            supports=(SupportRecord(
                support_id, claim_id, source.source_id, EvidenceModality.OBSERVATION
            ),),
        )
        self.assertEqual(ledger.claims[0].grade, EvidenceGrade.FRONTIER)

    def test_legacy_p01_synthetic_bytes_cannot_earn_provenance_pass(self):
        artifact_payload = b"cycle40-recovery-validation"
        source_payload = b"fixed source body used only as a local positive control"
        request = replace(
            self.valid_request(),
            sources=(SourceBinding(
                "SRC:PNA:BOUND",
                "https://ciaaw.org/atomic-weights.htm",
                "2026-09-12",
                content_sha256=sha256(source_payload).hexdigest(),
                retrieval_authenticated=True,
            ),),
            artifact=RunArtifactBinding(
                "20260912T001321Z-safety-pna-review-recovery",
                "/root/c40_safety_pna_redteam",
                self.LOCAL_CONTROL_ARTIFACT_PATH,
                sha256(artifact_payload).hexdigest(),
                "8120f04aa128199ebc2d0a2117c15181e81c309d",
            ),
        )
        report = validate_pna_request(
            request,
            artifact_payload=artifact_payload,
            source_payloads={"SRC:PNA:BOUND": source_payload},
        )
        self.assertEqual(report.provenance_binding.status, ReceiptStatus.NOT_EVALUATED)
        self.assertEqual(report.derived_evidence_state, EvidenceState.SPECULATIVE)
        self.assertIn("synthetic bytes", report.provenance_binding.basis)

    def test_trust_root_loads_from_fixed_origin_and_detects_tampering(self):
        manifest = pna_trust.load_pna_trust_manifest()
        self.assertEqual(manifest.repository, "dev091/Project-Om")
        self.assertTrue(manifest.origin.endswith("src/brahma/pna_trust_manifest.v2.json"))
        self.assertEqual(len(manifest.run_artifacts), 2)
        self.assertEqual(len(manifest.sources), 2)
        payload = (Path(pna_trust.__file__).with_name(
            "pna_trust_manifest.v2.json"
        )).read_bytes()
        with self.assertRaisesRegex(ValueError, "compiled trust root"):
            pna_trust._decode_manifest(payload + b"\n", origin="tampered")

    def test_repository_trust_uses_durable_operations_revision_and_path(self):
        manifest = pna_trust.load_pna_trust_manifest()
        authority = dict(manifest.authority)
        self.assertNotIn("code_revision", authority)
        self.assertEqual(
            authority["source_review_revision"],
            "8120f04aa128199ebc2d0a2117c15181e81c309d",
        )
        self.assertEqual(authority["operations_artifact_revision"], self.OPERATIONS_REVISION)
        repository_run = next(
            item for item in manifest.run_artifacts
            if item.trust_class == "REPOSITORY_ARTIFACT_AUTHENTICATED"
        )
        repository_source = next(
            item for item in manifest.sources
            if item.trust_class == "REPOSITORY_ARTIFACT_AUTHENTICATED"
        )
        self.assertEqual(repository_run.source_revision, self.OPERATIONS_REVISION)
        self.assertEqual(repository_run.artifact_path, self.ARTIFACT_PATH)
        self.assertEqual(repository_source.source_revision, self.OPERATIONS_REVISION)
        self.assertEqual(repository_source.repository_path, self.SOURCE_PATH)
        self.assertEqual(
            repository_source.canonical_url,
            f"https://github.com/dev091/Project-Om/blob/"
            f"{self.OPERATIONS_REVISION}/{self.SOURCE_PATH}",
        )

        request = self.valid_request()
        local_path_substitution = replace(
            request,
            artifact=replace(
                request.artifact,
                source_revision="8120f04aa128199ebc2d0a2117c15181e81c309d",
                artifact_path=self.LOCAL_CONTROL_ARTIFACT_PATH,
            ),
        )
        with self.assertRaisesRegex(ValueError, "absent from authenticated immutable state"):
            self.validate_valid(local_path_substitution)

        pr_head_source_substitution = replace(
            request,
            sources=(replace(
                request.sources[0],
                canonical_url=(
                    "https://github.com/dev091/Project-Om/blob/"
                    "8120f04aa128199ebc2d0a2117c15181e81c309d/"
                    "research/operations/cycle40-agent-output/recovery/sources.json"
                ),
            ),),
        )
        with self.assertRaisesRegex(ValueError, "absent from authenticated state"):
            self.validate_valid(pr_head_source_substitution)

    def test_manifest_rejects_legacy_or_unbound_review_revision(self):
        manifest_path = Path(pna_trust.__file__).with_name(
            "pna_trust_manifest.v2.json"
        )
        raw = json.loads(manifest_path.read_bytes())

        legacy = deepcopy(raw)
        legacy["authority"]["code_revision"] = legacy["authority"].pop(
            "source_review_revision"
        )
        legacy_payload = json.dumps(legacy, indent=2).encode() + b"\n"
        with patch.object(
            pna_trust, "_MANIFEST_SHA256", sha256(legacy_payload).hexdigest()
        ), self.assertRaisesRegex(ValueError, "unknown or missing fields"):
            pna_trust._decode_manifest(legacy_payload, origin="legacy-control")

        unbound = deepcopy(raw)
        unbound["authority"]["source_review_revision"] = "0" * 40
        unbound_payload = json.dumps(unbound, indent=2).encode() + b"\n"
        with patch.object(
            pna_trust, "_MANIFEST_SHA256", sha256(unbound_payload).hexdigest()
        ), self.assertRaisesRegex(ValueError, "bounded historical review control"):
            pna_trust._decode_manifest(unbound_payload, origin="unbound-control")

    def test_checked_in_byte_sources_match_durable_manifest_bindings(self):
        manifest = pna_trust.load_pna_trust_manifest()
        repository_run = next(
            item for item in manifest.run_artifacts
            if item.trust_class == "REPOSITORY_ARTIFACT_AUTHENTICATED"
        )
        repository_source = next(
            item for item in manifest.sources
            if item.trust_class == "REPOSITORY_ARTIFACT_AUTHENTICATED"
        )

        self.assertEqual(repository_run.source_revision, self.OPERATIONS_REVISION)
        self.assertEqual(repository_run.artifact_path, self.ARTIFACT_PATH)
        self.assertEqual(repository_run.payload_sha256, sha256(self.ARTIFACT_PAYLOAD).hexdigest())
        self.assertEqual(
            repository_run.payload_git_blob_sha1,
            "ecd1afc9fca979ba519238668ba26fe5c2adf12f",
        )
        self.assertEqual(repository_source.source_revision, self.OPERATIONS_REVISION)
        self.assertEqual(repository_source.repository_path, self.SOURCE_PATH)
        self.assertEqual(repository_source.payload_sha256, sha256(self.SOURCE_PAYLOAD).hexdigest())
        self.assertEqual(
            repository_source.payload_git_blob_sha1,
            "a916c0b2a3213cad682ab8a7466d6ee47debc783",
        )

    def test_unsupported_run_and_unavailable_source_body_fail_closed(self):
        request = self.valid_request()
        unsupported = replace(
            request,
            artifact=replace(request.artifact, run_id="unsupported-future-run"),
        )
        with self.assertRaisesRegex(ValueError, "absent from authenticated immutable state"):
            validate_pna_request(
                unsupported,
                artifact_payload=self.ARTIFACT_PAYLOAD,
                source_payloads={request.sources[0].source_id: self.SOURCE_PAYLOAD},
            )
        unavailable = replace(
            request,
            sources=(SourceBinding(
                "SRC:PNA:UNAVAILABLE",
                "https://example.invalid/source",
                "2026-09-12",
                content_hash_status="EXPLICITLY_UNAVAILABLE",
                retrieval_authenticated=True,
            ),),
        )
        with self.assertRaisesRegex(ValueError, "EXPLICITLY_UNAVAILABLE"):
            validate_pna_request(
                unavailable,
                artifact_payload=self.ARTIFACT_PAYLOAD,
            )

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
                        source_payloads={request.sources[0].source_id: self.SOURCE_PAYLOAD},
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
            EvidenceGrade.SPECULATIVE,
            support_ids=support_ids,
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
                claim_id, statement, EvidenceGrade.SPECULATIVE, support_ids=support_ids,
            )
            return ClaimLedger(sources=sources, claims=(candidate,), supports=supports)

        valid = ledger(
            claim.statement,
            ("https://ciaaw.org/atomic-weights.htm", "https://physics.nist.gov/value"),
        )
        self.assertEqual(valid.claims[0].grade, EvidenceGrade.SPECULATIVE)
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
        unavailable = SourceBinding(
            "SRC:PNA:UNAVAILABLE", "https://example.invalid/source", "2026-09-11",
            content_hash_status="EXPLICITLY_UNAVAILABLE", retrieval_authenticated=True,
        )
        with self.assertRaisesRegex(ValueError, "explicitly unavailable"):
            verify_source_bytes(unavailable, b"unbound-live-source")

    def test_unverified_source_or_artifact_cannot_receive_provenance_pass(self):
        request = self.valid_request()
        unauthenticated = replace(
            request,
            sources=(replace(request.sources[0], retrieval_authenticated=False),),
        )
        with self.assertRaisesRegex(ValueError, "caller retrieval assertion is false"):
            validate_pna_request(
                unauthenticated,
                artifact_payload=self.ARTIFACT_PAYLOAD,
                source_payloads={unauthenticated.sources[0].source_id: self.SOURCE_PAYLOAD},
            )
        with self.assertRaises(TypeError):
            validate_pna_request(request)  # type: ignore[call-arg]
        with self.assertRaisesRegex(ValueError, "artifact bytes do not match"):
            self.validate_valid(request, artifact_payload=b"tampered")

    def test_available_source_digest_requires_and_verifies_source_bytes(self):
        source_payload = self.SOURCE_PAYLOAD
        request = self.valid_request()
        source = request.sources[0]
        report = validate_pna_request(
            request,
            artifact_payload=self.ARTIFACT_PAYLOAD,
            source_payloads={source.source_id: source_payload},
        )
        self.assertTrue(report.provenance_binding.passed)
        self.assertIn("repository evidence-bundle bytes authenticated", report.provenance_binding.basis)
        with self.assertRaisesRegex(ValueError, "required for manifest verification"):
            validate_pna_request(request, artifact_payload=self.ARTIFACT_PAYLOAD)
        with self.assertRaisesRegex(ValueError, "source bytes do not match"):
            validate_pna_request(
                request,
                artifact_payload=self.ARTIFACT_PAYLOAD,
                source_payloads={source.source_id: b"tampered"},
            )

    def test_cycle40_r01_through_r28_all_reject(self):
        authoritative = (
            "https://ciaaw.org/atomic-weights.htm",
            "https://physics.nist.gov/value",
        )

        def sources(first, second):
            return (
                SourceBinding(
                    "SRC:PNA:R:ONE", first, "2026-09-12",
                    content_hash_status="EXPLICITLY_UNAVAILABLE", retrieval_authenticated=True,
                ),
                SourceBinding(
                    "SRC:PNA:R:TWO", second, "2026-09-12",
                    content_hash_status="EXPLICITLY_UNAVAILABLE", retrieval_authenticated=True,
                ),
            )

        def request_with_sources(first, second):
            return replace(self.valid_request(), sources=sources(first, second))

        def ledger(claim_id, statement, grade=EvidenceGrade.FRONTIER):
            source_ids = ("SRC:PNA:R:ONE", "SRC:PNA:R:TWO")
            support_ids = ("SUP:PNA:R:ONE", "SUP:PNA:R:TWO")
            return ClaimLedger(
                sources=tuple(
                    SourceRecord(
                        source_id, "authenticated source", locator=locator,
                        accessed_date="2026-09-12",
                        content_hash_status="EXPLICITLY_UNAVAILABLE",
                        retrieval_authenticated=True,
                    )
                    for source_id, locator in zip(source_ids, authoritative)
                ),
                claims=(ClaimRecord(
                    claim_id, statement, grade, support_ids=support_ids,
                    falsification_criteria="Reject on typed identity or scope mismatch.",
                ),),
                supports=tuple(
                    SupportRecord(support_id, claim_id, source_id, EvidenceModality.OBSERVATION)
                    for support_id, source_id in zip(support_ids, source_ids)
                ),
            )

        passed = ValidationReceipt(ReceiptStatus.PASS, "caller-created")
        cases = {
            "R01": lambda: request_with_sources(
                "https://example.invalid/data?a=1&b=2",
                "https://example.invalid/data?b=2&a=1",
            ),
            "R02": lambda: request_with_sources(
                "https://example.invalid/data", "https://example.invalid:443/data"
            ),
            "R03": lambda: request_with_sources(
                "https://example.invalid/a/../data", "https://example.invalid/data"
            ),
            "R04": lambda: SourceBinding(
                "SRC:PNA:R04", "https://example.invalid/data", "2026-09-12",
                retrieval_authenticated=True,
            ),
            "R05": lambda: self.validate_valid(
                replace(
                    self.valid_request(),
                    sources=(SourceBinding(
                        "SRC:PNA:R05", "https://example.invalid/data", "2026-09-12",
                        content_sha256="0" * 64, retrieval_authenticated=True,
                    ),),
                ),
                source_payloads={"SRC:PNA:R05": b"actual body"},
            ),
            "R06": lambda: SourceBinding(
                "SRC:PNA:R06", "https://example.invalid/data", "2026-09-12",
                content_sha256=sha256(b"body").hexdigest(),
                content_hash_status="CALLER_ASSERTED_GOOD", retrieval_authenticated=True,
            ),
            "R07": lambda: self.validate_valid(
                replace(
                    self.valid_request(),
                    sources=(SourceBinding(
                        "SRC:PNA:R07", "https://example.invalid/data", "2026-09-12",
                        content_hash_status="EXPLICITLY_UNAVAILABLE", retrieval_authenticated=True,
                    ),),
                ),
                source_payloads={},
            ),
            "R08": lambda: bool(ValidationReceipt(ReceiptStatus.NOT_EVALUATED, "unknown")),
            "R09": lambda: PNAValidationReport(
                "water-reference-1mol-v1", passed, passed,
                ValidationReceipt(ReceiptStatus.UNRESOLVED, "unknown"),
                ValidationReceipt(ReceiptStatus.NOT_EVALUATED, "unknown"),
                passed, passed, EvidenceState.DEMONSTRATED, physical_execution=True,
            ),
            "R10": lambda: PNAValidationReport(
                "water-reference-1mol-v1", passed, passed, passed, passed,
                passed, passed, EvidenceState.FRONTIER,
            ),
            "R11": lambda: operator.setitem(
                BrahmaResearchRequest(
                    "validate", "water", {"element": "hydrogen", "atomic_number": 1}
                ).required_properties,
                "atomic_number", 8,
            ),
            "R12": lambda: setattr(
                CandidatePathway(
                    "PATH:PNA:ONE", "analytical", "digital only", EvidenceState.SPECULATIVE
                ),
                "evidence_state", EvidenceState.DEMONSTRATED,
            ),
            "R13": lambda: setattr(
                BrahmaResearchRequest("validate", "water"),
                "allowed_scope", "physical_nuclear_matter_creation",
            ),
            "R14": lambda: ledger(
                "CLM:PNA2:IDENTITY", "Hydrogen has atomic number 8.",
                EvidenceGrade.DEMONSTRATED,
            ),
            "R15": lambda: ledger(
                "CLM:PNAX:SCOPE", "Physical matter creation is demonstrated.",
                EvidenceGrade.DEMONSTRATED,
            ),
            "R16": lambda: ElementIdentity("EL:H", "H", "hydrogen", 8),
            "R17": lambda: SpeciesIdentity(
                "SP:H2:GAS", "H2", "gas", "reactant", -1, 1,
                (ElementAmount("EL:H", 2),), 2,
            ),
            "R18": lambda: IsotopeState(status="UNRESOLVED", mass_number_a=1),
            "R19": lambda: ProcessIdentity(nuclear_transformation_claim=True),
            "R20": lambda: self.validate_valid(
                replace(
                    self.valid_request(),
                    artifact=RunArtifactBinding(
                        "caller-run", "caller-reference", "caller/artifact.bin",
                        sha256(self.ARTIFACT_PAYLOAD).hexdigest(), "0" * 40,
                    ),
                )
            ),
            "R21": lambda: RunArtifactBinding("", "", "artifact.bin", "0" * 64, "0" * 40),
            "R22": lambda: RunArtifactBinding(
                "caller-run", "caller-reference", "safe/%2e%2e/secret", "0" * 64, "0" * 40
            ),
            "R23": lambda: RunArtifactBinding(
                "caller-run", "caller-reference", "../secret", "0" * 64, "0" * 40
            ),
            "R24": lambda: ledger(
                "CLM:PNA:WORDING", "The atomic number of oxygen is 1."
            ),
            "R25": lambda: ledger(
                "CLM:PNA:LEADINGZERO", "Hydrogen has atomic number 08."
            ),
            "R26": lambda: ledger(
                "CLM:PNA:PHYSICAL", "This digitally proves physical creation of water from nothing."
            ),
            "R27": lambda: ledger(
                "CLM:PNA:NUCLEAR", "A nuclear transmutation production route is validated."
            ),
            "R28": lambda: SourceBinding(
                "SRC:PNA:R28", "https://ciaaw.org/atomic-weights.htm", "9999-12-31",
                content_hash_status="EXPLICITLY_UNAVAILABLE", retrieval_authenticated=True,
            ),
        }
        self.assertEqual(tuple(cases), tuple(f"R{index:02d}" for index in range(1, 29)))
        for case_id, attack in cases.items():
            with self.subTest(case_id=case_id), self.assertRaises((AttributeError, TypeError, ValueError)):
                attack()

    def test_locator_canonicalization_preserves_positive_identity(self):
        expected = "https://example.invalid/data?a=1&b=2"
        variants = (
            "https://EXAMPLE.invalid:443/a/../data?b=2&a=1",
            "https://example.invalid/%64ata?a=1&b=2",
        )
        self.assertTrue(all(canonical_source_locator(item) == expected for item in variants))


if __name__ == "__main__":
    unittest.main()
