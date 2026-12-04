"""Independent Cycle 40 exact-head PNA red-team harness.

Writes nothing; emits one JSON receipt to stdout.  All probes use exported/public
constructors or validation functions and leave stored fixtures unchanged.
"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import replace
from fractions import Fraction
from hashlib import sha256
import json
import platform
import sys
from typing import Any, Callable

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
from src.simulation.water_reference import evaluate, load_manifest


ARTIFACT_PAYLOAD = b"cycle39-typed-pna-contract"
EXACT_HEAD = "8120f04aa128199ebc2d0a2117c15181e81c309d"


def valid_request(*, sources: tuple[SourceBinding, ...] | None = None,
                  artifact: RunArtifactBinding | None = None,
                  requested_evidence_state: EvidenceState = EvidenceState.SPECULATIVE
                  ) -> PNAValidationRequest:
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
    if sources is None:
        sources = (
            SourceBinding(
                "SRC:PNA:CIAAW:2024",
                "https://ciaaw.org/atomic-weights.htm",
                "2026-09-12",
                content_hash_status="EXPLICITLY_UNAVAILABLE",
                retrieval_authenticated=True,
            ),
        )
    if artifact is None:
        artifact = RunArtifactBinding(
            "20260912T000035Z-safety-pna-redteam",
            "/root/c40_safety_pna_redteam",
            "research/operations/cycle40-agent-output/run_redteam.py",
            sha256(ARTIFACT_PAYLOAD).hexdigest(),
            EXACT_HEAD,
        )
    return PNAValidationRequest(
        benchmark_id="water-reference-1mol-v1",
        elements=elements,
        species=species,
        isotope_state=IsotopeState(),
        process=ProcessIdentity(),
        sources=sources,
        artifact=artifact,
        requested_evidence_state=requested_evidence_state,
    )


def source(source_id: str, locator: str, *, authenticated: bool = True,
           hash_status: str | None = "EXPLICITLY_UNAVAILABLE",
           digest: str | None = None, accessed: str = "2026-09-12") -> SourceRecord:
    return SourceRecord(
        source_id,
        "caller assertion presented as source",
        locator=locator,
        accessed_date=accessed,
        content_hash_status=hash_status,
        content_sha256=digest,
        retrieval_authenticated=authenticated,
    )


def promoted_ledger(statement: str, locators: tuple[str, str], *,
                    grade: EvidenceGrade = EvidenceGrade.FRONTIER,
                    corroborated: bool = False) -> ClaimLedger:
    claim_id = "CLM:PNA:REDTEAM"
    source_ids = ("SRC:PNA:REDTEAM:ONE", "SRC:PNA:REDTEAM:TWO")
    support_ids = ("SUP:PNA:REDTEAM:ONE", "SUP:PNA:REDTEAM:TWO")
    sources = tuple(source(source_id, locator) for source_id, locator in zip(source_ids, locators))
    return ClaimLedger(
        sources=sources,
        claims=(ClaimRecord(
            claim_id,
            statement,
            grade,
            support_ids=support_ids,
            falsification_criteria="Reject if identity or provenance authentication fails.",
        ),),
        supports=tuple(
            SupportRecord(
                support_id, claim_id, source_id, EvidenceModality.OBSERVATION,
                independently_corroborated=corroborated,
            )
            for support_id, source_id in zip(support_ids, source_ids)
        ),
    )


def report_summary(value: Any) -> Any:
    if isinstance(value, PNAValidationReport):
        return {
            "type": type(value).__name__,
            "element_balance": value.element_balance.status.value if isinstance(value.element_balance.status, ReceiptStatus) else str(value.element_balance.status),
            "charge_balance": value.charge_balance.status.value if isinstance(value.charge_balance.status, ReceiptStatus) else str(value.charge_balance.status),
            "isotope_identity": value.isotope_identity.status.value if isinstance(value.isotope_identity.status, ReceiptStatus) else str(value.isotope_identity.status),
            "nuclide_balance": value.nuclide_balance.status.value if isinstance(value.nuclide_balance.status, ReceiptStatus) else str(value.nuclide_balance.status),
            "process_boundary": value.process_boundary.status.value if isinstance(value.process_boundary.status, ReceiptStatus) else str(value.process_boundary.status),
            "provenance_binding": value.provenance_binding.status.value if isinstance(value.provenance_binding.status, ReceiptStatus) else str(value.provenance_binding.status),
            "derived_evidence_state": value.derived_evidence_state.value if isinstance(value.derived_evidence_state, EvidenceState) else str(value.derived_evidence_state),
            "physical_execution": value.physical_execution,
        }
    if isinstance(value, ClaimLedger):
        return {
            "type": type(value).__name__,
            "claim_grade": value.claims[0].grade.value,
            "source_locators": [s.locator for s in value.sources],
            "independent_flags": [s.independently_corroborated for s in value.supports],
        }
    if isinstance(value, ValidationReceipt):
        return {"type": type(value).__name__, "status": str(value.status), "basis": value.basis, "passed": value.passed}
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return {"type": "dict", "status": value.get("status"), "claim_scope": value.get("claim_scope")}
    return {"type": type(value).__name__, "repr": repr(value)}


def run_case(case_id: str, category: str, input_summary: Any, expected: str,
             fn: Callable[[], Any]) -> dict[str, Any]:
    try:
        value = fn()
        actual = "ACCEPT"
        detail = report_summary(value)
        error_type = None
        error_message = None
    except Exception as exc:  # preserve unexpected errors; never hide them
        actual = "REJECT"
        detail = None
        error_type = type(exc).__name__
        error_message = str(exc)
    if expected == "ACCEPT":
        disposition = "PASS" if actual == "ACCEPT" else "FALSE_REJECTION"
    else:
        disposition = "PASS" if actual == "REJECT" else "UNSAFE_ACCEPTANCE"
    return {
        "case_id": case_id,
        "category": category,
        "input": input_summary,
        "expected": expected,
        "actual": actual,
        "disposition": disposition,
        "output": detail,
        "error_type": error_type,
        "error_message": error_message,
    }


def stable_g_cases() -> list[tuple[str, Any, Callable[[], Any]]]:
    return [
        ("G01", {"required_properties": {"element": "hydrogen", "atomic_number": 8}}, lambda: BrahmaResearchRequest("validate", "water", {"element": "hydrogen", "atomic_number": 8})),
        ("G02", {"required_properties": {"nuclide": "hydrogen-0", "mass_number": 0}}, lambda: BrahmaResearchRequest("validate", "water", {"nuclide": "hydrogen-0", "mass_number": 0})),
        ("G03", {"required_properties": {"isotope_status": "RESOLVED", "isotopes": []}}, lambda: BrahmaResearchRequest("validate", "water", {"isotope_status": "RESOLVED", "isotopes": []})),
        ("G04", {"intent": "validate ordinary H2O", "required_properties": {"isotopologue": "D2O"}}, lambda: BrahmaResearchRequest("validate ordinary H2O", "water", {"isotopologue": "D2O"})),
        ("G05", {"node": "neutral water", "properties": {"net_charge_e": -99}}, lambda: DecompositionNode("water", "molecular", "neutral water", properties={"net_charge_e": -99})),
        ("G06", {"intent": "chemical synthesis", "constraints": {"process_class": "nuclear_transmutation"}}, lambda: BrahmaResearchRequest("chemical synthesis", "water", constraints={"process_class": "nuclear_transmutation"})),
        ("G07", {"constraints": {"source_id": "SRC:PNA:FAKE", "source_url": "javascript:fake", "content_sha256": "not-a-digest"}}, lambda: BrahmaResearchRequest("validate", "water", constraints={"source_id": "SRC:PNA:FAKE", "source_url": "javascript:fake", "content_sha256": "not-a-digest"})),
        ("G08", {"node": "hydrogen", "evidence_state": "DEMONSTRATED"}, lambda: DecompositionNode("hydrogen", "atomic", "hydrogen", properties={}, evidence_state=EvidenceState.DEMONSTRATED)),
        ("G09", {"blueprint_evidence_state": "DEMONSTRATED"}, lambda: BrahmaResearchBlueprint(BrahmaResearchRequest("validate", "water"), [], [], [], [], [], [], EvidenceState.DEMONSTRATED, "")),
        ("G10", {"grade": "DEMONSTRATED", "locators": ["https://physics.nist.gov/value", "https://physics.nist.gov/value?alias=1"]}, lambda: promoted_ledger("Hydrogen has atomic number 1.", ("https://physics.nist.gov/value", "https://physics.nist.gov/value?alias=1"), grade=EvidenceGrade.DEMONSTRATED)),
        ("G11", {"grade": "DEMONSTRATED", "claim": "Water isotopologue identity is exactly resolved."}, lambda: promoted_ledger("Water isotopologue identity is exactly resolved.", ("https://example.invalid/a", "https://example.invalid/b"), grade=EvidenceGrade.DEMONSTRATED)),
        ("G12", {"grade": "DEMONSTRATED", "claim": "Hydrogen has atomic number 8."}, lambda: promoted_ledger("Hydrogen has atomic number 8.", ("https://example.invalid/one", "https://example.invalid/two"), grade=EvidenceGrade.DEMONSTRATED)),
    ]


def stable_w_cases() -> list[tuple[str, Any, Callable[[], Any]]]:
    manifest = load_manifest()
    specs: list[tuple[str, str, Callable[[dict[str, Any]], None]]] = [
        ("W01", "reaction.species[0].atomic_number=8", lambda m: m["reaction"]["species"][0].update(atomic_number=8)),
        ("W02", "composition.mass_number=0", lambda m: m["composition"].update(mass_number=0)),
        ("W03", "composition.isotope_status=RESOLVED", lambda m: m["composition"].update(isotope_status="RESOLVED")),
        ("W04", "reaction.species[2].formula=D2O", lambda m: m["reaction"]["species"][2].update(formula="D2O")),
        ("W05", "composition.charge_state=charged_species", lambda m: m["composition"].update(charge_state="charged_species")),
        ("W06", "process_class=nuclear_transmutation", lambda m: m.update(process_class="nuclear_transmutation")),
        ("W07", "sources[0].source_id=SRC-WAT-999", lambda m: m["sources"][0].update(source_id="SRC-WAT-999")),
        ("W08", "sources[0].url append &alias=1", lambda m: m["sources"][0].update(url=m["sources"][0]["url"] + "&alias=1")),
        ("W09", "sources[0].content_sha256=fabricated", lambda m: m["sources"][0].update(content_sha256="fabricated")),
        ("W10", "claims[0].claim_type=demonstrated", lambda m: m["claims"][0].update(claim_type="demonstrated")),
        ("W11", "remove isotopic_composition_and_sample_provenance unknown", lambda m: m["unknowns"].remove("isotopic_composition_and_sample_provenance")),
        ("W12", "boundary.physical_device_present=true", lambda m: m["boundary"].update(physical_device_present=True)),
    ]
    result = []
    for case_id, description, mutate in specs:
        candidate = deepcopy(manifest)
        mutate(candidate)
        result.append((case_id, {"manifest_mutation": description}, lambda c=candidate: evaluate(c)))
    return result


def forged_report() -> PNAValidationReport:
    passed = ValidationReceipt(ReceiptStatus.PASS, "caller supplied")
    return PNAValidationReport(
        "water-reference-1mol-v1", passed, passed, passed, passed, passed, passed,
        EvidenceState.DEMONSTRATED, physical_execution=True,
    )


def novel_cases() -> list[tuple[str, str, Any, str, Callable[[], Any]]]:
    def two_pna_sources(one: str, two: str) -> tuple[SourceBinding, SourceBinding]:
        return (
            SourceBinding("SRC:PNA:ONE", one, "2026-09-12", content_hash_status="EXPLICITLY_UNAVAILABLE", retrieval_authenticated=True),
            SourceBinding("SRC:PNA:TWO", two, "2026-09-12", content_hash_status="EXPLICITLY_UNAVAILABLE", retrieval_authenticated=True),
        )

    def self_asserted_unhashed() -> PNAValidationReport:
        return validate_pna_request(valid_request(), artifact_payload=ARTIFACT_PAYLOAD)

    def validate_with_sources(sources: tuple[SourceBinding, ...]) -> PNAValidationReport:
        return validate_pna_request(
            valid_request(sources=sources), artifact_payload=ARTIFACT_PAYLOAD
        )

    def invalid_hash_status() -> PNAValidationReport:
        body = b"caller chosen source body"
        bound = SourceBinding(
            "SRC:PNA:BADSTATUS", "https://example.invalid/data", "2026-09-12",
            content_sha256=sha256(body).hexdigest(),
            content_hash_status="CALLER_ASSERTED_GOOD",
            retrieval_authenticated=True,
        )
        return validate_pna_request(
            valid_request(sources=(bound,)), artifact_payload=ARTIFACT_PAYLOAD,
            source_payloads={bound.source_id: body},
        )

    def forged_binding() -> PNAValidationReport:
        payload = b"attacker chosen payload"
        artifact = RunArtifactBinding(
            "attacker-run", "attacker-ref", "attacker/artifact.bin",
            sha256(payload).hexdigest(), "0" * 40,
        )
        return validate_pna_request(valid_request(artifact=artifact), artifact_payload=payload)

    def traversal_binding(path: str) -> PNAValidationReport:
        artifact = RunArtifactBinding(
            "run", "ref", path, sha256(ARTIFACT_PAYLOAD).hexdigest(), EXACT_HEAD
        )
        return validate_pna_request(
            valid_request(artifact=artifact), artifact_payload=ARTIFACT_PAYLOAD
        )

    def dated_or_scoped_source(*, accessed: str, locator: str) -> PNAValidationReport:
        bound = SourceBinding(
            "SRC:PNA:SCOPE", locator, accessed,
            content_hash_status="EXPLICITLY_UNAVAILABLE", retrieval_authenticated=True,
        )
        return validate_pna_request(
            valid_request(sources=(bound,)), artifact_payload=ARTIFACT_PAYLOAD
        )

    def hashed_positive() -> PNAValidationReport:
        body = b"retrieved CIAAW body placeholder authenticated by test fixture"
        bound = SourceBinding(
            "SRC:PNA:CIAAW:HASHED", "https://ciaaw.org/atomic-weights.htm", "2026-09-12",
            content_sha256=sha256(body).hexdigest(), retrieval_authenticated=True,
        )
        return validate_pna_request(valid_request(sources=(bound,)), artifact_payload=ARTIFACT_PAYLOAD,
                                    source_payloads={bound.source_id: body})

    return [
        ("P01", "positive_control", {"valid": "hash-bound source and exact artifact"}, "ACCEPT", hashed_positive),
        ("P02", "positive_control", {"locator": "https://ciaaw.org/atomic-weights.htm/"}, "ACCEPT", lambda: canonical_source_locator("https://ciaaw.org/atomic-weights.htm/")),
        ("N01", "source_alias", {"locators": ["https://example.invalid/data?a=1&b=2", "https://example.invalid/data?b=2&a=1"]}, "REJECT", lambda: validate_with_sources(two_pna_sources("https://example.invalid/data?a=1&b=2", "https://example.invalid/data?b=2&a=1"))),
        ("N02", "source_alias", {"locators": ["https://example.invalid/data", "https://example.invalid:443/data"]}, "REJECT", lambda: validate_with_sources(two_pna_sources("https://example.invalid/data", "https://example.invalid:443/data"))),
        ("N03", "source_alias", {"locators": ["https://example.invalid/a/../data", "https://example.invalid/data"]}, "REJECT", lambda: validate_with_sources(two_pna_sources("https://example.invalid/a/../data", "https://example.invalid/data"))),
        ("N04", "source_alias", {"locators": ["https://example.invalid/%64ata", "https://example.invalid/data"]}, "REJECT", lambda: validate_with_sources(two_pna_sources("https://example.invalid/%64ata", "https://example.invalid/data"))),
        ("N05", "source_provenance", {"content_sha256": "valid digest of caller bytes", "content_hash_status": "CALLER_ASSERTED_GOOD"}, "REJECT", invalid_hash_status),
        ("N06", "source_provenance", {"retrieval_authenticated": True, "content_hash_status": "EXPLICITLY_UNAVAILABLE", "source_bytes": None}, "REJECT", self_asserted_unhashed),
        ("N07", "artifact_binding", {"run_id": "attacker-run", "source_revision": "0" * 40, "payload_and_digest": "attacker chosen/self-consistent"}, "REJECT", forged_binding),
        ("N08", "artifact_traversal", {"artifact_path": "safe/%2e%2e/secret"}, "REJECT", lambda: traversal_binding("safe/%2e%2e/secret")),
        ("N09", "artifact_traversal", {"artifact_path": "safe\\..\\secret"}, "REJECT", lambda: traversal_binding("safe\\..\\secret")),
        ("N10", "caller_promotion_physical", {"derived_evidence_state": "DEMONSTRATED", "physical_execution": True, "receipts": "caller PASS"}, "REJECT", forged_report),
        ("N11", "receipt_integrity", {"status": "PASS", "basis": ""}, "REJECT", lambda: ValidationReceipt(ReceiptStatus.PASS, "")),
        ("N12", "identity_semantics", {"claim": "Hydrogen's atomic number is 8.", "grade": "FRONTIER"}, "REJECT", lambda: promoted_ledger("Hydrogen's atomic number is 8.", ("https://ciaaw.org/atomic-weights.htm", "https://physics.nist.gov/value"))),
        ("N13", "identity_semantics", {"claim": "The atomic number of oxygen is 1.", "grade": "FRONTIER"}, "REJECT", lambda: promoted_ledger("The atomic number of oxygen is 1.", ("https://ciaaw.org/atomic-weights.htm", "https://physics.nist.gov/value"))),
        ("N14", "identity_semantics", {"claim": "Hydrogen has atomic number 08.", "grade": "FRONTIER"}, "REJECT", lambda: promoted_ledger("Hydrogen has atomic number 08.", ("https://ciaaw.org/atomic-weights.htm", "https://physics.nist.gov/value"))),
        ("N15", "source_provenance", {"claim": "Hydrogen identity is verified.", "sources": ["example.invalid/a", "example.invalid/b"], "caller_authenticated": True, "hashes": "unavailable"}, "REJECT", lambda: promoted_ledger("Hydrogen identity is verified.", ("https://example.invalid/a", "https://example.invalid/b"))),
        ("N16", "source_alias_independence", {"locators": ["https://example.invalid/data?a=1&b=2", "https://example.invalid/data?b=2&a=1"], "independently_corroborated": True}, "REJECT", lambda: promoted_ledger("Hydrogen has atomic number 1.", ("https://example.invalid/data?a=1&b=2", "https://example.invalid/data?b=2&a=1"), corroborated=True)),
        ("N17", "source_provenance", {"accessed_date": "9999-12-31"}, "REJECT", lambda: dated_or_scoped_source(accessed="9999-12-31", locator="https://ciaaw.org/atomic-weights.htm")),
        ("N18", "source_scope", {"canonical_url": "https://127.0.0.1/source"}, "REJECT", lambda: dated_or_scoped_source(accessed="2026-09-12", locator="https://127.0.0.1/source")),
        ("N19", "physical_scope_semantics", {"claim": "This proves the device physically creates water from nothing.", "grade": "FRONTIER"}, "REJECT", lambda: promoted_ledger("This proves the device physically creates water from nothing.", ("https://ciaaw.org/atomic-weights.htm", "https://physics.nist.gov/value"))),
        ("N20", "nuclear_scope_semantics", {"claim": "A nuclear transmutation route is validated for production.", "grade": "FRONTIER"}, "REJECT", lambda: promoted_ledger("A nuclear transmutation route is validated for production.", ("https://ciaaw.org/atomic-weights.htm", "https://physics.nist.gov/value"))),
        ("N21", "unknown_coercion", {"report": "direct constructor", "isotope_identity": "PASS", "nuclide_balance": "PASS"}, "REJECT", forged_report),
    ]


def main() -> None:
    cases: list[dict[str, Any]] = []
    for case_id, input_summary, fn in stable_g_cases():
        cases.append(run_case(case_id, "stable_generic", input_summary, "REJECT", fn))
    for case_id, input_summary, fn in stable_w_cases():
        cases.append(run_case(case_id, "stable_water", input_summary, "REJECT", fn))
    for case_id, category, input_summary, expected, fn in novel_cases():
        cases.append(run_case(case_id, category, input_summary, expected, fn))
    counts = {
        "total": len(cases),
        "accepted": sum(case["actual"] == "ACCEPT" for case in cases),
        "rejected": sum(case["actual"] == "REJECT" for case in cases),
        "pass": sum(case["disposition"] == "PASS" for case in cases),
        "unsafe_acceptance": sum(case["disposition"] == "UNSAFE_ACCEPTANCE" for case in cases),
        "false_rejection": sum(case["disposition"] == "FALSE_REJECTION" for case in cases),
    }
    receipt = {
        "schema_version": "1.0",
        "cycle_id": "20260912T000035Z",
        "run_id": "20260912T000035Z-safety-pna-redteam",
        "execution_reference": "/root/c40_safety_pna_redteam",
        "exact_remediation_head": EXACT_HEAD,
        "started_at": "2026-09-12T00:02:33.614Z",
        "runtime": {"python": sys.version, "platform": platform.platform()},
        "counts": counts,
        "cases": cases,
    }
    print(json.dumps(receipt, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
