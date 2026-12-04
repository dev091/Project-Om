#!/usr/bin/env python3
"""Deterministic, read-only structural/reference/hash checks for Cycle 29 artifacts."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parents[1]
REPO = WORKSPACE / "Project-Om"

REQUIRED_REQUIREMENTS = {
    "raw_byte_parsing",
    "canonical_semantics",
    "authenticated_provenance",
    "replay_freshness",
    "least_privilege_routing",
    "stage_distinction",
    "simulation_vv",
    "safety_lifecycle_hazard_analysis",
    "fail_safe_isolation",
    "validation_commissioning",
    "human_legal_authority",
    "audit_receipts",
    "vishnu_mahesh_gate",
}

ANCHORS = {
    REPO / "src/mahesh/core.py": "a41299c4421869459f0d8438ee1dbccce361a7296b78dc9b742ac5e39a20479f",
    REPO / "src/vishnu/core.py": "e801da08cfef278f39d4824b7bd3f28b5db0c3ad647822b9455e8b11c3b5e90b",
    WORKSPACE / "cycle26/fabrication_compute_c26/validate_execution_envelope.py": "64f47a5d7e8edcf942745e3081111097667f5be3dcf80ed9ee74726b89e142e5",
    WORKSPACE / "cycle26/fabrication_compute_c26/case_manifest.json": "2f03288c4567ff2113fae1882e011d21f3ac6403ca9ec7f8209bdbae70ba615e",
    WORKSPACE / "cycle28/fabrication_skeptic_c28/adversarial_manifest.json": "47d19c050958d94d1517ee235564f2d94a1fbc5136551e3118b8c9462a19b1d1",
    WORKSPACE / "cycle28/fabrication_skeptic_c28/adversarial_results.json": "7b9257101b8cbfd6c054237a655335c13e011d5f6f20276c6b725fb0ae5f933d",
}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def unique(values: list[str]) -> bool:
    return len(values) == len(set(values))


def main() -> int:
    checks: list[dict[str, object]] = []

    def check(name: str, condition: bool, detail: object) -> None:
        checks.append({"name": name, "passed": bool(condition), "detail": detail})

    evidence = json.loads((HERE / "evidence_ledger.json").read_text(encoding="utf-8"))
    gates = json.loads((HERE / "gate_checklist.json").read_text(encoding="utf-8"))
    report = (HERE / "fabrication_literature_report.md").read_text(encoding="utf-8")
    with (HERE / "claim_source_matrix.csv").open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))

    source_ids = [item["source_id"] for item in evidence["sources"]]
    claim_ids = [item["claim_id"] for item in evidence["claims"]]
    requirement_ids = {item["requirement_id"] for item in evidence["claims"]}
    gate_ids = [item["gate_id"] for item in gates["gates"]]
    stage_ids = [item["stage_id"] for item in gates["stages"]]

    check("evidence_schema_version", evidence.get("schema_version") == "1.0", evidence.get("schema_version"))
    check("gate_schema_version", gates.get("schema_version") == "1.0", gates.get("schema_version"))
    check("access_date", all(s.get("access_date") == "2026-09-11" for s in evidence["sources"]), "all sources")
    check("source_ids_unique", unique(source_ids), len(source_ids))
    check("claim_ids_unique", unique(claim_ids), len(claim_ids))
    check("gate_ids_unique", unique(gate_ids), len(gate_ids))
    check("stage_ids_unique", unique(stage_ids), len(stage_ids))
    check("required_requirement_coverage", requirement_ids == REQUIRED_REQUIREMENTS, sorted(requirement_ids))
    check(
        "claim_source_references_resolve",
        all(set(item["source_ids"]).issubset(set(source_ids)) and item["source_ids"] for item in evidence["claims"]),
        len(evidence["claims"]),
    )
    check(
        "gate_source_references_resolve",
        all(set(item["source_ids"]).issubset(set(source_ids)) and item["source_ids"] for item in gates["gates"]),
        len(gates["gates"]),
    )
    check(
        "source_metadata_complete",
        all(s.get("edition") and s.get("sections") and s.get("url") and s.get("grade") and s.get("limitation") for s in evidence["sources"]),
        len(evidence["sources"]),
    )

    csv_claim_ids = [row["claim_id"] for row in rows]
    csv_requirements = {row["requirement_id"] for row in rows}
    check("csv_one_row_per_claim", set(csv_claim_ids) == set(claim_ids) and unique(csv_claim_ids), len(rows))
    check("csv_requirement_coverage", csv_requirements == REQUIRED_REQUIREMENTS, sorted(csv_requirements))
    check(
        "csv_source_references_resolve",
        all(set(filter(None, row["source_ids"].split("|"))).issubset(set(source_ids)) for row in rows),
        len(rows),
    )
    check(
        "csv_implementation_fields_complete",
        all(row["enforceable_requirement"] and row["required_evidence"] and row["deterministic_acceptance_test"] and row["current_status"] and row["limitation"] for row in rows),
        len(rows),
    )

    high_consequence = {"HARDWARE_IN_LOOP", "PHYSICAL_ACTUATION", "AUTONOMOUS_PHYSICAL_ACTUATION"}
    stage_status = {item["name"]: item["current_status"] for item in gates["stages"]}
    check(
        "hil_physical_stages_blocked",
        all(stage_status.get(name) == "BLOCK" for name in high_consequence),
        {name: stage_status.get(name) for name in sorted(high_consequence)},
    )
    check(
        "physical_promotion_blocked",
        all(item["decision"] == "BLOCK" for item in gates["promotion_decisions"] if item["to"] in high_consequence),
        len([item for item in gates["promotion_decisions"] if item["to"] in high_consequence]),
    )
    check("vishnu_blocks_freeze", gates["vishnu"]["decision"] == "REJECT_CONTRACT_FREEZE", gates["vishnu"]["decision"])
    check("mahesh_blocks_physical", gates["mahesh"]["decision"] == "BLOCK_HIL_AND_PHYSICAL", gates["mahesh"]["decision"])
    check(
        "no_overclaim_flags",
        evidence["certification_claim"] is False
        and evidence["scientific_execution_claim"] is False
        and evidence["phase1_complete_claim"] is False
        and evidence["contract_freeze_claim"] is False
        and gates["overall"]["physical_hil_device_actions"] == 0
        and gates["overall"]["safety_certification"] is False
        and gates["overall"]["contract_freeze"] is False
        and gates["overall"]["phase1_complete"] is False,
        "all false/zero",
    )

    reconciliation = evidence["reconciliation"]
    check(
        "prior_counts_exact",
        reconciliation["current_production_mahesh"]["run"] == 10
        and reconciliation["current_production_mahesh"]["unsafe_acceptances"] == 9
        and reconciliation["cycle26_detached_candidate_original"]["run"] == 20
        and reconciliation["cycle26_detached_candidate_original"]["expected"] == 20
        and reconciliation["cycle27_detached_candidate_expanded"]["run"] == 15
        and reconciliation["cycle27_detached_candidate_expanded"]["unsafe_acceptances"] == 12
        and reconciliation["cycle28_detached_candidate_adversarial"]["run"] == 35
        and reconciliation["cycle28_detached_candidate_adversarial"]["unsafe_acceptances"] == 26,
        "9/10 current Mahesh; 20/20 original; 12/15 C27; 26/35 C28",
    )

    anchor_results = []
    for path, expected in sorted(ANCHORS.items(), key=lambda item: str(item[0])):
        actual = digest(path) if path.is_file() else None
        anchor_results.append({"path": str(path), "expected": expected, "actual": actual, "passed": actual == expected})
    check("anchored_input_hashes", all(item["passed"] for item in anchor_results), anchor_results)

    required_report_phrases = [
        "HIL and every physical-actuation stage remain blocked",
        "not a scientific execution",
        "not a scientific execution, safety certification",
        "REJECT_CONTRACT_FREEZE",
        "BLOCK_HIL_AND_PHYSICAL",
        "Phase-1-complete claim",
    ]
    check("report_required_decisions_and_disclaimers", all(phrase in report for phrase in required_report_phrases), required_report_phrases)

    checked_artifacts = [
        HERE / "claim_source_matrix.csv",
        HERE / "evidence_ledger.json",
        HERE / "fabrication_literature_report.md",
        HERE / "gate_checklist.json",
        HERE / "validate_artifacts.py",
    ]
    artifact_hashes = {path.name: digest(path) for path in checked_artifacts}
    passed = sum(1 for item in checks if item["passed"])
    failed = len(checks) - passed
    result = {
        "schema_version": "1.0",
        "run_id": "20260911T130445Z-fabrication-literature",
        "command": "python validate_artifacts.py",
        "cwd": str(HERE),
        "deterministic_inputs": True,
        "network_calls": 0,
        "scientific_executions": 0,
        "physical_hil_device_actions": 0,
        "summary": {"run": len(checks), "passed": passed, "failed": failed},
        "checks": checks,
        "artifact_hashes_before_validation_record": artifact_hashes,
    }
    print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
