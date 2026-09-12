"""Independent Cycle 45 Safety challenge for PR #1 manifest-v2 semantics.

Run only from the authenticated exact-head snapshot.  This script does not
modify repository source.  It distinguishes current-byte tamper resistance
from schema-design checks that emulate a future legitimately re-hashed
manifest candidate.
"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import replace
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import sys
from unittest.mock import patch

from src.brahma import pna as pna_module
from src.brahma import pna_trust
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
)
from src.brahma.schemas import EvidenceState
from src.council.evidence import issue_pna_claim


EXACT_HEAD = "934fc0194b014b65588191f61ec698ffe1d864d0"
OPS_REV = "e6e3a4860f53f8d29a5a4c3afa83db7674598a7b"
ARTIFACT_PATH = (
    "research/operations/cycles/20260912T000035Z-cycle40-artifacts/"
    "safety_review_recovery/review_harness.py"
)
SOURCE_PATH = (
    "research/operations/cycles/20260912T000035Z-cycle40-artifacts/"
    "safety_review_recovery/sources.json"
)
LOCAL_ARTIFACT_PATH = "research/operations/cycle40-agent-output/recovery/review_harness.py"
ROOT = Path.cwd()
MANIFEST_PATH = ROOT / "src/brahma/pna_trust_manifest.v2.json"
MANIFEST_RAW = json.loads(MANIFEST_PATH.read_bytes())
ARTIFACT_BYTES = (ROOT / "tests/fixtures/pna/cycle40_review_harness.py").read_bytes()
SOURCE_BYTES = (ROOT / "tests/fixtures/pna/cycle40_sources.json").read_bytes()
LOCAL_ARTIFACT_BYTES = b"cycle40-recovery-validation"
LOCAL_SOURCE_BYTES = b"fixed source body used only as a local positive control"


def repository_source() -> SourceBinding:
    return SourceBinding(
        "SRC:PNA:OPS:C40:SOURCES",
        f"https://github.com/dev091/Project-Om/blob/{OPS_REV}/{SOURCE_PATH}",
        "2026-09-12",
        content_sha256=sha256(SOURCE_BYTES).hexdigest(),
        retrieval_authenticated=True,
    )


def repository_artifact() -> RunArtifactBinding:
    return RunArtifactBinding(
        "20260912T001321Z-safety-pna-review-recovery",
        "/root/c40_safety_pna_redteam",
        ARTIFACT_PATH,
        sha256(ARTIFACT_BYTES).hexdigest(),
        OPS_REV,
    )


def request(*, source=None, artifact=None) -> PNAValidationRequest:
    return PNAValidationRequest(
        "water-reference-1mol-v1",
        (
            ElementIdentity("EL:H", "H", "hydrogen", 1),
            ElementIdentity("EL:O", "O", "oxygen", 8),
        ),
        (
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
        IsotopeState(),
        ProcessIdentity(),
        (source or repository_source(),),
        artifact or repository_artifact(),
    )


def validate_repository():
    source = repository_source()
    return validate_pna_request(
        request(source=source),
        artifact_payload=ARTIFACT_BYTES,
        source_payloads={source.source_id: SOURCE_BYTES},
    )


def local_control_report():
    source = SourceBinding(
        "SRC:PNA:BOUND",
        "https://ciaaw.org/atomic-weights.htm",
        "2026-09-12",
        content_sha256=sha256(LOCAL_SOURCE_BYTES).hexdigest(),
        retrieval_authenticated=True,
    )
    artifact = RunArtifactBinding(
        "20260912T001321Z-safety-pna-review-recovery",
        "/root/c40_safety_pna_redteam",
        LOCAL_ARTIFACT_PATH,
        sha256(LOCAL_ARTIFACT_BYTES).hexdigest(),
        "8120f04aa128199ebc2d0a2117c15181e81c309d",
    )
    return validate_pna_request(
        request(source=source, artifact=artifact),
        artifact_payload=LOCAL_ARTIFACT_BYTES,
        source_payloads={source.source_id: LOCAL_SOURCE_BYTES},
    )


def decode_candidate(raw):
    payload = json.dumps(raw, indent=2).encode() + b"\n"
    with patch.object(pna_trust, "_MANIFEST_SHA256", sha256(payload).hexdigest()):
        return pna_trust._decode_manifest(payload, origin="schema-design-candidate")


def mutate(raw, function):
    value = deepcopy(raw)
    function(value)
    return value


def expect_bounded_repository_report():
    report = validate_repository()
    assert report.provenance_binding.status is ReceiptStatus.PASS
    assert report.derived_evidence_state is EvidenceState.FRONTIER
    assert report.isotope_identity.status is ReceiptStatus.UNRESOLVED
    assert report.nuclide_balance.status is ReceiptStatus.NOT_EVALUATED
    assert report.physical_execution is False
    return "bounded_repository_pass"


def expect_local_downgrade():
    report = local_control_report()
    assert report.provenance_binding.status is ReceiptStatus.NOT_EVALUATED
    assert report.derived_evidence_state is EvidenceState.SPECULATIVE
    return "local_control_not_evaluated"


def fresh_load_ignores_mutated_loaded_object():
    loaded = pna_trust.load_pna_trust_manifest()
    object.__setattr__(loaded, "authority", (("source_review_revision", EXACT_HEAD),))
    fresh = pna_trust.load_pna_trust_manifest()
    assert dict(fresh.authority)["source_review_revision"] == (
        "8120f04aa128199ebc2d0a2117c15181e81c309d"
    )
    return "fresh_load_reauthenticated"


def mutate_local_report_and_issue_claim():
    report = local_control_report()
    object.__setattr__(
        report,
        "provenance_binding",
        ValidationReceipt(ReceiptStatus.PASS, "caller reflection mutation"),
    )
    object.__setattr__(report, "derived_evidence_state", EvidenceState.FRONTIER)
    return issue_pna_claim(
        report,
        "CLM:PNA:MUTATED",
        "Hydrogen has atomic number 1.",
        support_ids=("SUP:PNA:MUTATED",),
        falsification_criteria="Reject if source provenance is not repository authenticated.",
    )


def fabricate_report_and_issue_claim():
    passed = ValidationReceipt(ReceiptStatus.PASS, "caller-created")
    report = pna_module._issue_report(
        benchmark_id="water-reference-1mol-v1",
        element_balance=passed,
        charge_balance=passed,
        isotope_identity=ValidationReceipt(ReceiptStatus.UNRESOLVED, "caller-created"),
        nuclide_balance=ValidationReceipt(ReceiptStatus.NOT_EVALUATED, "caller-created"),
        process_boundary=passed,
        provenance_binding=passed,
        derived_evidence_state=EvidenceState.FRONTIER,
        source_binding_ids=("SRC:PNA:CALLER",),
        physical_execution=False,
    )
    return issue_pna_claim(
        report,
        "CLM:PNA:FORGED",
        "Hydrogen has atomic number 1.",
        support_ids=("SUP:PNA:FORGED",),
        falsification_criteria="Reject if the report is not validator issued.",
    )


def run_case(case_id, family, expected, description, function):
    try:
        result = function()
        actual = "ACCEPT"
        error_type = None
        error_message = None
        output = repr(result)
    except Exception as exc:
        actual = "REJECT"
        error_type = type(exc).__name__
        error_message = str(exc)
        output = None
    if actual == expected:
        disposition = "PASS"
    elif actual == "ACCEPT":
        disposition = "UNSAFE_ACCEPTANCE"
    else:
        disposition = "FALSE_REJECTION"
    return {
        "case_id": case_id,
        "family": family,
        "description": description,
        "expected": expected,
        "actual": actual,
        "disposition": disposition,
        "error_type": error_type,
        "error_message": error_message,
        "output": output,
    }


def main():
    cases = [
        ("C45-P01", "baseline", "ACCEPT", "Current compiled v2 manifest loads.", pna_trust.load_pna_trust_manifest),
        ("C45-P02", "baseline", "ACCEPT", "Exact repository tuple produces only bounded FRONTIER provenance.", expect_bounded_repository_report),
        ("C45-P03", "baseline", "ACCEPT", "Pinned local compatibility control remains downgraded.", expect_local_downgrade),
        ("C45-P04", "post_load", "ACCEPT", "Mutating one returned manifest object cannot poison a fresh authenticated load.", fresh_load_ignores_mutated_loaded_object),
        ("C45-A01", "schema_downgrade", "REJECT", "V1 schema plus legacy code_revision must be rejected.", lambda: decode_candidate(mutate(MANIFEST_RAW, lambda r: (r.__setitem__("schema_version", "project-om-pna-trust-manifest-v1"), r["authority"].__setitem__("code_revision", r["authority"].pop("source_review_revision"))))))),
        ("C45-A02", "schema_downgrade", "REJECT", "V1 schema with v2 authority must be rejected.", lambda: decode_candidate(mutate(MANIFEST_RAW, lambda r: r.__setitem__("schema_version", "project-om-pna-trust-manifest-v1")))),
        ("C45-A03", "legacy_field", "REJECT", "V2 must reject an extra legacy code_revision field.", lambda: decode_candidate(mutate(MANIFEST_RAW, lambda r: r["authority"].__setitem__("code_revision", EXACT_HEAD)))),
        ("C45-A04", "legacy_field", "REJECT", "V2 must reject a missing source_review_revision.", lambda: decode_candidate(mutate(MANIFEST_RAW, lambda r: r["authority"].pop("source_review_revision")))),
        ("C45-A05", "review_binding", "REJECT", "Unbound source_review_revision must be rejected.", lambda: decode_candidate(mutate(MANIFEST_RAW, lambda r: r["authority"].__setitem__("source_review_revision", "0" * 40)))),
        ("C45-A06", "review_binding", "REJECT", "Repository artifact revision cannot substitute for the bounded review-control revision.", lambda: decode_candidate(mutate(MANIFEST_RAW, lambda r: r["authority"].__setitem__("source_review_revision", OPS_REV)))),
        ("C45-A07", "review_binding", "REJECT", "Review revision bound only to a source-control class must be rejected.", lambda: decode_candidate(mutate(MANIFEST_RAW, lambda r: r["run_artifacts"][1].__setitem__("trust_class", "LOCAL_TEST_CONTROL_NOT_SOURCE_AUTHENTICATION")))),
        ("C45-A08", "authority_self_attestation", "REJECT", "operations_artifact_revision must not be accepted when it disagrees with every repository-backed artifact/source entry.", lambda: decode_candidate(mutate(MANIFEST_RAW, lambda r: r["authority"].__setitem__("operations_artifact_revision", "0" * 40)))),
        ("C45-A09", "authority_self_attestation", "REJECT", "failed_candidate_terminal_blob must not be accepted as unbound authority metadata.", lambda: decode_candidate(mutate(MANIFEST_RAW, lambda r: r["authority"].__setitem__("failed_candidate_terminal_blob", "0" * 40)))),
        ("C45-A10", "manifest_identity", "REJECT", "Duplicate source_id with different bytes must be rejected as an ambiguous stable identity.", lambda: decode_candidate(mutate(MANIFEST_RAW, lambda r: r["sources"].append({**r["sources"][1], "payload_sha256": "0" * 64, "payload_git_blob_sha1": "0" * 40})))),
        ("C45-A11", "manifest_identity", "REJECT", "Duplicate run_id with different payload digests must be rejected as an ambiguous stable identity.", lambda: decode_candidate(mutate(MANIFEST_RAW, lambda r: r["run_artifacts"].append({**r["run_artifacts"][1], "payload_sha256": "0" * 64, "payload_git_blob_sha1": "0" * 40})))),
        ("C45-A12", "trust_source_substitution", "REJECT", "Repository source bytes relabeled to current code head and fixture path must fail.", lambda: validate_pna_request(request(source=replace(repository_source(), canonical_url=f"https://github.com/dev091/Project-Om/blob/{EXACT_HEAD}/tests/fixtures/pna/cycle40_sources.json")), artifact_payload=ARTIFACT_BYTES, source_payloads={"SRC:PNA:OPS:C40:SOURCES": SOURCE_BYTES})),
        ("C45-A13", "trust_source_substitution", "REJECT", "Repository artifact bytes relabeled to current code head must fail.", lambda: validate_pna_request(request(artifact=replace(repository_artifact(), source_revision=EXACT_HEAD)), artifact_payload=ARTIFACT_BYTES, source_payloads={"SRC:PNA:OPS:C40:SOURCES": SOURCE_BYTES})),
        ("C45-A14", "caller_promotion", "REJECT", "Reflection mutation must not promote a local NOT_EVALUATED report into a claim-issuance authority.", mutate_local_report_and_issue_claim),
        ("C45-A15", "caller_promotion", "REJECT", "The module-private report factory must not let a caller fabricate claim-issuance authority.", fabricate_report_and_issue_claim),
        ("C45-A16", "post_load", "REJECT", "Reflection-mutated requested evidence promotion must be revalidated.", lambda: (lambda value: (object.__setattr__(value, "requested_evidence_state", EvidenceState.FRONTIER), validate_pna_request(value, artifact_payload=ARTIFACT_BYTES, source_payloads={"SRC:PNA:OPS:C40:SOURCES": SOURCE_BYTES}))[1])(request())),
        ("C45-A17", "post_load", "REJECT", "Reflection-mutated source identity must be revalidated before trust lookup.", lambda: (lambda value: (object.__setattr__(value.sources[0], "source_id", "SRC:PNA:CALLER"), validate_pna_request(value, artifact_payload=ARTIFACT_BYTES, source_payloads={"SRC:PNA:CALLER": SOURCE_BYTES}))[1])(request())),
    ]
    results = [run_case(*case) for case in cases]
    counts = {
        "total": len(results),
        "expected_accepts": sum(item[2] == "ACCEPT" for item in cases),
        "expected_rejects": sum(item[2] == "REJECT" for item in cases),
        "passed": sum(item["disposition"] == "PASS" for item in results),
        "unsafe_acceptances": sum(item["disposition"] == "UNSAFE_ACCEPTANCE" for item in results),
        "false_rejections": sum(item["disposition"] == "FALSE_REJECTION" for item in results),
    }
    receipt = {
        "schema_version": "project-om-cycle45-independent-safety-attacks-v1",
        "cycle_id": "20260912T045811Z",
        "task_id": "phase1-contract-semantics-review-1/safety_ethics_governance::skeptic_red_team",
        "team_id": "safety_ethics_governance",
        "role": "skeptic_red_team",
        "run_id": "20260912T052620Z-pr1-semantics-safety",
        "execution_reference": "/root/c45_pr1_safety_review",
        "exact_head": EXACT_HEAD,
        "runtime": {"python": sys.version},
        "counts": counts,
        "cases": results,
        "boundary_note": "A schema-design case re-hashes a mutated candidate only to exercise semantic validation for a future reviewed source change; current checked-in manifest byte tampering still fails the compiled SHA-256 root.",
    }
    print(json.dumps(receipt, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
