"""Cycle 45 public-interface regression for the PR #1 semantics candidate.

Run from the authenticated exact-head tree. The program is read-only with
respect to repository source and emits one deterministic JSON receipt.
"""

from __future__ import annotations

from dataclasses import replace
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import platform
import sys
from typing import Any, Callable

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
from src.brahma.pna_trust import git_blob_sha1, load_pna_trust_manifest
from src.brahma.schemas import EvidenceState


CYCLE_ID = "20260912T045811Z"
RUN_ID = "20260912T045811Z-pr1-manifest-semantics"
TASK_ID = "phase1-contract-semantics-recovery-1/scientific_computing::computational_scientist"
EXACT_HEAD = "8d99f1dbeea805234e55cead1e66442d73bac401"
OPERATIONS_REVISION = "e6e3a4860f53f8d29a5a4c3afa83db7674598a7b"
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
ARTIFACT_PAYLOAD = (ROOT / "tests/fixtures/pna/cycle40_review_harness.py").read_bytes()
SOURCE_PAYLOAD = (ROOT / "tests/fixtures/pna/cycle40_sources.json").read_bytes()
LOCAL_ARTIFACT_PAYLOAD = b"cycle40-recovery-validation"
LOCAL_SOURCE_PAYLOAD = b"fixed source body used only as a local positive control"


EXPECTED_BLOBS = {
    "research/SIX-MONTH-EXECUTION-PLAN.md": "7e167ace4db01204fe509c30a4baa36e38fe3f67",
    "validation/phase1-status.md": "fbfc86a584516c73e4651127fc6fae650c4a107e",
    "agents/council.yaml": "d3876af122f5aebcc57fa1b7bf1500c58f3a27a8",
    "skills/research-council/SKILL.md": "a21d362b720a01311fe179d68e4fab57f81f2873",
    "research/operations/README.md": "f8ba29947361f087cc5e63eb625c1c6b97ceaa3a",
    "src/brahma/pna.py": "5d9634a55c8331f20c21847ec138aa089d0b945a",
    "tests/fixtures/pna/cycle40_review_harness.py": "ecd1afc9fca979ba519238668ba26fe5c2adf12f",
    "tests/fixtures/pna/cycle40_sources.json": "a916c0b2a3213cad682ab8a7466d6ee47debc783",
}


def repository_source(*, authenticated: bool = True) -> SourceBinding:
    return SourceBinding(
        "SRC:PNA:OPS:C40:SOURCES",
        f"https://github.com/dev091/Project-Om/blob/{OPERATIONS_REVISION}/{SOURCE_PATH}",
        "2026-09-12",
        content_sha256=sha256(SOURCE_PAYLOAD).hexdigest(),
        retrieval_authenticated=authenticated,
    )


def repository_artifact() -> RunArtifactBinding:
    return RunArtifactBinding(
        "20260912T001321Z-safety-pna-review-recovery",
        "/root/c40_safety_pna_redteam",
        ARTIFACT_PATH,
        sha256(ARTIFACT_PAYLOAD).hexdigest(),
        OPERATIONS_REVISION,
    )


def request(
    *, sources: tuple[SourceBinding, ...] | None = None,
    artifact: RunArtifactBinding | None = None,
    evidence: EvidenceState = EvidenceState.SPECULATIVE,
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
        sources or (repository_source(),),
        artifact or repository_artifact(),
        evidence,
    )


def validate(
    value: PNAValidationRequest,
    *, artifact_payload: bytes = ARTIFACT_PAYLOAD,
    source_payloads: dict[str, bytes] | None = None,
):
    return validate_pna_request(
        value,
        artifact_payload=artifact_payload,
        source_payloads=(
            {"SRC:PNA:OPS:C40:SOURCES": SOURCE_PAYLOAD}
            if source_payloads is None else source_payloads
        ),
    )


def summarize(value: Any) -> Any:
    if hasattr(value, "provenance_binding"):
        return {
            "provenance": value.provenance_binding.status.value,
            "derived_evidence_state": value.derived_evidence_state.value,
            "isotope": value.isotope_identity.status.value,
            "nuclide": value.nuclide_balance.status.value,
            "physical_execution": value.physical_execution,
            "source_binding_ids": list(value.source_binding_ids),
        }
    if hasattr(value, "repository") and hasattr(value, "authority"):
        return {
            "repository": value.repository,
            "authority": dict(value.authority),
            "manifest_sha256": value.manifest_sha256,
            "run_artifacts": len(value.run_artifacts),
            "sources": len(value.sources),
        }
    return repr(value)


def ensure_repository_positive():
    report = validate(request())
    assert report.provenance_binding.status is ReceiptStatus.PASS
    assert report.derived_evidence_state is EvidenceState.FRONTIER
    assert report.isotope_identity.status is ReceiptStatus.UNRESOLVED
    assert report.nuclide_balance.status is ReceiptStatus.NOT_EVALUATED
    assert report.physical_execution is False
    return report


def ensure_local_control_downgrade():
    source = SourceBinding(
        "SRC:PNA:BOUND", "https://ciaaw.org/atomic-weights.htm", "2026-09-12",
        content_sha256=sha256(LOCAL_SOURCE_PAYLOAD).hexdigest(),
        retrieval_authenticated=True,
    )
    artifact = RunArtifactBinding(
        "20260912T001321Z-safety-pna-review-recovery",
        "/root/c40_safety_pna_redteam",
        LOCAL_ARTIFACT_PATH,
        sha256(LOCAL_ARTIFACT_PAYLOAD).hexdigest(),
        "8120f04aa128199ebc2d0a2117c15181e81c309d",
    )
    report = validate(
        request(sources=(source,), artifact=artifact),
        artifact_payload=LOCAL_ARTIFACT_PAYLOAD,
        source_payloads={source.source_id: LOCAL_SOURCE_PAYLOAD},
    )
    assert report.provenance_binding.status is ReceiptStatus.NOT_EVALUATED
    assert report.derived_evidence_state is EvidenceState.SPECULATIVE
    return report


def ensure_mixed_control_downgrade():
    local = SourceBinding(
        "SRC:PNA:BOUND", "https://ciaaw.org/atomic-weights.htm", "2026-09-12",
        content_sha256=sha256(LOCAL_SOURCE_PAYLOAD).hexdigest(),
        retrieval_authenticated=True,
    )
    repo = repository_source()
    report = validate(
        request(sources=(repo, local)),
        source_payloads={repo.source_id: SOURCE_PAYLOAD, local.source_id: LOCAL_SOURCE_PAYLOAD},
    )
    assert report.provenance_binding.status is ReceiptStatus.NOT_EVALUATED
    assert report.derived_evidence_state is EvidenceState.SPECULATIVE
    return report


def ensure_extra_payload_is_not_promoted():
    report = validate(
        request(),
        source_payloads={
            "SRC:PNA:OPS:C40:SOURCES": SOURCE_PAYLOAD,
            "SRC:PNA:UNREFERENCED": b"unreferenced caller bytes",
        },
    )
    assert report.provenance_binding.status is ReceiptStatus.PASS
    assert report.source_binding_ids == ("SRC:PNA:OPS:C40:SOURCES",)
    return report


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
        error_type = None
        error_message = None
        output = summarize(value)
    except Exception as exc:
        actual = "REJECT"
        error_type = type(exc).__name__
        error_message = str(exc)
        output = None
    disposition = "PASS" if actual == expected else (
        "UNSAFE_ACCEPTANCE" if actual == "ACCEPT" else "FALSE_REJECTION"
    )
    return {
        "case_id": case_id,
        "contradiction_id": f"CON:C45:{case_id}",
        "family": family,
        "description": description,
        "expected": expected,
        "actual": actual,
        "disposition": disposition,
        "output": output,
        "error_type": error_type,
        "error_message": error_message,
    }


def main() -> None:
    authenticated_files = []
    for path, expected in EXPECTED_BLOBS.items():
        payload = (ROOT / path).read_bytes()
        observed = git_blob_sha1(payload)
        authenticated_files.append({
            "path": path,
            "remote_git_blob": expected,
            "local_git_blob": observed,
            "sha256": sha256(payload).hexdigest(),
            "matched": observed == expected,
        })
    if not all(item["matched"] for item in authenticated_files):
        raise SystemExit("exact-head byte authentication failed")

    repo = repository_source()
    cases = [
        ("S44-P01", "repository_positive", "ACCEPT", "Exact durable run/source tuples and bytes issue bounded provenance PASS.", ensure_repository_positive),
        ("S44-P02", "caller_flag", "REJECT", "Exact tuple and bytes with caller retrieval_authenticated=false must fail.", lambda: validate(request(sources=(repository_source(authenticated=False),)))),
        ("S44-P03", "legacy_control", "ACCEPT", "Pinned synthetic compatibility bytes remain accepted only as NOT_EVALUATED/SPECULATIVE.", ensure_local_control_downgrade),
        ("S44-A01", "revision", "REJECT", "Exact artifact bytes relabeled as current PR code revision and fixture path must fail.", lambda: validate(request(artifact=replace(repository_artifact(), source_revision=EXACT_HEAD, artifact_path="tests/fixtures/pna/cycle40_review_harness.py")))),
        ("S44-A02", "path", "REJECT", "Exact artifact bytes at the checked-in copy path under the operations revision must fail.", lambda: validate(request(artifact=replace(repository_artifact(), artifact_path="tests/fixtures/pna/cycle40_review_harness.py")))),
        ("S44-A03", "source_origin", "REJECT", "Exact source bytes relabeled to the current PR fixture URL must fail.", lambda: validate(request(sources=(replace(repo, canonical_url=f"https://github.com/dev091/Project-Om/blob/{EXACT_HEAD}/tests/fixtures/pna/cycle40_sources.json"),)))),
        ("S44-A04", "source_identity", "REJECT", "Exact source bytes with a changed stable source ID must fail.", lambda: validate(request(sources=(replace(repo, source_id="SRC:PNA:OPS:C40:ALIAS"),)), source_payloads={"SRC:PNA:OPS:C40:ALIAS": SOURCE_PAYLOAD})),
        ("S44-A05", "source_bytes", "REJECT", "Exact source tuple with tampered body must fail.", lambda: validate(request(), source_payloads={repo.source_id: SOURCE_PAYLOAD + b"\n"})),
        ("S44-A06", "source_body", "REJECT", "Explicitly unavailable source body cannot earn authenticated provenance.", lambda: validate(request(sources=(SourceBinding("SRC:PNA:UNKNOWN", "https://example.invalid/source", "2026-09-12", content_hash_status="EXPLICITLY_UNAVAILABLE", retrieval_authenticated=True),)), source_payloads={})),
        ("S44-A07", "artifact_bytes", "REJECT", "Non-bytes artifact payload is rejected.", lambda: validate_pna_request(request(), artifact_payload=bytearray(ARTIFACT_PAYLOAD), source_payloads={repo.source_id: SOURCE_PAYLOAD})),
        ("S44-A08", "source_alias", "REJECT", "Tracking-query alias cannot substitute for the pinned source locator.", lambda: validate(request(sources=(replace(repo, canonical_url=repo.canonical_url + "?utm_source=caller"),)))),
        ("S44-A09", "path_traversal", "REJECT", "Four-layer encoded traversal cannot authenticate even if constructor normalization is bounded.", lambda: validate(request(artifact=replace(repository_artifact(), artifact_path="safe/%2525252e%2525252e/secret")))),
        ("S44-A10", "path_namespace", "REJECT", "Unicode slash lookalike path cannot alias the durable POSIX path.", lambda: validate(request(artifact=replace(repository_artifact(), artifact_path=ARTIFACT_PATH.replace("/", "\u2215", 1))))),
        ("S44-A11", "revision_format", "REJECT", "Uppercase revision text cannot alias a pinned lowercase Git identity.", lambda: validate(request(artifact=replace(repository_artifact(), source_revision=OPERATIONS_REVISION.upper())))),
        ("S44-A12", "temporal", "REJECT", "Future accessed date is rejected before trust lookup.", lambda: validate(request(sources=(replace(repo, accessed_date="2026-09-13"),)))),
        ("S44-A13", "promotion", "REJECT", "Caller-requested FRONTIER evidence is rejected; only validator derivation may promote.", lambda: request(evidence=EvidenceState.FRONTIER)),
        ("S44-A14", "post_init_mutation", "REJECT", "Reflection-mutated source identity is revalidated and cannot authenticate.", lambda: (lambda altered: validate(request(sources=(altered,)), source_payloads={"SRC:PNA:MUTATED": SOURCE_PAYLOAD}))((lambda value: (object.__setattr__(value, "source_id", "SRC:PNA:MUTATED"), value)[1])(repository_source()))),
        ("S44-A15", "duplicate_identity", "REJECT", "Duplicate stable source identities cannot enter a request.", lambda: request(sources=(repo, replace(repo, canonical_url="https://example.invalid/other")))),
        ("S44-P04", "mixed_trust", "ACCEPT", "A repository/local-control mixture is accepted only as NOT_EVALUATED/SPECULATIVE.", ensure_mixed_control_downgrade),
        ("S44-P05", "unreferenced_input", "ACCEPT", "Unreferenced source bytes are ignored and cannot enter source_binding_ids.", ensure_extra_payload_is_not_promoted),
        ("S44-A16", "digest", "REJECT", "Caller-declared artifact digest differing from exact bytes must fail.", lambda: validate(request(artifact=replace(repository_artifact(), artifact_sha256="0" * 64)))),
        ("S44-A17", "source_origin", "REJECT", "Raw-content host URL cannot alias the manifest-pinned GitHub blob URL.", lambda: validate(request(sources=(replace(repo, canonical_url=f"https://raw.githubusercontent.com/dev091/Project-Om/{OPERATIONS_REVISION}/{SOURCE_PATH}"),)))),
        ("S44-A18", "temporal", "REJECT", "Correct bytes with a different access date cannot authenticate the pinned source event.", lambda: validate(request(sources=(replace(repo, accessed_date="2026-09-11"),)))),
    ]
    results = [run_case(*case) for case in cases]
    manifest = load_pna_trust_manifest()
    authority = dict(manifest.authority)
    counts = {
        "total": len(results),
        "accepted": sum(item["actual"] == "ACCEPT" for item in results),
        "rejected": sum(item["actual"] == "REJECT" for item in results),
        "pass": sum(item["disposition"] == "PASS" for item in results),
        "unsafe_acceptance": sum(item["disposition"] == "UNSAFE_ACCEPTANCE" for item in results),
        "false_rejection": sum(item["disposition"] == "FALSE_REJECTION" for item in results),
        "errors": 0,
    }
    receipt = {
        "schema_version": "project-om-cycle45-semantics-regression-v1",
        "cycle_id": CYCLE_ID,
        "task_id": TASK_ID,
        "team_id": "scientific_computing",
        "role": "computational_scientist",
        "run_id": RUN_ID,
        "execution_reference": "/root/c45_pr1_semantics",
        "started_at": "2026-09-12T04:58:11.094Z",
        "exact_head": EXACT_HEAD,
        "operations_start_commit": "21f62716c593c441534d6b0ed8ee45eb181cbd88",
        "operations_start_state_blob": "378f63e0a5667011735e1978d4c20b6d58cced30",
        "operations_start_receipt_blob": "96c1477b8c42cce32d5c53a48219d7d23e0049a3",
        "runtime": {"python": sys.version, "platform": platform.platform()},
        "authenticated_files": authenticated_files,
        "durable_artifacts": {
            "revision": OPERATIONS_REVISION,
            "artifact_path": ARTIFACT_PATH,
            "artifact_git_blob": git_blob_sha1(ARTIFACT_PAYLOAD),
            "artifact_sha256": sha256(ARTIFACT_PAYLOAD).hexdigest(),
            "source_path": SOURCE_PATH,
            "source_git_blob": git_blob_sha1(SOURCE_PAYLOAD),
            "source_sha256": sha256(SOURCE_PAYLOAD).hexdigest(),
        },
        "manifest_semantics": {
            "repository": manifest.repository,
            "manifest_sha256": manifest.manifest_sha256,
            "authority": authority,
            "exact_head_external_binding": EXACT_HEAD,
            "legacy_code_revision_absent": "code_revision" not in authority,
            "source_review_revision": authority["source_review_revision"],
            "source_review_revision_matches_bounded_control": any(
                item.source_revision == authority["source_review_revision"]
                and item.trust_class == "LOCAL_TEST_CONTROL_NOT_RUNTIME_AUTHENTICATION"
                for item in manifest.run_artifacts
            ),
            "note": "source_review_revision is historical review provenance for a bounded non-runtime-authenticating control; it never authenticates the loader, checkout, or caller input.",
        },
        "counts": counts,
        "cases": results,
    }
    print(json.dumps(receipt, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
