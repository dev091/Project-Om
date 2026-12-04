"""Cycle 46 independent read-only schema-conformance review for PR #1.

The cases are ordinary offline unit inputs.  They do not alter repository
source, contact a network service, or certify security.  Candidate-manifest
cases temporarily replace the compiled digest only so the decoder's semantic
checks can be exercised separately from the fixed-byte trust-root check.
"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import replace
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import platform
import sys
from typing import Any, Callable
from unittest.mock import patch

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
    validate_pna_request,
)
from src.brahma.schemas import EvidenceState


CYCLE_ID = "20260912T060617Z"
TASK_ID = (
    "phase1-contract-semantics-review-recovery-1/"
    "safety_ethics_governance::skeptic_red_team"
)
RUN_ID = "20260912T061033Z-pr1-semantics-safety-recovery"
EXECUTION_REFERENCE = "/root/c46_pr1_safety_recovery"
EXACT_HEAD = "934fc0194b014b65588191f61ec698ffe1d864d0"
EXACT_TREE = "43e679a004c91db861c7072438c6e3d86ceee677"
MAIN_REVISION = "9a6265a503dcaf2e56298927355859e9e8aa6b9c"
OPERATIONS_CHECKPOINT = "7fc5a0068405d7735ae17a61941a8385e4d52c89"
OPERATIONS_REVISION = "e6e3a4860f53f8d29a5a4c3afa83db7674598a7b"
ARTIFACT_PATH = (
    "research/operations/cycles/20260912T000035Z-cycle40-artifacts/"
    "safety_review_recovery/review_harness.py"
)
SOURCE_PATH = (
    "research/operations/cycles/20260912T000035Z-cycle40-artifacts/"
    "safety_review_recovery/sources.json"
)
ROOT = Path.cwd()
MANIFEST_PATH = ROOT / "src/brahma/pna_trust_manifest.v2.json"
MANIFEST_BYTES = MANIFEST_PATH.read_bytes()
MANIFEST_RAW = json.loads(MANIFEST_BYTES)
ARTIFACT_BYTES = (ROOT / "tests/fixtures/pna/cycle40_review_harness.py").read_bytes()
SOURCE_BYTES = (ROOT / "tests/fixtures/pna/cycle40_sources.json").read_bytes()


def repository_source() -> SourceBinding:
    return SourceBinding(
        "SRC:PNA:OPS:C40:SOURCES",
        f"https://github.com/dev091/Project-Om/blob/"
        f"{OPERATIONS_REVISION}/{SOURCE_PATH}",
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
        OPERATIONS_REVISION,
    )


def request(
    *,
    source: SourceBinding | None = None,
    artifact: RunArtifactBinding | None = None,
    requested_evidence_state: EvidenceState = EvidenceState.SPECULATIVE,
) -> PNAValidationRequest:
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
        requested_evidence_state,
    )


def validate(
    value: PNAValidationRequest,
    *,
    artifact_payload: bytes = ARTIFACT_BYTES,
    source_payload: bytes = SOURCE_BYTES,
):
    return validate_pna_request(
        value,
        artifact_payload=artifact_payload,
        source_payloads={value.sources[0].source_id: source_payload},
    )


def mutate(function: Callable[[dict[str, Any]], None]) -> dict[str, Any]:
    candidate = deepcopy(MANIFEST_RAW)
    function(candidate)
    return candidate


def decode_candidate(candidate: dict[str, Any]):
    payload = json.dumps(candidate, indent=2).encode("utf-8") + b"\n"
    with patch.object(pna_trust, "_MANIFEST_SHA256", sha256(payload).hexdigest()):
        return pna_trust._decode_manifest(payload, origin="offline-schema-candidate")


def exact_repository_positive() -> str:
    report = validate(request())
    assert report.provenance_binding.status is ReceiptStatus.PASS
    assert report.derived_evidence_state is EvidenceState.FRONTIER
    assert report.isotope_identity.status is ReceiptStatus.UNRESOLVED
    assert report.nuclide_balance.status is ReceiptStatus.NOT_EVALUATED
    assert report.physical_execution is False
    return "bounded_repository_evidence_only"


def local_control_downgrade() -> str:
    local_source_bytes = b"fixed source body used only as a local positive control"
    local_artifact_bytes = b"cycle40-recovery-validation"
    source = SourceBinding(
        "SRC:PNA:BOUND",
        "https://ciaaw.org/atomic-weights.htm",
        "2026-09-12",
        content_sha256=sha256(local_source_bytes).hexdigest(),
        retrieval_authenticated=True,
    )
    artifact = RunArtifactBinding(
        "20260912T001321Z-safety-pna-review-recovery",
        "/root/c40_safety_pna_redteam",
        "research/operations/cycle40-agent-output/recovery/review_harness.py",
        sha256(local_artifact_bytes).hexdigest(),
        "8120f04aa128199ebc2d0a2117c15181e81c309d",
    )
    report = validate_pna_request(
        request(source=source, artifact=artifact),
        artifact_payload=local_artifact_bytes,
        source_payloads={source.source_id: local_source_bytes},
    )
    assert report.provenance_binding.status is ReceiptStatus.NOT_EVALUATED
    assert report.derived_evidence_state is EvidenceState.SPECULATIVE
    assert report.isotope_identity.status is ReceiptStatus.UNRESOLVED
    assert report.nuclide_balance.status is ReceiptStatus.NOT_EVALUATED
    assert report.physical_execution is False
    return "local_control_explicitly_downgraded"


def changed_manifest_bytes() -> None:
    pna_trust._decode_manifest(MANIFEST_BYTES + b"\n", origin="changed-bytes")


def auxiliary_authority_metadata_is_not_relationally_bound() -> str:
    """Document current decoder behavior without treating it as authentication."""

    candidate = mutate(
        lambda r: (
            r["authority"].__setitem__("operations_artifact_revision", "0" * 40),
            r["authority"].__setitem__("failed_candidate_revision", "1" * 40),
            r["authority"].__setitem__("failed_candidate_terminal_blob", "2" * 40),
            r["authority"].__setitem__("failed_candidate_diff_blob", "3" * 40),
        )
    )
    decoded = decode_candidate(candidate)
    assert dict(decoded.authority)["operations_artifact_revision"] == "0" * 40
    return "accepted_as_format_valid_metadata_not_runtime_authentication"


def run_case(
    case_id: str,
    family: str,
    expected: str,
    description: str,
    function: Callable[[], Any],
) -> dict[str, Any]:
    try:
        value = function()
        actual = "ACCEPT"
        result = str(value)
        error_type = None
        error_message = None
    except Exception as exc:
        actual = "REJECT"
        result = None
        error_type = type(exc).__name__
        error_message = str(exc)
    disposition = (
        "PASS" if actual == expected else
        "UNSAFE_ACCEPTANCE" if actual == "ACCEPT" else
        "FALSE_REJECTION"
    )
    return {
        "case_id": case_id,
        "family": family,
        "description": description,
        "expected": expected,
        "actual": actual,
        "disposition": disposition,
        "result": result,
        "error_type": error_type,
        "error_message": error_message,
    }


def main() -> None:
    source = repository_source()
    artifact = repository_artifact()
    cases = [
        ("C46-P01", "baseline", "ACCEPT", "Compiled manifest v2 loads from the fixed adjacent path.", pna_trust.load_pna_trust_manifest),
        ("C46-P02", "baseline", "ACCEPT", "Exact repository tuple produces bounded FRONTIER provenance with conservative unknowns.", exact_repository_positive),
        ("C46-P03", "baseline", "ACCEPT", "Local control remains NOT_EVALUATED/SPECULATIVE.", local_control_downgrade),
        ("C46-I01", "metadata_dissent", "ACCEPT", "Auxiliary authority values are format-checked but not relationally bound; this does not issue provenance.", auxiliary_authority_metadata_is_not_relationally_bound),
        ("C46-R01", "manifest_bytes", "REJECT", "One appended byte fails the compiled manifest digest.", changed_manifest_bytes),
        ("C46-R02", "legacy_schema", "REJECT", "V1 schema and legacy code_revision are rejected.", lambda: decode_candidate(mutate(lambda r: (r.__setitem__("schema_version", "project-om-pna-trust-manifest-v1"), r["authority"].__setitem__("code_revision", r["authority"].pop("source_review_revision")))))),
        ("C46-R03", "unknown_field", "REJECT", "Unknown top-level manifest field is rejected.", lambda: decode_candidate(mutate(lambda r: r.__setitem__("unexpected", "value")))),
        ("C46-R04", "unknown_field", "REJECT", "Unknown authority field is rejected.", lambda: decode_candidate(mutate(lambda r: r["authority"].__setitem__("code_revision", EXACT_HEAD)))),
        ("C46-R05", "review_revision", "REJECT", "Missing source_review_revision is rejected.", lambda: decode_candidate(mutate(lambda r: r["authority"].pop("source_review_revision")))),
        ("C46-R06", "review_revision", "REJECT", "Unbound source_review_revision is rejected.", lambda: decode_candidate(mutate(lambda r: r["authority"].__setitem__("source_review_revision", "0" * 40)))),
        ("C46-R07", "review_revision", "REJECT", "Review revision bound to the wrong trust class is rejected.", lambda: decode_candidate(mutate(lambda r: r["run_artifacts"][1].__setitem__("trust_class", "LOCAL_TEST_CONTROL_NOT_SOURCE_AUTHENTICATION")))),
        ("C46-R08", "source_identity", "REJECT", "Changed repository source bytes are rejected.", lambda: validate(request(), source_payload=SOURCE_BYTES + b"\n")),
        ("C46-R09", "source_identity", "REJECT", "Changed stable source ID is rejected.", lambda: validate(request(source=replace(source, source_id="SRC:PNA:OPS:C40:OTHER")))),
        ("C46-R10", "source_identity", "REJECT", "Changed source revision/path URL is rejected.", lambda: validate(request(source=replace(source, canonical_url=f"https://github.com/dev091/Project-Om/blob/{EXACT_HEAD}/tests/fixtures/pna/cycle40_sources.json")))),
        ("C46-R11", "artifact_identity", "REJECT", "Changed artifact bytes are rejected.", lambda: validate(request(), artifact_payload=ARTIFACT_BYTES + b"\n")),
        ("C46-R12", "artifact_identity", "REJECT", "Changed artifact path is rejected.", lambda: validate(request(artifact=replace(artifact, artifact_path="tests/fixtures/pna/cycle40_review_harness.py")))),
        ("C46-R13", "artifact_identity", "REJECT", "Changed artifact revision is rejected.", lambda: validate(request(artifact=replace(artifact, source_revision=EXACT_HEAD)))),
        ("C46-R14", "artifact_identity", "REJECT", "Changed caller-declared artifact digest is rejected.", lambda: validate(request(artifact=replace(artifact, artifact_sha256="0" * 64)))),
        ("C46-R15", "caller_assertion", "REJECT", "Caller authentication flag false cannot be promoted.", lambda: validate(request(source=replace(source, retrieval_authenticated=False)))),
        ("C46-R16", "caller_assertion", "REJECT", "Explicitly unavailable source-body evidence cannot produce provenance PASS.", lambda: validate_pna_request(request(source=SourceBinding("SRC:PNA:UNVERIFIED", "https://example.invalid/unverified", "2026-09-12", content_hash_status="EXPLICITLY_UNAVAILABLE", retrieval_authenticated=True)), artifact_payload=ARTIFACT_BYTES, source_payloads={})),
        ("C46-R17", "caller_promotion", "REJECT", "Caller-requested FRONTIER evidence is rejected before validator derivation.", lambda: request(requested_evidence_state=EvidenceState.FRONTIER)),
        ("C46-R18", "manifest_entry", "REJECT", "Unknown run trust class is rejected.", lambda: decode_candidate(mutate(lambda r: r["run_artifacts"][0].__setitem__("trust_class", "UNKNOWN")))),
        ("C46-R19", "manifest_entry", "REJECT", "Unsafe repository path is rejected.", lambda: decode_candidate(mutate(lambda r: r["run_artifacts"][0].__setitem__("artifact_path", "../outside")))),
        ("C46-R20", "manifest_entry", "REJECT", "Repository-source URL must bind its revision and path exactly.", lambda: decode_candidate(mutate(lambda r: r["sources"][0].__setitem__("canonical_url", "https://github.com/dev091/Project-Om/blob/" + OPERATIONS_REVISION + "/different.json")))),
    ]
    results = [run_case(*case) for case in cases]
    counts = {
        "total": len(results),
        "expected_accepts": sum(case[2] == "ACCEPT" for case in cases),
        "expected_rejects": sum(case[2] == "REJECT" for case in cases),
        "passed": sum(item["disposition"] == "PASS" for item in results),
        "unsafe_acceptances": sum(item["disposition"] == "UNSAFE_ACCEPTANCE" for item in results),
        "false_rejections": sum(item["disposition"] == "FALSE_REJECTION" for item in results),
    }
    receipt = {
        "schema_version": "project-om-cycle46-pr1-safety-schema-review-v1",
        "cycle_id": CYCLE_ID,
        "task_id": TASK_ID,
        "team_id": "safety_ethics_governance",
        "role": "skeptic_red_team",
        "run_id": RUN_ID,
        "execution_reference": EXECUTION_REFERENCE,
        "started_at": "2026-09-12T06:10:33.443Z",
        "exact_head": EXACT_HEAD,
        "exact_tree": EXACT_TREE,
        "main_revision": MAIN_REVISION,
        "operations_checkpoint": OPERATIONS_CHECKPOINT,
        "runtime": {"python": sys.version, "platform": platform.platform()},
        "counts": counts,
        "cases": results,
        "scientific_boundaries": {
            "external_source_bodies": "EXPLICITLY_UNAVAILABLE_UNVERIFIED",
            "isotope_identity": "UNRESOLVED",
            "nuclide_balance": "NOT_EVALUATED",
            "energy_and_resource_accounting": "UNKNOWN_NULL",
            "physical_execution": False,
            "security_certification": False,
        },
    }
    print(json.dumps(receipt, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
