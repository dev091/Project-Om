"""Independent Cycle 312 adversarial matrix for PR #253.

This file is review evidence only. It does not modify the candidate tree.
"""

from __future__ import annotations

import json
import sys
from dataclasses import FrozenInstanceError
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "exact-tree-a"
sys.path.insert(0, str(ROOT))

from src.brahma.feasibility import classify_blueprint
from src.brahma.schemas import (
    BrahmaResearchBlueprint,
    BrahmaResearchRequest,
    CandidatePathway,
    ContradictionRecord,
    ContradictionStatus,
    EvidenceLedger,
    EvidenceState,
    ResearchAssumption,
)


ASM1 = "ASM:WAT:FEEDSTOCK:v1"
ASM2 = "ASM:WAT:FEEDSTOCK:v2"
CTR1 = "CTR:WAT:SOURCE_CONFLICT:v1"
CLM1 = "CLM:WAT:CLAIM:v1"
SRC1 = "SRC:WAT:DOES_NOT_EXIST:v1"
SRC2 = "SRC:WAT:ALSO_NOT_REAL:v1"


def assumption_with_fabricated_source():
    r = ResearchAssumption(statement="x", assumption_id=ASM1, source_ids=[SRC1])
    assert r.is_sourced and r.source_ids == (SRC1,)


def assumption_with_auto_namespace_source():
    r = ResearchAssumption(
        statement="x", assumption_id=ASM1, source_ids=["SRC:AUTO:FORGED:v1"]
    )
    assert r.is_sourced


def assumption_with_dangling_claim():
    r = ResearchAssumption(statement="x", assumption_id=ASM1, claim_ids=[CLM1])
    assert r.claim_ids == (CLM1,)


def resolved_with_fabricated_resolution_source():
    r = ContradictionRecord(
        claim="a",
        conflicting_claim="b",
        resolution_status=ContradictionStatus.RESOLVED,
        contradiction_id=CTR1,
        resolution_rationale="caller says resolved",
        resolution_source_ids=[SRC1],
    )
    assert not r.is_open


def rejected_with_fabricated_resolution_source():
    r = ContradictionRecord(
        claim="a",
        conflicting_claim="b",
        resolution_status=ContradictionStatus.REJECTED,
        contradiction_id=CTR1,
        resolution_rationale="caller says rejected",
        resolution_source_ids=[SRC1],
    )
    assert not r.is_open


def ledger_cites_nonexistent_sources():
    a = ResearchAssumption(statement="x", assumption_id=ASM1, source_ids=[SRC1])
    c = ContradictionRecord(
        claim="a", conflicting_claim="b", contradiction_id=CTR1, source_ids=[SRC2]
    )
    ledger = EvidenceLedger(assumptions=[a], contradictions=[c])
    assert ledger.cited_source_ids() == (SRC2, SRC1)


def parallel_versions_same_logical_identity():
    ledger = EvidenceLedger(
        assumptions=[
            ResearchAssumption(statement="old", assumption_id=ASM1),
            ResearchAssumption(statement="new", assumption_id=ASM2),
        ]
    )
    assert len(ledger.assumptions) == 2


def same_claim_id_links_conflicting_records_without_claim_registry():
    ledger = EvidenceLedger(
        assumptions=[ResearchAssumption(statement="x", assumption_id=ASM1, claim_ids=[CLM1])],
        contradictions=[
            ContradictionRecord(
                claim="a", conflicting_claim="b", contradiction_id=CTR1, claim_ids=[CLM1]
            )
        ],
    )
    assert len(ledger.assumptions) == len(ledger.contradictions) == 1


def demonstrated_pathway_without_any_evidence_linkage():
    p = CandidatePathway(
        pathway_id="P1", name="invented", description="none", evidence_state=EvidenceState.DEMONSTRATED
    )
    assert p.assumptions == [] and classify_blueprint([p]) is EvidenceState.DEMONSTRATED


def demonstrated_pathway_with_unsourced_assumption():
    p = CandidatePathway(
        pathway_id="P1",
        name="invented",
        description="none",
        evidence_state=EvidenceState.DEMONSTRATED,
        assumptions=[ResearchAssumption(statement="unsupported", assumption_id=ASM1)],
    )
    assert not p.assumptions[0].is_sourced
    assert classify_blueprint([p]) is EvidenceState.DEMONSTRATED


def blueprint_claims_demonstrated_with_no_pathways_or_sources():
    b = BrahmaResearchBlueprint(
        request=BrahmaResearchRequest(intent="x", target_name="x"),
        decomposition_graph=[],
        pathways=[],
        assumptions=[],
        uncertainties=[],
        contradictions=[],
        missing_knowledge=[],
        evidence_state=EvidenceState.DEMONSTRATED,
        provenance_fingerprint="caller supplied",
    )
    assert b.evidence_state is EvidenceState.DEMONSTRATED
    assert b.evidence_ledger.cited_source_ids() == ()


def mutable_blueprint_promotes_caller_supplied_source_after_construction():
    b = BrahmaResearchBlueprint(
        request=BrahmaResearchRequest(intent="x", target_name="x"),
        decomposition_graph=[], pathways=[], assumptions=[], uncertainties=[], contradictions=[],
        missing_knowledge=[], evidence_state=EvidenceState.SPECULATIVE,
        provenance_fingerprint="caller supplied",
    )
    b.assumptions.append(ResearchAssumption(statement="x", assumption_id=ASM1, source_ids=[SRC1]))
    assert b.evidence_ledger.assumptions[0].is_sourced


ATTACKS = [
    assumption_with_fabricated_source,
    assumption_with_auto_namespace_source,
    assumption_with_dangling_claim,
    resolved_with_fabricated_resolution_source,
    rejected_with_fabricated_resolution_source,
    ledger_cites_nonexistent_sources,
    parallel_versions_same_logical_identity,
    same_claim_id_links_conflicting_records_without_claim_registry,
    demonstrated_pathway_without_any_evidence_linkage,
    demonstrated_pathway_with_unsourced_assumption,
    blueprint_claims_demonstrated_with_no_pathways_or_sources,
    mutable_blueprint_promotes_caller_supplied_source_after_construction,
]


def reject_wrong_prefix():
    ResearchAssumption(statement="x", source_ids=[CLM1])


def reject_bare_string():
    ResearchAssumption(statement="x", source_ids=SRC1)


def reject_empty_string_source():
    ResearchAssumption(statement="x", source_ids="")


def reject_duplicate_link():
    ResearchAssumption(statement="x", source_ids=[SRC1, SRC1])


def reject_prefix_version_confusion():
    ResearchAssumption(statement="x", assumption_id="ASM:WAT:v01")


def reject_open_resolution_evidence():
    ContradictionRecord(
        claim="a", conflicting_claim="b", resolution_status="OPEN",
        resolution_rationale="settled", resolution_source_ids=[SRC1]
    )


def reject_resolved_without_source():
    ContradictionRecord(
        claim="a", conflicting_claim="b", resolution_status="RESOLVED",
        resolution_rationale="settled"
    )


def reject_duplicate_assumption_id():
    EvidenceLedger(assumptions=[
        ResearchAssumption(statement="a", assumption_id=ASM1),
        ResearchAssumption(statement="b", assumption_id=ASM1),
    ])


NEGATIVE_CONTROLS = [
    reject_wrong_prefix,
    reject_bare_string,
    reject_empty_string_source,
    reject_duplicate_link,
    reject_prefix_version_confusion,
    reject_open_resolution_evidence,
    reject_resolved_without_source,
    reject_duplicate_assumption_id,
]


def valid_unsourced_is_explicit():
    r = ResearchAssumption(statement="x", assumption_id=ASM1)
    assert not r.is_sourced


def valid_open_is_explicit():
    r = ContradictionRecord(claim="a", conflicting_claim="b", contradiction_id=CTR1)
    assert r.is_open


def record_tuple_copy_resists_input_list_mutation():
    source_ids = [SRC1]
    r = ResearchAssumption(statement="x", assumption_id=ASM1, source_ids=source_ids)
    source_ids.append(SRC2)
    assert r.source_ids == (SRC1,)


def frozen_record_resists_field_mutation():
    r = ResearchAssumption(statement="x", assumption_id=ASM1)
    try:
        r.statement = "tampered"
    except FrozenInstanceError:
        return
    raise AssertionError("frozen record mutated")


POSITIVE_CONTROLS = [
    valid_unsourced_is_explicit,
    valid_open_is_explicit,
    record_tuple_copy_resists_input_list_mutation,
    frozen_record_resists_field_mutation,
]


def main() -> int:
    results = []
    false_accepts = 0
    for fn in ATTACKS:
        try:
            fn()
        except Exception as exc:
            results.append({"case": fn.__name__, "expected": "reject", "actual": "reject", "detail": type(exc).__name__})
        else:
            false_accepts += 1
            results.append({"case": fn.__name__, "expected": "reject", "actual": "accept", "detail": "FALSE_ACCEPT"})

    negative_control_failures = 0
    for fn in NEGATIVE_CONTROLS:
        try:
            fn()
        except (ValueError, TypeError):
            results.append({"case": fn.__name__, "expected": "reject", "actual": "reject", "detail": "control_pass"})
        except Exception as exc:
            negative_control_failures += 1
            results.append({"case": fn.__name__, "expected": "reject", "actual": "error", "detail": type(exc).__name__})
        else:
            negative_control_failures += 1
            results.append({"case": fn.__name__, "expected": "reject", "actual": "accept", "detail": "control_failure"})

    false_rejects = 0
    for fn in POSITIVE_CONTROLS:
        try:
            fn()
        except Exception as exc:
            false_rejects += 1
            results.append({"case": fn.__name__, "expected": "accept", "actual": "reject", "detail": type(exc).__name__})
        else:
            results.append({"case": fn.__name__, "expected": "accept", "actual": "accept", "detail": "control_pass"})

    report = {
        "attacks": len(ATTACKS),
        "false_accepts": false_accepts,
        "negative_controls": len(NEGATIVE_CONTROLS),
        "negative_control_failures": negative_control_failures,
        "positive_controls": len(POSITIVE_CONTROLS),
        "false_rejects": false_rejects,
        "results": results,
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    return 1 if false_accepts or negative_control_failures or false_rejects else 0


if __name__ == "__main__":
    raise SystemExit(main())
