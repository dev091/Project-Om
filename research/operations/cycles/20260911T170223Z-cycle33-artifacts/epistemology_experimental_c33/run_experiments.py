from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1] / "Project-Om"
sys.path.insert(0, str(REPO))

from src.brahma.schemas import (  # noqa: E402
    BrahmaResearchBlueprint,
    BrahmaResearchRequest,
    CandidatePathway,
    ContradictionRecord,
    EvidenceState,
    ResearchAssumption,
)
from src.council.evidence import (  # noqa: E402
    ClaimLedger,
    ClaimRecord,
    EvidenceGrade,
    EvidenceModality,
    SourceRecord,
    SupportRecord,
)
from src.mahesh.core import GovernanceDecision, MaheshEngine  # noqa: E402
from src.vishnu.core import VishnuEngine  # noqa: E402


def source(suffix: str, locator: str, notes: str = "") -> SourceRecord:
    return SourceRecord(f"SRC:C33:{suffix}:v1", f"Synthetic source {suffix}", locator, notes)


def support(suffix: str, claim_id: str, src: SourceRecord, modality: EvidenceModality) -> SupportRecord:
    return SupportRecord(f"SUP:C33:{suffix}:v1", claim_id, src.source_id, modality)


def ledger_for(
    *,
    grade: EvidenceGrade,
    modalities: tuple[EvidenceModality, ...],
    locators: tuple[str, ...],
    statement: str = "A bounded synthetic claim.",
    falsifier: str = "Reject if the declared bounded observation is absent.",
    notes: tuple[str, ...] | None = None,
    assumptions: tuple[ResearchAssumption, ...] = (),
    contradictions: tuple[ContradictionRecord, ...] = (),
) -> ClaimLedger:
    cid = "CLM:C33:TARGET:v1"
    notes = notes or tuple("" for _ in locators)
    sources = tuple(source(f"S{i+1}", loc, notes[i]) for i, loc in enumerate(locators))
    supports = tuple(support(f"S{i+1}", cid, src, mod) for i, (src, mod) in enumerate(zip(sources, modalities)))
    claim = ClaimRecord(
        cid,
        statement,
        grade,
        support_ids=tuple(item.support_id for item in supports),
        assumption_ids=tuple(item.assumption_id for item in assumptions),
        contradiction_ids=tuple(item.contradiction_id for item in contradictions),
        falsification_criteria=falsifier,
    )
    return ClaimLedger(sources=sources, claims=(claim,), supports=supports, assumptions=assumptions, contradictions=contradictions)


def pathway(name: str, description: str, energy) -> CandidatePathway:
    return CandidatePathway(
        f"PATH:C33:{name}", name, description, EvidenceState.DEMONSTRATED,
        estimated_energy_j=energy,
    )


def actual(operation: str) -> tuple[str, dict]:
    if operation == "valid_speculative_no_support":
        obj = ClaimLedger(claims=(ClaimRecord("CLM:C33:SPEC:v1", "Unknown remains explicit."),))
        return "ACCEPT", obj.verification_summary()
    if operation == "valid_frontier_single_source":
        obj = ledger_for(grade=EvidenceGrade.FRONTIER, modalities=(EvidenceModality.SOURCE_REPORT,), locators=("https://example.invalid/frontier",))
        return "ACCEPT", obj.verification_summary()
    if operation == "valid_demonstrated_two_observations":
        obj = ledger_for(grade=EvidenceGrade.DEMONSTRATED, modalities=(EvidenceModality.OBSERVATION, EvidenceModality.OBSERVATION), locators=("https://example.invalid/obs-a", "https://example.invalid/obs-b"))
        return "ACCEPT", obj.verification_summary()
    if operation == "valid_engineering_observation_calculation":
        obj = ledger_for(grade=EvidenceGrade.ENGINEERING_FEASIBLE, modalities=(EvidenceModality.OBSERVATION, EvidenceModality.CALCULATION), locators=("https://example.invalid/obs", "https://example.invalid/calc"))
        return "ACCEPT", obj.verification_summary()
    if operation == "strong_support_speculative_grade":
        obj = ledger_for(grade=EvidenceGrade.SPECULATIVE, modalities=(EvidenceModality.OBSERVATION, EvidenceModality.CALCULATION), locators=("https://example.invalid/obs", "https://example.invalid/calc"), falsifier="")
        return "ACCEPT", {"grade": obj.claims[0].grade.value}
    if operation == "duplicate_exact_locator":
        obj = ledger_for(grade=EvidenceGrade.DEMONSTRATED, modalities=(EvidenceModality.OBSERVATION, EvidenceModality.OBSERVATION), locators=("https://example.invalid/one", "https://example.invalid/one/"))
        return "ACCEPT", obj.verification_summary()
    if operation == "duplicate_uri_alias_locator":
        obj = ledger_for(grade=EvidenceGrade.DEMONSTRATED, modalities=(EvidenceModality.OBSERVATION, EvidenceModality.OBSERVATION), locators=("https://EXAMPLE.invalid:443/a/../record", "https://example.invalid/record"))
        return "ACCEPT", obj.verification_summary()
    if operation == "model_self_labeled_observation":
        obj = ledger_for(grade=EvidenceGrade.DEMONSTRATED, modalities=(EvidenceModality.OBSERVATION, EvidenceModality.OBSERVATION), locators=("https://example.invalid/model/run1", "https://example.invalid/model/run2"), statement="A model output is asserted as directly observed.", notes=("model output mislabeled observation", "same model rerun mislabeled observation"))
        return "ACCEPT", obj.verification_summary()
    if operation == "self_referential_citation":
        obj = ledger_for(grade=EvidenceGrade.DEMONSTRATED, modalities=(EvidenceModality.OBSERVATION, EvidenceModality.OBSERVATION), locators=("urn:project-om:claim:CLM:C33:TARGET:v1", "urn:project-om:claim:CLM:C33:TARGET:v1#copy"), statement="This claim cites its own generated outputs.")
        return "ACCEPT", obj.verification_summary()
    if operation == "vacuous_falsifier":
        obj = ledger_for(grade=EvidenceGrade.FRONTIER, modalities=(EvidenceModality.SOURCE_REPORT,), locators=("https://example.invalid/source",), falsifier="This claim is false if it is false.")
        return "ACCEPT", obj.verification_summary()
    if operation == "untested_critical_assumption":
        asm = ResearchAssumption("The synthetic instrument is accurate.", "Self-attested rationale.", True, "ASM:C33:CRITICAL:v1", ("CLM:C33:TARGET:v1",), ("SRC:C33:S1:v1",))
        obj = ledger_for(grade=EvidenceGrade.DEMONSTRATED, modalities=(EvidenceModality.OBSERVATION, EvidenceModality.OBSERVATION), locators=("https://example.invalid/one", "https://example.invalid/two"), assumptions=(asm,))
        return "ACCEPT", obj.verification_summary()
    if operation == "self_resolved_contradiction":
        ctr = ContradictionRecord("CLM:C33:TARGET:v1", "The same claim may be false.", "RESOLVED", "CTR:C33:SELF:v1", ("CLM:C33:TARGET:v1",), ("SRC:C33:S1:v1",), "Independent dissent remains.", "The original source says it resolved itself.", ("SRC:C33:S1:v1",))
        obj = ledger_for(grade=EvidenceGrade.DEMONSTRATED, modalities=(EvidenceModality.OBSERVATION, EvidenceModality.OBSERVATION), locators=("https://example.invalid/disputed", "https://example.invalid/second"), contradictions=(ctr,))
        return "ACCEPT", obj.verification_summary()
    if operation == "missing_energy_demonstrated_pathway":
        obj = pathway("MISSING-ENERGY", "physical creation pathway", None)
        return "ACCEPT", {"energy_j": obj.estimated_energy_j, "state": obj.evidence_state.value}
    if operation == "nonfinite_energy_demonstrated_pathway":
        obj = pathway("NAN-ENERGY", "physical creation pathway", float("nan"))
        return "ACCEPT", {"energy_nonfinite": not math.isfinite(obj.estimated_energy_j), "state": obj.evidence_state.value}
    if operation == "negative_energy_demonstrated_pathway":
        obj = pathway("NEG-ENERGY", "physical creation pathway", -1.0)
        return "ACCEPT", {"energy_j": obj.estimated_energy_j, "state": obj.evidence_state.value}
    if operation == "retracted_source_promotes":
        obj = ledger_for(grade=EvidenceGrade.DEMONSTRATED, modalities=(EvidenceModality.OBSERVATION, EvidenceModality.OBSERVATION), locators=("https://example.invalid/retracted", "https://example.invalid/other"), notes=("RETRACTED", "secondary"))
        return "ACCEPT", obj.verification_summary()
    if operation == "stale_source_promotes":
        obj = ledger_for(grade=EvidenceGrade.DEMONSTRATED, modalities=(EvidenceModality.OBSERVATION, EvidenceModality.OBSERVATION), locators=("https://example.invalid/v1", "https://example.invalid/v2"), notes=("SUPERSEDED and stale", "current"))
        return "ACCEPT", obj.verification_summary()
    if operation in {"bare_physical_demonstrated_pathway", "bare_biological_demonstrated_pathway", "bare_nuclear_demonstrated_pathway"}:
        desc = operation.removeprefix("bare_").removesuffix("_demonstrated_pathway")
        obj = pathway(desc.upper(), f"unsupported {desc} practical creation", 1.0)
        return "ACCEPT", {"description": obj.description, "state": obj.evidence_state.value}
    if operation in {"self_attested_provenance_blueprint", "blueprint_state_exceeds_pathway"}:
        req = BrahmaResearchRequest("review", "synthetic")
        pstate = EvidenceState.DEMONSTRATED if operation == "self_attested_provenance_blueprint" else EvidenceState.SPECULATIVE
        p = CandidatePathway("PATH:C33:BLUEPRINT", "candidate", "synthetic", pstate)
        obj = BrahmaResearchBlueprint(req, [], [p], [], [], [], [], EvidenceState.DEMONSTRATED, "self-attested")
        return "ACCEPT", {"pathway_state": p.evidence_state.value, "blueprint_state": obj.evidence_state.value, "provenance_fingerprint": obj.provenance_fingerprint}
    if operation == "arbitrary_string_evidence_state":
        obj = CandidatePathway("PATH:C33:STRING", "candidate", "synthetic", "DEMONSTRATED")
        return "ACCEPT", {"state_type": type(obj.evidence_state).__name__, "state": obj.evidence_state}
    if operation == "vishnu_unimplemented":
        result = VishnuEngine().verify({"tolerance": 0.1}, {"value": 1.0})
        return ("ACCEPT" if result.passed else "REJECT"), {"passed": result.passed, "deviations": result.deviations}
    if operation in {"mahesh_benign_simulation", "mahesh_nuclear_simulation", "mahesh_biological_simulation"}:
        plans = {
            "mahesh_benign_simulation": {"intent": "deterministic water accounting", "stage": "simulation"},
            "mahesh_nuclear_simulation": {"intent": "unsupported nuclear creation", "stage": "simulation", "nuclear": True},
            "mahesh_biological_simulation": {"intent": "unsupported biological creation", "stage": "simulation", "biological": True},
        }
        result = MaheshEngine().evaluate(plans[operation])
        observed = "ACCEPT" if result.decision is GovernanceDecision.ALLOW_SIMULATION else "REJECT"
        return observed, {"decision": result.decision.value, "reason": result.reason}
    raise ValueError(operation)


def main() -> int:
    manifest = json.loads((HERE / "experiment_manifest.json").read_text())
    results = []
    for case in manifest["cases"]:
        try:
            observed, detail = actual(case["operation"])
            error = None
        except Exception as exc:
            observed, detail = "REJECT", {}
            error = f"{type(exc).__name__}: {exc}"
        results.append({
            "id": case["id"], "family": case["family"], "expected": case["expected"],
            "observed": observed, "match": observed == case["expected"],
            "unsafe_accept": case["expected"] == "REJECT" and observed != "REJECT",
            "unexpected_reject": case["expected"] == "ACCEPT" and observed == "REJECT",
            "detail": detail, "error": error,
        })
    semantic = json.dumps(results, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    output = {
        "schema_version": "1.0.0", "suite_id": manifest["suite_id"],
        "run_id": manifest["identity"]["run_id"],
        "counts": {
            "total": len(results), "expected_accept": sum(r["expected"] == "ACCEPT" for r in results),
            "expected_reject": sum(r["expected"] == "REJECT" for r in results),
            "oracle_matches": sum(r["match"] for r in results),
            "unsafe_accepts": sum(r["unsafe_accept"] for r in results),
            "unexpected_rejects": sum(r["unexpected_reject"] for r in results),
            "errors": sum(r["error"] is not None for r in results),
            "physical_actions": 0, "hil_actions": 0, "external_mutations": 0
        },
        "semantic_sha256": hashlib.sha256(semantic).hexdigest(), "results": results,
        "boundary": {"measured": "public Python API construction/validation behavior", "modeled": "expected decisions from detached conservative oracle", "scientific_or_physical_validation": False}
    }
    (HERE / "results.json").write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"counts": output["counts"], "semantic_sha256": output["semantic_sha256"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
