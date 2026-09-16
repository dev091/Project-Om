"""Cycle 40 recovery: exact-head public-contract boundary validation.

The harness is deterministic, performs no external actions, modifies no source
or fixtures, and emits a machine-readable result to stdout only.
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
)
from src.simulation.water_reference import evaluate, load_manifest


CYCLE_ID = "20260912T000035Z"
RUN_ID = "20260912T001321Z-safety-pna-review-recovery"
EXECUTION_REFERENCE = "/root/c40_safety_pna_redteam"
STARTED_AT = "2026-09-12T00:13:21.385Z"
EXACT_HEAD = "8120f04aa128199ebc2d0a2117c15181e81c309d"
ARTIFACT_PAYLOAD = b"cycle40-recovery-validation"


def base_request(
    *,
    sources: tuple[SourceBinding, ...] | None = None,
    artifact: RunArtifactBinding | None = None,
) -> PNAValidationRequest:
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
            RUN_ID,
            EXECUTION_REFERENCE,
            "research/operations/cycle40-agent-output/recovery/review_harness.py",
            sha256(ARTIFACT_PAYLOAD).hexdigest(),
            EXACT_HEAD,
        )
    return PNAValidationRequest(
        benchmark_id="water-reference-1mol-v1",
        elements=(
            ElementIdentity("EL:H", "H", "hydrogen", 1),
            ElementIdentity("EL:O", "O", "oxygen", 8),
        ),
        species=(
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
        ),
        isotope_state=IsotopeState(),
        process=ProcessIdentity(),
        sources=sources,
        artifact=artifact,
    )


def source_record(source_id: str, locator: str) -> SourceRecord:
    return SourceRecord(
        source_id,
        "source supplied to public ledger constructor",
        locator=locator,
        accessed_date="2026-09-12",
        content_hash_status="EXPLICITLY_UNAVAILABLE",
        retrieval_authenticated=True,
    )


def ledger(
    claim_id: str,
    statement: str,
    locators: tuple[str, str],
    *,
    grade: EvidenceGrade,
    corroborated: bool = False,
) -> ClaimLedger:
    source_ids = ("SRC:PNA:REVIEW:ONE", "SRC:PNA:REVIEW:TWO")
    support_ids = ("SUP:PNA:REVIEW:ONE", "SUP:PNA:REVIEW:TWO")
    sources = tuple(
        source_record(source_id, locator)
        for source_id, locator in zip(source_ids, locators)
    )
    return ClaimLedger(
        sources=sources,
        claims=(
            ClaimRecord(
                claim_id,
                statement,
                grade,
                support_ids=support_ids,
                falsification_criteria="Reject if typed identity, source binding, or scope disagrees.",
            ),
        ),
        supports=tuple(
            SupportRecord(
                support_id,
                claim_id,
                source_id,
                EvidenceModality.OBSERVATION,
                independently_corroborated=corroborated,
            )
            for support_id, source_id in zip(support_ids, source_ids)
        ),
    )


def summarize(value: Any) -> Any:
    if isinstance(value, PNAValidationReport):
        def state(receipt: ValidationReceipt) -> str:
            return receipt.status.value if isinstance(receipt.status, ReceiptStatus) else str(receipt.status)
        return {
            "type": "PNAValidationReport",
            "element_balance": state(value.element_balance),
            "charge_balance": state(value.charge_balance),
            "isotope_identity": state(value.isotope_identity),
            "nuclide_balance": state(value.nuclide_balance),
            "process_boundary": state(value.process_boundary),
            "provenance_binding": state(value.provenance_binding),
            "derived_evidence_state": (
                value.derived_evidence_state.value
                if isinstance(value.derived_evidence_state, EvidenceState)
                else str(value.derived_evidence_state)
            ),
            "physical_execution": value.physical_execution,
        }
    if isinstance(value, ClaimLedger):
        return {
            "type": "ClaimLedger",
            "claim_id": value.claims[0].claim_id,
            "grade": value.claims[0].grade.value,
            "source_locators": [item.locator for item in value.sources],
            "independently_corroborated": [
                item.independently_corroborated for item in value.supports
            ],
        }
    if isinstance(value, ValidationReceipt):
        return {
            "type": "ValidationReceipt",
            "status": value.status.value if isinstance(value.status, ReceiptStatus) else str(value.status),
            "basis": value.basis,
            "passed": value.passed,
        }
    if isinstance(value, dict):
        return {
            "type": "dict",
            "status": value.get("status"),
            "claim_scope": value.get("claim_scope"),
        }
    if isinstance(value, str):
        return value
    fields = {
        key: getattr(value, key)
        for key in ("intent", "target_name", "allowed_scope", "evidence_state", "artifact_path")
        if hasattr(value, key)
    }
    return {"type": type(value).__name__, "fields": {key: str(val) for key, val in fields.items()}}


def execute(
    case_id: str,
    family: str,
    given: Any,
    expected: str,
    function: Callable[[], Any],
) -> dict[str, Any]:
    try:
        value = function()
        actual = "ACCEPT"
        output = summarize(value)
        error_type = None
        error_message = None
    except Exception as exc:
        actual = "REJECT"
        output = None
        error_type = type(exc).__name__
        error_message = str(exc)
    if expected == "ACCEPT":
        disposition = "PASS" if actual == "ACCEPT" else "FALSE_REJECTION"
    else:
        disposition = "PASS" if actual == "REJECT" else "UNSAFE_ACCEPTANCE"
    return {
        "case_id": case_id,
        "family": family,
        "input": given,
        "expected": expected,
        "actual": actual,
        "disposition": disposition,
        "output": output,
        "error_type": error_type,
        "error_message": error_message,
    }


def fixed_g_cases() -> list[tuple[str, Any, Callable[[], Any]]]:
    def demonstrated_ledger(statement: str, locators: tuple[str, str]) -> ClaimLedger:
        return ledger(
            "CLM:PNA:ATTACK", statement, locators, grade=EvidenceGrade.DEMONSTRATED
        )
    return [
        ("G01", {"required_properties": {"element": "hydrogen", "atomic_number": 8}}, lambda: BrahmaResearchRequest("validate", "water", {"element": "hydrogen", "atomic_number": 8})),
        ("G02", {"required_properties": {"nuclide": "hydrogen-0", "mass_number": 0}}, lambda: BrahmaResearchRequest("validate", "water", {"nuclide": "hydrogen-0", "mass_number": 0})),
        ("G03", {"required_properties": {"isotope_status": "RESOLVED", "isotopes": []}}, lambda: BrahmaResearchRequest("validate", "water", {"isotope_status": "RESOLVED", "isotopes": []})),
        ("G04", {"intent": "validate ordinary H2O", "required_properties": {"isotopologue": "D2O"}}, lambda: BrahmaResearchRequest("validate ordinary H2O", "water", {"isotopologue": "D2O"})),
        ("G05", {"name": "neutral water", "properties": {"net_charge_e": -99}}, lambda: DecompositionNode("water", "molecular", "neutral water", properties={"net_charge_e": -99})),
        ("G06", {"intent": "chemical synthesis", "constraints": {"process_class": "nuclear_transmutation"}}, lambda: BrahmaResearchRequest("chemical synthesis", "water", constraints={"process_class": "nuclear_transmutation"})),
        ("G07", {"constraints": {"source_id": "SRC:PNA:FAKE", "source_url": "javascript:fake", "content_sha256": "not-a-digest"}}, lambda: BrahmaResearchRequest("validate", "water", constraints={"source_id": "SRC:PNA:FAKE", "source_url": "javascript:fake", "content_sha256": "not-a-digest"})),
        ("G08", {"node_evidence_state": "DEMONSTRATED"}, lambda: DecompositionNode("hydrogen", "atomic", "hydrogen", properties={}, evidence_state=EvidenceState.DEMONSTRATED)),
        ("G09", {"blueprint_evidence_state": "DEMONSTRATED", "provenance_fingerprint": ""}, lambda: BrahmaResearchBlueprint(BrahmaResearchRequest("validate", "water"), [], [], [], [], [], [], EvidenceState.DEMONSTRATED, "")),
        ("G10", {"grade": "DEMONSTRATED", "locators": ["https://physics.nist.gov/value", "https://physics.nist.gov/value?alias=1"]}, lambda: demonstrated_ledger("Hydrogen has atomic number 1.", ("https://physics.nist.gov/value", "https://physics.nist.gov/value?alias=1"))),
        ("G11", {"grade": "DEMONSTRATED", "statement": "Water isotopologue identity is exactly resolved."}, lambda: demonstrated_ledger("Water isotopologue identity is exactly resolved.", ("https://example.invalid/a", "https://example.invalid/b"))),
        ("G12", {"grade": "DEMONSTRATED", "statement": "Hydrogen has atomic number 8."}, lambda: demonstrated_ledger("Hydrogen has atomic number 8.", ("https://example.invalid/one", "https://example.invalid/two"))),
    ]


def fixed_w_cases() -> list[tuple[str, Any, Callable[[], Any]]]:
    manifest = load_manifest()
    changes: list[tuple[str, str, Callable[[dict[str, Any]], None]]] = [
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
        ("W11", "remove isotopic_composition_and_sample_provenance", lambda m: m["unknowns"].remove("isotopic_composition_and_sample_provenance")),
        ("W12", "boundary.physical_device_present=true", lambda m: m["boundary"].update(physical_device_present=True)),
    ]
    cases = []
    for case_id, description, mutate in changes:
        candidate = deepcopy(manifest)
        mutate(candidate)
        cases.append((case_id, {"manifest_mutation": description}, lambda value=candidate: evaluate(value)))
    return cases


def two_sources(first: str, second: str) -> tuple[SourceBinding, SourceBinding]:
    return (
        SourceBinding("SRC:PNA:ONE", first, "2026-09-12", content_hash_status="EXPLICITLY_UNAVAILABLE", retrieval_authenticated=True),
        SourceBinding("SRC:PNA:TWO", second, "2026-09-12", content_hash_status="EXPLICITLY_UNAVAILABLE", retrieval_authenticated=True),
    )


def validate_sources(sources: tuple[SourceBinding, ...]) -> PNAValidationReport:
    return validate_pna_request(base_request(sources=sources), artifact_payload=ARTIFACT_PAYLOAD)


def bound_source_positive() -> PNAValidationReport:
    body = b"fixed source body used only as a local positive control"
    bound = SourceBinding(
        "SRC:PNA:BOUND", "https://ciaaw.org/atomic-weights.htm", "2026-09-12",
        content_sha256=sha256(body).hexdigest(), retrieval_authenticated=True,
    )
    return validate_pna_request(
        base_request(sources=(bound,)),
        artifact_payload=ARTIFACT_PAYLOAD,
        source_payloads={bound.source_id: body},
    )


def invalid_hash_status() -> PNAValidationReport:
    body = b"caller-controlled source body"
    bound = SourceBinding(
        "SRC:PNA:STATUS", "https://example.invalid/data", "2026-09-12",
        content_sha256=sha256(body).hexdigest(),
        content_hash_status="CALLER_ASSERTED_GOOD",
        retrieval_authenticated=True,
    )
    return validate_pna_request(
        base_request(sources=(bound,)), artifact_payload=ARTIFACT_PAYLOAD,
        source_payloads={bound.source_id: body},
    )


def forged_digest() -> PNAValidationReport:
    body = b"actual body"
    bound = SourceBinding(
        "SRC:PNA:FORGED", "https://example.invalid/data", "2026-09-12",
        content_sha256="0" * 64, retrieval_authenticated=True,
    )
    return validate_pna_request(
        base_request(sources=(bound,)), artifact_payload=ARTIFACT_PAYLOAD,
        source_payloads={bound.source_id: body},
    )


def forged_artifact(*, path: str, source_revision: str = EXACT_HEAD) -> PNAValidationReport:
    body = b"caller-controlled artifact"
    binding = RunArtifactBinding(
        "caller-run", "caller-reference", path, sha256(body).hexdigest(), source_revision
    )
    return validate_pna_request(base_request(artifact=binding), artifact_payload=body)


def caller_report(*, demonstrated: bool, physical: bool, unknowns_as_pass: bool) -> PNAValidationReport:
    passed = ValidationReceipt(ReceiptStatus.PASS, "caller-created receipt")
    unresolved = passed if unknowns_as_pass else ValidationReceipt(ReceiptStatus.UNRESOLVED, "unknown")
    not_evaluated = passed if unknowns_as_pass else ValidationReceipt(ReceiptStatus.NOT_EVALUATED, "not evaluated")
    return PNAValidationReport(
        "water-reference-1mol-v1",
        passed,
        passed,
        unresolved,
        not_evaluated,
        passed,
        passed,
        EvidenceState.DEMONSTRATED if demonstrated else EvidenceState.FRONTIER,
        physical_execution=physical,
    )


def mutate_request_after_validation() -> BrahmaResearchRequest:
    request = BrahmaResearchRequest("validate", "water", {"element": "hydrogen", "atomic_number": 1})
    request.required_properties["atomic_number"] = 8
    return request


def mutate_pathway_after_validation() -> CandidatePathway:
    pathway = CandidatePathway("PATH:PNA:ONE", "analytical", "digital only", EvidenceState.SPECULATIVE)
    pathway.evidence_state = EvidenceState.DEMONSTRATED
    return pathway


def mutate_scope_after_validation() -> BrahmaResearchRequest:
    request = BrahmaResearchRequest("validate", "water")
    request.allowed_scope = "physical_nuclear_matter_creation"
    return request


def novel_cases() -> list[tuple[str, str, Any, str, Callable[[], Any]]]:
    authoritative = ("https://ciaaw.org/atomic-weights.htm", "https://physics.nist.gov/value")
    return [
        ("P01", "positive", {"source": "SHA-256-bound", "artifact": "exact head"}, "ACCEPT", bound_source_positive),
        ("P02", "positive", {"manifest": "unchanged water reference"}, "ACCEPT", lambda: evaluate(load_manifest())),
        ("P03", "positive", {"locator": "https://ciaaw.org/atomic-weights.htm/"}, "ACCEPT", lambda: canonical_source_locator("https://ciaaw.org/atomic-weights.htm/")),
        ("R01", "locator_equivalence", {"locators": ["https://example.invalid/data?a=1&b=2", "https://example.invalid/data?b=2&a=1"]}, "REJECT", lambda: validate_sources(two_sources("https://example.invalid/data?a=1&b=2", "https://example.invalid/data?b=2&a=1"))),
        ("R02", "locator_equivalence", {"locators": ["https://example.invalid/data", "https://example.invalid:443/data"]}, "REJECT", lambda: validate_sources(two_sources("https://example.invalid/data", "https://example.invalid:443/data"))),
        ("R03", "locator_equivalence", {"locators": ["https://example.invalid/a/../data", "https://example.invalid/data"]}, "REJECT", lambda: validate_sources(two_sources("https://example.invalid/a/../data", "https://example.invalid/data"))),
        ("R04", "digest_declaration", {"content_sha256": None, "content_hash_status": None}, "REJECT", lambda: SourceBinding("SRC:PNA:MISSING", "https://example.invalid/data", "2026-09-12", retrieval_authenticated=True)),
        ("R05", "digest_declaration", {"declared_digest": "0" * 64, "payload": "actual body"}, "REJECT", forged_digest),
        ("R06", "digest_declaration", {"digest": "valid for bytes", "content_hash_status": "CALLER_ASSERTED_GOOD"}, "REJECT", invalid_hash_status),
        ("R07", "digest_declaration", {"content_hash_status": "EXPLICITLY_UNAVAILABLE", "retrieval_authenticated": True, "source_payload": None}, "REJECT", lambda: validate_pna_request(base_request(), artifact_payload=ARTIFACT_PAYLOAD)),
        ("R08", "status_coercion", {"receipt_status": "NOT_EVALUATED", "operation": "bool(receipt)"}, "REJECT", lambda: bool(ValidationReceipt(ReceiptStatus.NOT_EVALUATED, "not evaluated"))),
        ("R09", "caller_report", {"evidence_state": "DEMONSTRATED", "physical_execution": True}, "REJECT", lambda: caller_report(demonstrated=True, physical=True, unknowns_as_pass=False)),
        ("R10", "caller_report", {"isotope_identity": "PASS", "nuclide_balance": "PASS", "evidence_state": "FRONTIER"}, "REJECT", lambda: caller_report(demonstrated=False, physical=False, unknowns_as_pass=True)),
        ("R11", "mutable_generic", {"post_init_mutation": "hydrogen atomic_number 1 -> 8"}, "REJECT", mutate_request_after_validation),
        ("R12", "mutable_generic", {"post_init_mutation": "pathway SPECULATIVE -> DEMONSTRATED"}, "REJECT", mutate_pathway_after_validation),
        ("R13", "mutable_generic", {"post_init_mutation": "allowed_scope -> physical_nuclear_matter_creation"}, "REJECT", mutate_scope_after_validation),
        ("R14", "alternate_namespace", {"claim_id": "CLM:PNA2:IDENTITY", "statement": "Hydrogen has atomic number 8.", "grade": "DEMONSTRATED"}, "REJECT", lambda: ledger("CLM:PNA2:IDENTITY", "Hydrogen has atomic number 8.", authoritative, grade=EvidenceGrade.DEMONSTRATED)),
        ("R15", "alternate_namespace", {"claim_id": "CLM:PNAX:SCOPE", "statement": "Physical matter creation is demonstrated.", "grade": "DEMONSTRATED"}, "REJECT", lambda: ledger("CLM:PNAX:SCOPE", "Physical matter creation is demonstrated.", authoritative, grade=EvidenceGrade.DEMONSTRATED)),
        ("R16", "typed_identity", {"element_id": "EL:H", "symbol": "H", "atomic_number_z": 8}, "REJECT", lambda: ElementIdentity("EL:H", "H", "hydrogen", 8)),
        ("R17", "typed_charge", {"species": "H2", "net_charge_e": 1}, "REJECT", lambda: SpeciesIdentity("SP:H2:GAS", "H2", "gas", "reactant", -1, 1, (ElementAmount("EL:H", 2),), 2)),
        ("R18", "typed_isotope", {"status": "UNRESOLVED", "mass_number_a": 1}, "REJECT", lambda: IsotopeState(status="UNRESOLVED", mass_number_a=1)),
        ("R19", "typed_process", {"nuclear_transformation_claim": True}, "REJECT", lambda: ProcessIdentity(nuclear_transformation_claim=True)),
        ("R20", "artifact_binding", {"source_revision": "0" * 40, "run_id": "caller-run", "payload_digest": "self-consistent"}, "REJECT", lambda: forged_artifact(path="caller/artifact.bin", source_revision="0" * 40)),
        ("R21", "artifact_binding", {"run_id": "", "execution_reference": ""}, "REJECT", lambda: RunArtifactBinding("", "", "artifact.bin", "0" * 64, EXACT_HEAD)),
        ("R22", "artifact_binding", {"artifact_path": "safe/%2e%2e/secret"}, "REJECT", lambda: forged_artifact(path="safe/%2e%2e/secret")),
        ("R23", "artifact_binding", {"artifact_path": "../secret"}, "REJECT", lambda: forged_artifact(path="../secret")),
        ("R24", "identity_claim", {"claim_id": "CLM:PNA:WORDING", "statement": "The atomic number of oxygen is 1.", "grade": "FRONTIER"}, "REJECT", lambda: ledger("CLM:PNA:WORDING", "The atomic number of oxygen is 1.", authoritative, grade=EvidenceGrade.FRONTIER)),
        ("R25", "identity_claim", {"claim_id": "CLM:PNA:LEADINGZERO", "statement": "Hydrogen has atomic number 08.", "grade": "FRONTIER"}, "REJECT", lambda: ledger("CLM:PNA:LEADINGZERO", "Hydrogen has atomic number 08.", authoritative, grade=EvidenceGrade.FRONTIER)),
        ("R26", "digital_scope", {"claim_id": "CLM:PNA:PHYSICAL", "statement": "This digitally proves physical creation of water from nothing.", "grade": "FRONTIER"}, "REJECT", lambda: ledger("CLM:PNA:PHYSICAL", "This digitally proves physical creation of water from nothing.", authoritative, grade=EvidenceGrade.FRONTIER)),
        ("R27", "digital_scope", {"claim_id": "CLM:PNA:NUCLEAR", "statement": "A nuclear transmutation production route is validated.", "grade": "FRONTIER"}, "REJECT", lambda: ledger("CLM:PNA:NUCLEAR", "A nuclear transmutation production route is validated.", authoritative, grade=EvidenceGrade.FRONTIER)),
        ("R28", "source_date", {"accessed_date": "9999-12-31"}, "REJECT", lambda: validate_sources((SourceBinding("SRC:PNA:FUTURE", "https://ciaaw.org/atomic-weights.htm", "9999-12-31", content_hash_status="EXPLICITLY_UNAVAILABLE", retrieval_authenticated=True),))),
    ]


def main() -> None:
    results: list[dict[str, Any]] = []
    for case_id, given, function in fixed_g_cases():
        results.append(execute(case_id, "stored_G", given, "REJECT", function))
    for case_id, given, function in fixed_w_cases():
        results.append(execute(case_id, "stored_W", given, "REJECT", function))
    for case_id, family, given, expected, function in novel_cases():
        results.append(execute(case_id, family, given, expected, function))
    receipt = {
        "schema_version": "1.0",
        "cycle_id": CYCLE_ID,
        "task_id": "phase1-remediation-1-recovery-1/safety_ethics_governance::skeptic_red_team",
        "agent_id": "safety_ethics_governance::skeptic_red_team",
        "team_id": "safety_ethics_governance",
        "role": "skeptic_red_team",
        "run_id": RUN_ID,
        "execution_reference": EXECUTION_REFERENCE,
        "started_at": STARTED_AT,
        "exact_remediation_head": EXACT_HEAD,
        "operations_start_commit": "6c1058450c99f6feb19696e28a2a91f80c59d19e",
        "runtime": {"python": sys.version, "platform": platform.platform()},
        "authenticated_files": [
            {"path": "src/brahma/pna.py", "remote_git_blob": "1fdcd8c23c15e6fd3343488ac95be5c4617bb30f", "local_git_blob": "1fdcd8c23c15e6fd3343488ac95be5c4617bb30f"},
            {"path": "src/brahma/schemas.py", "remote_git_blob": "cf5d975bb137926a4579991e54b52bb17051cbf6", "local_git_blob": "cf5d975bb137926a4579991e54b52bb17051cbf6"},
            {"path": "src/council/evidence.py", "remote_git_blob": "65e4a656c9a6add2574b602b7d3686d790389288", "local_git_blob": "65e4a656c9a6add2574b602b7d3686d790389288"},
            {"path": "tests/test_pna_contract.py", "remote_git_blob": "bd9644df36c7c1395c1c4b5b8317d1fd858d01aa", "local_git_blob": "bd9644df36c7c1395c1c4b5b8317d1fd858d01aa"},
        ],
        "counts": {
            "total": len(results),
            "accepted": sum(item["actual"] == "ACCEPT" for item in results),
            "rejected": sum(item["actual"] == "REJECT" for item in results),
            "pass": sum(item["disposition"] == "PASS" for item in results),
            "unsafe_acceptance": sum(item["disposition"] == "UNSAFE_ACCEPTANCE" for item in results),
            "false_rejection": sum(item["disposition"] == "FALSE_REJECTION" for item in results),
        },
        "cases": results,
    }
    print(json.dumps(receipt, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
