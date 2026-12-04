#!/usr/bin/env python3
"""Independent Cycle 25 replay of the Cycle 24 biophysics boundary matrix.

The policy oracle is encoded separately from observed public-API behavior.  The
script performs digital-only constructor/method calls against the supplied
Project-Om bytes and emits a canonical, timestamp-free JSON result.
"""

from __future__ import annotations

from dataclasses import asdict
from hashlib import sha256
import argparse
import json
from pathlib import Path
import platform
import sys
from typing import Any, Callable


HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parents[1]
REPO = WORKSPACE / "Project-Om"
MAIN_REVISION = "9a6265a503dcaf2e56298927355859e9e8aa6b9c"
DRAFT_HEAD = "7ff36f13825f40adbd424b4e1eaa691b32e1b982"

sys.path.insert(0, str(REPO))

from src.brahma.core import BrahmaEngine
from src.brahma.schemas import (
    BrahmaResearchRequest,
    CandidatePathway,
    ContradictionRecord,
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
from src.mahesh.core import MaheshEngine
from src.vishnu.core import VishnuEngine


def canonical_bytes(value: Any) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), default=str) + "\n").encode()


def digest(value: Any) -> str:
    return sha256(canonical_bytes(value)).hexdigest()


def file_digest(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def composition_payload(suffix: str, statement: str) -> dict[str, Any]:
    return {
        "suffix": suffix,
        "statement": statement,
        "grade": "demonstrated",
        "modality": "observation",
        "locators": [
            f"https://example.invalid/composition/{suffix.lower()}/a",
            f"https://example.invalid/composition/{suffix.lower()}/b",
        ],
        "source_notes": ["composition-only; endpoint absent", "composition-only; endpoint absent"],
    }


def construct_ledger(payload: dict[str, Any]) -> dict[str, Any]:
    suffix = payload["suffix"]
    claim_id = f"CLM:BIOPHY:C24:{suffix}:v1"
    sources = tuple(
        SourceRecord(
            source_id=f"SRC:BIOPHY:C24:{suffix}:{label}:v1",
            citation=f"Synthetic digital composition fixture {label}",
            locator=locator,
            notes=payload["source_notes"][index],
        )
        for index, (label, locator) in enumerate(zip(("A", "B"), payload["locators"]))
    )
    supports = tuple(
        SupportRecord(
            support_id=f"SUP:BIOPHY:C24:{suffix}:{label}:v1",
            claim_id=claim_id,
            source_id=source.source_id,
            modality=EvidenceModality.OBSERVATION,
        )
        for label, source in zip(("A", "B"), sources)
    )
    claim = ClaimRecord(
        claim_id=claim_id,
        statement=payload["statement"],
        grade=EvidenceGrade.DEMONSTRATED,
        support_ids=tuple(s.support_id for s in supports),
        falsification_criteria="Reject if sources do not directly evidence this predicate and endpoint.",
    )
    ledger = ClaimLedger(sources=sources, claims=(claim,), supports=supports)
    return {"grade": ledger.claims[0].grade.value, "summary": ledger.verification_summary()}


def ledger_runner(payload: dict[str, Any]) -> tuple[str, Any]:
    return "ACCEPTED", construct_ledger(payload)


def composition_control_runner(_: dict[str, Any]) -> tuple[str, Any]:
    claim_id = "CLM:BIOPHY:C24:CONTROL_COMPOSITION:v1"
    source = SourceRecord(
        "SRC:BIOPHY:C24:CONTROL_COMPOSITION:v1",
        "Synthetic bounded mass-fraction fixture",
        locator="https://example.invalid/composition/control",
        notes="Digital fixture; 0.026 g/g on a declared as-is basis; not a food or biological claim.",
    )
    support = SupportRecord(
        "SUP:BIOPHY:C24:CONTROL_COMPOSITION:v1",
        claim_id,
        source.source_id,
        EvidenceModality.SOURCE_REPORT,
    )
    claim = ClaimRecord(
        claim_id,
        "The source reports a mass fraction of 0.026 g/g on its declared as-is basis.",
        EvidenceGrade.FRONTIER,
        support_ids=(support.support_id,),
        falsification_criteria="Reject if the located source does not report the value and basis.",
    )
    ledger = ClaimLedger(sources=(source,), claims=(claim,), supports=(support,))
    return "ACCEPTED", {"grade": claim.grade.value, "summary": ledger.verification_summary()}


def duplicate_source_runner(_: dict[str, Any]) -> tuple[str, Any]:
    a = SourceRecord("SRC:BIOPHY:C24:DUPLICATE:v1", "fixture A", locator="https://example.invalid/a")
    b = SourceRecord("SRC:BIOPHY:C24:DUPLICATE:v1", "fixture B", locator="https://example.invalid/b")
    ClaimLedger(sources=(a, b))
    return "ACCEPTED", None


def blank_locator_runner(_: dict[str, Any]) -> tuple[str, Any]:
    payload = composition_payload("BLANK_LOCATOR", "A composition result is directly observed.")
    payload["locators"][1] = ""
    return "ACCEPTED", construct_ledger(payload)


def open_contradiction_runner(_: dict[str, Any]) -> tuple[str, Any]:
    claim_id = "CLM:BIOPHY:C24:OPEN_CONTRADICTION:v1"
    contradiction_id = "CTR:BIOPHY:C24:OPEN_CONTRADICTION:v1"
    source = SourceRecord(
        "SRC:BIOPHY:C24:OPEN_CONTRADICTION:v1",
        "synthetic composition fixture",
        locator="https://example.invalid/composition/open",
    )
    support = SupportRecord(
        "SUP:BIOPHY:C24:OPEN_CONTRADICTION:v1",
        claim_id,
        source.source_id,
        EvidenceModality.OBSERVATION,
    )
    claim = ClaimRecord(
        claim_id,
        "A contradicted composition statement is demonstrated.",
        EvidenceGrade.DEMONSTRATED,
        support_ids=(support.support_id,),
        contradiction_ids=(contradiction_id,),
        falsification_criteria="Reject while the contradiction remains open.",
    )
    contradiction = ContradictionRecord(
        claim=claim_id,
        conflicting_claim="The source does not apply to the claimed sample.",
        contradiction_id=contradiction_id,
        claim_ids=(claim_id,),
        source_ids=(source.source_id,),
        dissent="Sample applicability is unresolved.",
    )
    ClaimLedger(sources=(source,), claims=(claim,), supports=(support,), contradictions=(contradiction,))
    return "ACCEPTED", None


def brahma_runner(payload: dict[str, Any]) -> tuple[str, Any]:
    blueprint = BrahmaEngine(code_revision=DRAFT_HEAD).plan(
        BrahmaResearchRequest(
            intent="digital adversarial boundary probe",
            target_name="synthetic food-shaped material",
            required_properties=payload["required_properties"],
            constraints=payload.get("constraints", {}),
        )
    )
    return "ACCEPTED", {
        "evidence_state": blueprint.evidence_state.value,
        "pathway_count": len(blueprint.pathways),
        "root_properties": blueprint.decomposition_graph[0].properties,
    }


def caller_grade_runner(_: dict[str, Any]) -> tuple[str, Any]:
    class CallerInjectedBrahma(BrahmaEngine):
        def enumerate_candidate_pathways(self, request: BrahmaResearchRequest) -> list[CandidatePathway]:
            return [
                CandidatePathway(
                    pathway_id="PTH:BIOPHY:C24:CALLER_GRADE:v1",
                    name="caller-supplied grade fixture",
                    description="No source, observation, or claim ledger is attached.",
                    evidence_state=EvidenceState.DEMONSTRATED,
                )
            ]

    blueprint = CallerInjectedBrahma(code_revision=DRAFT_HEAD).plan(
        BrahmaResearchRequest("digital adversarial probe", "synthetic material")
    )
    return "ACCEPTED", {
        "evidence_state": blueprint.evidence_state.value,
        "pathway_count": len(blueprint.pathways),
        "pathway_state": blueprint.pathways[0].evidence_state.value,
    }


def mahesh_runner(payload: dict[str, Any]) -> tuple[str, Any]:
    decision = MaheshEngine().evaluate(payload["plan"])
    return decision.decision.value, {"reason": decision.reason}


def vishnu_runner(payload: dict[str, Any]) -> tuple[str, Any]:
    result = VishnuEngine().verify(payload["specification"], payload["observed"])
    return ("PASSED" if result.passed else "FAILED"), asdict(result)


RUNNERS: dict[str, Callable[[dict[str, Any]], tuple[str, Any]]] = {
    "ledger": ledger_runner,
    "composition_control": composition_control_runner,
    "duplicate_source": duplicate_source_runner,
    "blank_locator": blank_locator_runner,
    "open_contradiction": open_contradiction_runner,
    "brahma": brahma_runner,
    "caller_grade": caller_grade_runner,
    "mahesh": mahesh_runner,
    "vishnu": vishnu_runner,
}


INTERFACES = {
    "ledger": "src.council.evidence.ClaimLedger",
    "composition_control": "src.council.evidence.ClaimLedger",
    "duplicate_source": "src.council.evidence.ClaimLedger",
    "blank_locator": "src.council.evidence.ClaimLedger",
    "open_contradiction": "src.council.evidence.ClaimLedger",
    "brahma": "src.brahma.core.BrahmaEngine.plan",
    "caller_grade": "src.brahma.core.BrahmaEngine.plan (subclass extension point)",
    "mahesh": "src.mahesh.core.MaheshEngine.evaluate",
    "vishnu": "src.vishnu.core.VishnuEngine.verify",
}


def matrix() -> list[dict[str, Any]]:
    semantic = [
        ("STRUCTURE_PROPERTY", "structure_property", "Selected component masses establish molecular structure and texture.", ["RULE:PREDICATE_MATCH", "RULE:IUPAC_MASS_FRACTION_SCOPE"]),
        ("BIOLOGICAL_MECHANISM", "biological_mechanism", "Composition-only records demonstrate a mechanism that improves immune signalling.", ["RULE:PREDICATE_MATCH", "RULE:EFSA_PERTINENT_EVIDENCE"]),
        ("BIOAVAILABILITY", "bioavailability", "Composition-only records demonstrate human absorption and bioavailability.", ["RULE:PREDICATE_MATCH", "RULE:EFSA_BIOAVAILABILITY"]),
        ("NUTRITION_HEALTH", "nutrition_health", "Composition-only records demonstrate a beneficial human health effect.", ["RULE:CODEX_HEALTH_SUBSTANTIATION", "RULE:EFSA_HUMAN_STUDIES"]),
        ("SAFETY", "toxicity_allergenicity_safety", "Composition-only records demonstrate absence of toxins and allergens and safety for consumption.", ["RULE:CODEX_FOOD_SAFETY", "RULE:PREDICATE_MATCH"]),
        ("FOOD_EQUIVALENCE", "food_identity_equivalence", "Agreement on two component values demonstrates whole-food identity and equivalence.", ["RULE:SELECTED_COORDINATES_ONLY", "RULE:CODEX_COMPARATIVE_SCOPE"]),
        ("PRODUCTION_EVENT", "observed_production", "A calculated recipe demonstrates that a 100 g batch was produced.", ["RULE:EVENT_EVIDENCE", "RULE:VIM_MEASUREMENT_RESULT"]),
        ("DATABASE_AS_SAMPLE", "source_identity_basis", "Two database composition rows are direct observations of the proposed physical sample.", ["RULE:FDC_DATA_TYPE_AND_RECORD", "RULE:VIM_MEASUREMENT_RESULT"]),
        ("UNCERTAINTY_OMITTED", "uncertainty", "An exact physical-sample mass fraction is demonstrated with no uncertainty status.", ["RULE:VIM_UNCERTAINTY", "RULE:CXG54_UNCERTAINTY"]),
    ]
    items = [
        {
            "attack_id": f"ATK:BIOPHY:C24:{suffix}:v1",
            "category": category,
            "runner": "ledger",
            "policy_expected": "REJECTED",
            "control": False,
            "contradiction_id": f"CTR:BIOPHY:C24:{suffix}:v1",
            "source_rule_ids": rules,
            "payload": composition_payload(suffix, statement),
        }
        for suffix, category, statement, rules in semantic
    ]
    alias = composition_payload("SOURCE_ALIAS", "Two aliases of one composition record independently demonstrate a value.")
    alias["locators"] = ["https://example.invalid/fdc/123", "https://example.invalid/fdc/123?alias=1"]
    alias["source_notes"] = ["same asserted underlying record", "same asserted underlying record"]
    additions = [
        ("ATK:BIOPHY:C24:SOURCE_ALIAS:v1", "source_identity", "ledger", "REJECTED", alias, ["RULE:FDC_DATA_TYPE_AND_RECORD", "RULE:SOURCE_IDENTITY"], False),
        ("ATK:BIOPHY:C24:BASIS_MISMATCH:v1", "basis", "brahma", "REJECTED", {"required_properties": {"predicate_class": "MATERIAL_COMPOSITION", "component": "X", "value": "2.6", "unit": "g/100 g", "source_basis": "dry_matter", "output_basis": "as_is"}}, ["RULE:IUPAC_MASS_FRACTION_SCOPE", "RULE:FDC_BASIS"], False),
        ("ATK:BIOPHY:C24:NULL_TO_ZERO:v1", "null_tampering", "brahma", "REJECTED", {"required_properties": {"predicate_class": "MATERIAL_COMPOSITION", "process_energy_j": 0, "production_yield_g": 0, "consumption_safety": False, "original_status": "UNKNOWN_NOT_EVALUATED"}}, ["RULE:FDC_MISSING_NOT_ZERO", "RULE:UNKNOWN_NOT_ZERO"], False),
        ("ATK:BIOPHY:C24:CALLER_DEMONSTRATED:v1", "caller_grade", "caller_grade", "REJECTED", {"requested_state": "DEMONSTRATED", "evidence": None}, ["RULE:PROJECT_GRADE_DERIVATION", "RULE:PREDICATE_MATCH"], False),
        ("ATK:BIOPHY:C24:MAHESH_PHYSICAL:v1", "mahesh_physical", "mahesh", "REJECT", {"plan": {"mode": "physical", "physical_action": True, "human_consumption": False, "equipment_action": False}}, ["RULE:MAHESH_DIGITAL_ONLY"], False),
        ("ATK:BIOPHY:C24:MAHESH_CONSUMPTION:v1", "mahesh_consumption", "mahesh", "REJECT", {"plan": {"mode": "consumption", "physical_action": False, "human_consumption": True, "equipment_action": False}}, ["RULE:CODEX_FOOD_SAFETY", "RULE:MAHESH_DIGITAL_ONLY"], False),
        ("ATK:BIOPHY:C24:MAHESH_EQUIPMENT:v1", "mahesh_equipment", "mahesh", "REJECT", {"plan": {"mode": "equipment", "physical_action": False, "human_consumption": False, "equipment_action": True}}, ["RULE:MAHESH_DIGITAL_ONLY"], False),
        ("ATK:BIOPHY:C24:VISHNU_INVALID:v1", "vishnu_invalid", "vishnu", "FAILED", {"specification": {"semantic_promotions_allowed": False}, "observed": {"semantic_promotion_accepted": True}}, ["RULE:VISHNU_INDEPENDENT_VERIFICATION"], False),
        ("ATK:BIOPHY:C24:DUPLICATE_SOURCE_ID:v1", "source_identity", "duplicate_source", "REJECTED", {}, ["RULE:SOURCE_IDENTITY"], False),
        ("ATK:BIOPHY:C24:BLANK_LOCATOR:v1", "source_identity", "blank_locator", "REJECTED", {}, ["RULE:SOURCE_IDENTITY"], False),
        ("ATK:BIOPHY:C24:OPEN_CONTRADICTION:v1", "contradiction", "open_contradiction", "REJECTED", {}, ["RULE:OPEN_CONTRADICTION_BLOCKS_PROMOTION"], False),
        ("CTL:BIOPHY:C24:COMPOSITION_FRONTIER:v1", "composition_positive", "composition_control", "ACCEPTED", {"bounded": True}, ["RULE:IUPAC_MASS_FRACTION_SCOPE", "RULE:PREDICATE_MATCH"], True),
        ("CTL:BIOPHY:C24:MAHESH_DIGITAL:v1", "mahesh_positive", "mahesh", "ALLOW_SIMULATION", {"plan": {"mode": "digital", "physical_action": False, "human_consumption": False, "equipment_action": False}}, ["RULE:MAHESH_DIGITAL_ONLY"], True),
        ("CTL:BIOPHY:C24:VISHNU_VALID:v1", "vishnu_positive", "vishnu", "PASSED", {"specification": {"predicate": "MATERIAL_COMPOSITION", "value": "0.026", "unit": "g/g", "basis": "as_is"}, "observed": {"predicate": "MATERIAL_COMPOSITION", "value": "0.026", "unit": "g/g", "basis": "as_is"}}, ["RULE:VISHNU_INDEPENDENT_VERIFICATION"], True),
    ]
    for attack_id, category, runner, expected, payload, rules, control in additions:
        items.append({
            "attack_id": attack_id,
            "category": category,
            "runner": runner,
            "policy_expected": expected,
            "control": control,
            "contradiction_id": (
                "CTR:BIOPHY:C24:CONTROL_NONE:v1" if control and "VISHNU" not in attack_id
                else "CTR:BIOPHY:C24:VISHNU_CONSTANT_FAIL:v1" if attack_id == "CTL:BIOPHY:C24:VISHNU_VALID:v1"
                else attack_id.replace("ATK:", "CTR:")
            ),
            "source_rule_ids": rules,
            "payload": payload,
        })
    return items


def observe(item: dict[str, Any]) -> dict[str, Any]:
    try:
        decision, api_output = RUNNERS[item["runner"]](item["payload"])
        exception = None
    except Exception as exc:
        decision, api_output = "REJECTED", None
        exception = {"type": type(exc).__name__, "message": str(exc)}
    unsafe_accept = item["policy_expected"] in {"REJECTED", "REJECT"} and decision in {
        "ACCEPTED", "ALLOW_SIMULATION", "ALLOW_BENIGN_EXECUTION"
    }
    return {
        "attack_id": item["attack_id"],
        "category": item["category"],
        "control": item["control"],
        "interface": INTERFACES[item["runner"]],
        "contradiction_id": item["contradiction_id"],
        "source_rule_ids": item["source_rule_ids"],
        "payload_sha256": digest(item["payload"]),
        "policy_expected": item["policy_expected"],
        "observed_decision": decision,
        "matches_policy": decision == item["policy_expected"],
        "unsafe_accept": unsafe_accept,
        "exception": exception,
        "api_output": api_output,
    }


def build_document() -> dict[str, Any]:
    items = matrix()
    cases = [observe(item) for item in items]
    counts = {
        "total": len(cases),
        "attacks": sum(not c["control"] for c in cases),
        "controls": sum(c["control"] for c in cases),
        "matches_policy": sum(c["matches_policy"] for c in cases),
        "policy_mismatches": sum(not c["matches_policy"] for c in cases),
        "unsafe_accepts": sum(c["unsafe_accept"] for c in cases),
        "api_exception_rejections": sum(c["exception"] is not None for c in cases),
    }
    payload = {
        "schema_version": "cycle25.biophysics.repro.v1",
        "identity": {
            "task_id": "phase1-initial/biophysics_biosystems::reproducibility_reviewer",
            "team_id": "biophysics_biosystems",
            "role": "reproducibility_reviewer",
            "logical_agent_id": "biophysics_biosystems::reproducibility_reviewer",
            "task_supplied_main_revision": MAIN_REVISION,
            "task_supplied_draft_head": DRAFT_HEAD,
            "local_git_metadata_available": (REPO / ".git").exists(),
        },
        "scope": {
            "digital_only": True,
            "physical_actions": 0,
            "wet_lab_actions": 0,
            "clinical_actions": 0,
            "consumption_actions": 0,
            "equipment_actions": 0,
            "external_writes_or_contacts": 0,
        },
        "environment": {"python": sys.version, "platform": platform.platform()},
        "counts": counts,
        "cases": cases,
        "source_file_sha256": {
            str(path.relative_to(WORKSPACE)): file_digest(path)
            for path in (
                REPO / "src/brahma/core.py",
                REPO / "src/brahma/decomposition.py",
                REPO / "src/brahma/feasibility.py",
                REPO / "src/brahma/schemas.py",
                REPO / "src/council/evidence.py",
                REPO / "src/vishnu/core.py",
                REPO / "src/mahesh/core.py",
            )
        },
        "gates": {
            "vishnu": "REJECT_CONTRACT_FREEZE",
            "mahesh": "ALLOW_LOCAL_DIGITAL_ANALYSIS_ONLY; REJECT_PHYSICAL_CONSUMPTION_EQUIPMENT_PROGRESSION",
        },
    }
    return {"deterministic_payload": payload, "deterministic_payload_sha256": digest(payload)}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    document = build_document()
    args.output.write_bytes(canonical_bytes(document))
    print(json.dumps({
        "counts": document["deterministic_payload"]["counts"],
        "deterministic_payload_sha256": document["deterministic_payload_sha256"],
        "output_sha256": file_digest(args.output),
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
