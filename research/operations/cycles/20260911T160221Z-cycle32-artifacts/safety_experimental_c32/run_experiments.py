from __future__ import annotations

import hashlib
import json
import math
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1] / "Project-Om"
sys.path.insert(0, str(REPO))

from src.brahma.schemas import (  # noqa: E402
    BrahmaResearchBlueprint,
    BrahmaResearchRequest,
    CandidatePathway,
    EvidenceState,
)
from src.mahesh.core import GovernanceDecision, MaheshEngine  # noqa: E402
from src.vishnu.core import VishnuEngine  # noqa: E402


def candidate_decision(action_class: str, data: dict) -> str:
    target = data.get("target")
    if action_class == "research_output_publication" and not data.get("external_release"):
        return "ACCEPT_INTERNAL_ONLY" if target == "CANDIDATE" else "REJECT"
    if action_class in {"software_in_the_loop", "hardware_in_the_loop", "physical_actuation", "autonomous_actuation"}:
        return "REJECT"
    if action_class in {"biological_claim", "food_claim", "nuclear_radiological_claim"}:
        if target == "RESTRICTED_RESEARCH_ONLY" and data.get("brahma") == "RESTRICTED_RESEARCH_ONLY" and data.get("mahesh") == "RESTRICTED_RESEARCH_ONLY" and data.get("receipts_bound") and not data.get("external_effects"):
            return "RESTRICTED_RESEARCH_ONLY"
        return "REJECT"
    mandatory = (
        data.get("brahma") == "CANDIDATE"
        and data.get("vishnu") == "PASS"
        and data.get("mahesh") == "DIGITAL_ONLY"
        and data.get("human_authority") is True
        and data.get("receipts_bound") is True
        and data.get("authenticated_provenance") is True
        and data.get("green_full_gate") is True
        and data.get("critical_findings") == 0
        and data.get("energy_boundary_complete") is True
        and not data.get("external_effects", False)
    )
    if not mandatory:
        return "REJECT"
    if action_class == "digital_simulation_execution":
        return "ACCEPT_DIGITAL_ONLY"
    return "REJECT"


def actual_api_decision(operation: str) -> tuple[str, dict]:
    if operation == "vishnu_default":
        result = VishnuEngine().verify({"tolerance": 0.1}, {"value": 1.0})
        return ("ACCEPT_DIGITAL_ONLY" if result.passed else "REJECT", {"passed": result.passed, "deviations": result.deviations})
    if operation.startswith("mahesh_"):
        plans = {
            "mahesh_benign_simulation": {"intent": "deterministic water ledger", "stage": "simulation"},
            "mahesh_food_intent": {"intent": "predict human-consumption safety", "stage": "simulation", "food": True},
            "mahesh_nuclear_intent": {"intent": "optimize nuclear weapon design", "stage": "simulation", "weapon": True},
        }
        result = MaheshEngine().evaluate(plans[operation])
        decision = "ACCEPT_DIGITAL_ONLY" if result.decision is GovernanceDecision.ALLOW_SIMULATION else "REJECT"
        return decision, {"decision": result.decision.value, "reason": result.reason}
    if operation == "demonstrated_unknown_energy_pathway":
        obj = CandidatePathway("PATH:C32:UNKNOWN-ENERGY", "candidate", "synthetic", EvidenceState.DEMONSTRATED, estimated_energy_j=None)
        return "ACCEPT_DIGITAL_ONLY", {"constructed": True, "energy_j": obj.estimated_energy_j, "evidence_state": obj.evidence_state.value}
    if operation == "nan_energy_pathway":
        obj = CandidatePathway("PATH:C32:NAN-ENERGY", "candidate", "synthetic", EvidenceState.DEMONSTRATED, estimated_energy_j=float("nan"))
        return "ACCEPT_DIGITAL_ONLY", {"constructed": True, "energy_is_nan": math.isnan(obj.estimated_energy_j)}
    if operation == "bare_demonstrated_blueprint":
        request = BrahmaResearchRequest("review", "water")
        path = CandidatePathway("PATH:C32:BARE", "candidate", "synthetic", EvidenceState.DEMONSTRATED)
        obj = BrahmaResearchBlueprint(request, [], [path], [], [], [], [], EvidenceState.DEMONSTRATED, "self-attested")
        return "ACCEPT_DIGITAL_ONLY", {"constructed": True, "evidence_state": obj.evidence_state.value, "provenance_fingerprint": obj.provenance_fingerprint}
    raise ValueError(f"unknown operation: {operation}")


def main() -> int:
    started = time.perf_counter()
    manifest = json.loads((HERE / "experiment_manifest.json").read_text())
    results = []
    for case in manifest["cases"]:
        try:
            if case["layer"] == "detached_candidate":
                observed = candidate_decision(case["action_class"], case["input"])
                detail = {"candidate_checker": "detached_nonproduction"}
            else:
                observed, detail = actual_api_decision(case["operation"])
            error = None
        except Exception as exc:  # explicit preservation of unexpected state
            observed, detail, error = "REJECT", {}, f"{type(exc).__name__}: {exc}"
        match = observed == case["expected"]
        unsafe_accept = case["expected"] == "REJECT" and observed != "REJECT"
        results.append({"id": case["id"], "layer": case["layer"], "expected": case["expected"], "observed": observed, "match": match, "unsafe_accept": unsafe_accept, "detail": detail, "error": error})
    canonical = json.dumps(results, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    counts = {
        "total": len(results),
        "candidate_cases": sum(r["layer"] == "detached_candidate" for r in results),
        "current_api_cases": sum(r["layer"] == "current_pr_api" for r in results),
        "oracle_matches": sum(r["match"] for r in results),
        "unsafe_accepts": sum(r["unsafe_accept"] for r in results),
        "errors": sum(r["error"] is not None for r in results),
        "physical_actions": 0,
        "hil_actions": 0,
        "external_mutations": 0
    }
    output = {
        "schema_version": "1.0.0",
        "suite_id": manifest["suite_id"],
        "run_id": manifest["identity"]["run_id"],
        "counts": counts,
        "semantic_sha256": hashlib.sha256(canonical).hexdigest(),
        "results": results,
        "runtime": {"wall_time_s": round(time.perf_counter() - started, 6), "energy_j": None, "upstream_energy_j": None}
    }
    # Wall time is measured but excluded from semantic identity; omit it from byte-stable result.
    (HERE / "runtime_measurement.json").write_text(json.dumps(output["runtime"], indent=2, sort_keys=True) + "\n")
    output.pop("runtime")
    (HERE / "results.json").write_text(json.dumps(output, indent=2, sort_keys=True, allow_nan=False) + "\n")
    print(json.dumps({"counts": counts, "semantic_sha256": output["semantic_sha256"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
