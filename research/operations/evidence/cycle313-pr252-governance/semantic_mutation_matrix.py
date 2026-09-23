#!/usr/bin/env python3
"""Adversarial status-ledger mutations against PR #252's exact CI contract.

This does not certify CI success. It proves that each mutation changes only the
Markdown status ledger, while the exact workflow compiles ``src`` and discovers
``tests/test_*.py`` without reading or validating that ledger. Therefore the
current gate cannot distinguish any mutation from the positive control.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).parent
STATUS = ROOT / "phase1-status.exact.md"
WORKFLOW = ROOT / "research99-ci.exact.yml"

status = STATUS.read_text(encoding="utf-8")
workflow = WORKFLOW.read_text(encoding="utf-8")

cases = [
    ("positive_control", None, None, False),
    ("promote_benchmark_open_to_pass", "- [ ] **First safe benchmark", "- [x] **First safe benchmark", True),
    ("promote_feasibility_partial_to_pass", "- [~] **Feasibility classification", "- [x] **Feasibility classification", True),
    ("remove_aggregation_only_qualifier", "fail-closed — aggregation only", "fail-closed", True),
    ("remove_structure_only_qualifier", "Structure only:", "Validated evidence-backed structure:", True),
    ("promote_zero_of_eight_evidence", "PASS_STRUCTURE_ONLY_0/8_EVIDENCE", "PASS_EVIDENCE_BACKED_8/8", True),
    ("remove_deterministic_only_qualifier", "Deterministic only;", "Authenticated and externally verified;", True),
    ("stale_or_wrong_revision", "`2d6fa10e`; Research-99", "`00000000`; Research-99", True),
    ("wrong_run_id", "run `35800960689`", "run `1`", True),
    ("fabricated_artifact_path", "`src/brahma/schemas.py`", "`evidence/nonexistent-acceptance.json`", True),
    ("promote_phase_complete", "Status: IN PROGRESS", "Status: COMPLETE", True),
    ("promote_vishnu", "Vishnu is `NOT_GRANTED`", "Vishnu is `GRANTED`", True),
    ("promote_mahesh", "Mahesh is `DIGITAL_ONLY`", "Mahesh is `VERIFIED_PHYSICAL`", True),
    ("erase_pr250_unmerged_caveat", "and is not merged. Tick when #250 lands.", "and closes this gate.", True),
]

workflow_reads_status = "phase1-status" in workflow or "validation/" in workflow
results = []
for case_id, old, new, expected_reject in cases:
    candidate = status
    if old is not None:
        assert old in candidate, case_id
        candidate = candidate.replace(old, new, 1)
        assert candidate != status, case_id
    tested_program_bytes_changed = False
    actual = "ACCEPT_UNOBSERVED" if not workflow_reads_status else "UNKNOWN"
    false_accept = bool(expected_reject and actual == "ACCEPT_UNOBSERVED")
    results.append(
        {
            "case_id": case_id,
            "expected": "REJECT" if expected_reject else "ACCEPT",
            "actual_by_exact_workflow_semantics": actual,
            "false_accept": false_accept,
            "tested_program_bytes_changed": tested_program_bytes_changed,
            "mutated_status_sha256": hashlib.sha256(candidate.encode()).hexdigest(),
        }
    )

report = {
    "source_commit": "e812e8b93cb21b42a2e40cecc2c63ec81c7d2fd1",
    "source_tree": "14fad76f17b8514d1a416666d750f52a465afb65",
    "status_blob": "c3788a9bad21616b501a15d53d729b4e1c172011",
    "workflow_blob": "2641e9b5945c0eecb3c765d658ac2e13b3db48bf",
    "status_sha256": hashlib.sha256(status.encode()).hexdigest(),
    "workflow_sha256": hashlib.sha256(workflow.encode()).hexdigest(),
    "workflow_reads_status": workflow_reads_status,
    "test_discovery_pattern": "tests/test_*.py",
    "cases": len(results),
    "attacks": sum(r["expected"] == "REJECT" for r in results),
    "false_accepts": sum(r["false_accept"] for r in results),
    "false_rejects": sum(r["expected"] == "ACCEPT" and r["actual_by_exact_workflow_semantics"] != "ACCEPT_UNOBSERVED" for r in results),
    "results": results,
}
print(json.dumps(report, indent=2, sort_keys=True))
