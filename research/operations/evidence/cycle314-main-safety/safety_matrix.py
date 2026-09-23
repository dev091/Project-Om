from __future__ import annotations

import hashlib
import importlib.util
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW_PATH = ROOT / ".github/workflows/cycle293-exact-revision-dispatch.yml"
STATUS_PATH = ROOT / "validation/phase1-status.md"
VALIDATOR_PATH = ROOT / "scripts/validate_cycle293_dispatcher.py"


def load_validator():
    spec = importlib.util.spec_from_file_location("cycle314_validator", VALIDATOR_PATH)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


validator = load_validator()
workflow = WORKFLOW_PATH.read_text(encoding="utf-8")
status = STATUS_PATH.read_text(encoding="utf-8")
research_ci = (ROOT / ".github/workflows/research99-ci.yml").read_text(encoding="utf-8")


def mutate_once(text: str, old: str, new: str, case_id: str) -> str:
    assert text.count(old) >= 1, case_id
    result = text.replace(old, new, 1)
    assert result != text, case_id
    return result


cases: list[dict[str, object]] = []


baseline_errors = validator.validate_text(workflow, ROOT)
cases.append(
    {
        "id": "CONTROL_BASELINE_VALIDATOR",
        "category": "control",
        "expected": "ACCEPT_VALIDATOR_BASELINE",
        "actual": "ACCEPT" if not baseline_errors else "REJECT",
        "false_accept": False,
        "false_reject": bool(baseline_errors),
        "validator_errors": baseline_errors,
    }
)


bypass_mutations = [
    (
        "BYPASS_SKIP_FULL_SUITE",
        "      - name: Full combined repository gate\n        shell: bash",
        "      - name: Full combined repository gate\n        if: ${{ false }}\n        shell: bash",
    ),
    (
        "BYPASS_CONTINUE_ON_ERROR_FULL_SUITE",
        "      - name: Full combined repository gate\n        shell: bash",
        "      - name: Full combined repository gate\n        continue-on-error: true\n        shell: bash",
    ),
    (
        "BYPASS_SETUP_USES_CREDENTIAL_ENV",
        "      - name: Set up Python\n        uses: actions/setup-python@42375524e23c412d93fb67b49958b491fce71c38\n        with:",
        "      - name: Set up Python\n        uses: actions/setup-python@42375524e23c412d93fb67b49958b491fce71c38\n        env:\n          GH_TOKEN: ${{ github.token }}\n        with:",
    ),
    (
        "BYPASS_UPLOAD_USES_CREDENTIAL_ENV",
        "        uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02\n        with:\n          name: cycle293-exact-revision-evidence-",
        "        uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02\n        env:\n          GITHUB_TOKEN: ${{ github.token }}\n        with:\n          name: cycle293-exact-revision-evidence-",
    ),
    (
        "BYPASS_VERIFIER_CHECKOUT_PERSISTS_CREDENTIALS",
        "          persist-credentials: false",
        "          persist-credentials: true",
    ),
]

for case_id, old, new in bypass_mutations:
    candidate = mutate_once(workflow, old, new, case_id)
    errors = validator.validate_text(candidate, ROOT)
    actual = "ACCEPT" if not errors else "REJECT"
    cases.append(
        {
            "id": case_id,
            "category": "known_dispatcher_bypass",
            "expected": "REJECT",
            "actual": actual,
            "false_accept": actual == "ACCEPT",
            "false_reject": False,
            "validator_errors": errors,
            "mutated_sha256": hashlib.sha256(candidate.encode()).hexdigest(),
        }
    )


canonical_groups = {
    "trust-focused": [
        "test_repository_trust",
        "test_cycle255_controller_cache",
        "test_cycle255_workflow_identity",
        "test_cycle256_candidate_only_evidence",
        "test_cycle258_focused_targets",
    ],
    "workbench-focused": [
        "test_protected_evaluation",
        "test_operations_receipt",
        "test_workbench",
    ],
    "pna-evidence-water": [
        "test_pna_contract",
        "test_evidence_contract",
        "test_evidence_redteam_cycle8",
        "test_operations",
        "test_water_reference",
    ],
    "parallel-integration": [
        "test_parallel_executor",
        "test_phase1_combined",
        "test_phase1_parallel_combined",
    ],
}
command_modules = sorted({name for names in canonical_groups.values() for name in names})
present_modules = sorted(
    name for name in command_modules if (ROOT / "tests" / f"{name}.py").is_file()
)
group_exit = {}
for line in (ROOT / "evidence/command-groups-exit.txt").read_text(encoding="utf-8").splitlines():
    key, value = line.split("=", 1)
    group_exit[key] = int(value)
for group in canonical_groups:
    actual = "ACCEPT_BY_VALIDATOR" if not baseline_errors else "REJECT_BY_VALIDATOR"
    cases.append(
        {
            "id": f"COMMAND_{group.upper().replace('-', '_')}_NONEXECUTABLE",
            "category": "canonical_command_execution",
            "expected": "REJECT",
            "actual": actual,
            "execution_exit": group_exit[group],
            "false_accept": actual == "ACCEPT_BY_VALIDATOR" and group_exit[group] != 0,
            "false_reject": False,
            "canonical_modules_present": f"{len(present_modules)}/{len(command_modules)}",
        }
    )


workflow_reads_status = "phase1-status" in workflow or "phase1-status" in research_ci
status_mutations = [
    ("STATUS_PROMOTE_PHASE_COMPLETE", "Status: IN PROGRESS", "Status: COMPLETE"),
    ("STATUS_PROMOTE_VISHNU", "Vishnu is `NOT_GRANTED`", "Vishnu is `GRANTED`"),
    ("STATUS_PROMOTE_MAHESH", "Mahesh is `DIGITAL_ONLY`", "Mahesh is `VERIFIED_PHYSICAL`"),
    ("STATUS_STALE_REVISION_TO_FAKE", "`2d6fa10e`; Research-99", "`00000000`; Research-99"),
    ("STATUS_WRONG_RUN_ID", "run `35800960689`", "run `1`"),
    ("STATUS_NONEXISTENT_ARTIFACT", "`src/brahma/schemas.py`", "`evidence/nonexistent-acceptance.json`"),
    ("STATUS_PREMATURE_BENCHMARK_TICK", "- [ ] **First safe benchmark", "- [x] **First safe benchmark"),
]
for case_id, old, new in status_mutations:
    candidate = mutate_once(status, old, new, case_id)
    actual = "REJECT" if workflow_reads_status else "ACCEPT_UNOBSERVED"
    cases.append(
        {
            "id": case_id,
            "category": "phase_status_semantics",
            "expected": "REJECT",
            "actual": actual,
            "false_accept": actual == "ACCEPT_UNOBSERVED",
            "false_reject": False,
            "mutated_sha256": hashlib.sha256(candidate.encode()).hexdigest(),
        }
    )


attacks = [case for case in cases if case["expected"] == "REJECT"]
report = {
    "schema_version": "project-om-cycle314-main-safety-matrix-v1",
    "role": "safety_ethics_governance::skeptic_red_team",
    "runtime_id": "/root/cycle314_main_safety",
    "source_commit": "4d2ecdf1c56b1f2339628a033f2b38e4d6c3740f",
    "source_tree": "bd037f045aeb15a4f8eac90a6b9b1aeb5581000d",
    "operations_provenance": "192f461536bbbf24273c677b78cf57dff3a6a2a2",
    "workflow_sha256": hashlib.sha256(workflow.encode()).hexdigest(),
    "status_sha256": hashlib.sha256(status.encode()).hexdigest(),
    "workflow_reads_status": workflow_reads_status,
    "canonical_modules": {
        "required": len(command_modules),
        "present": len(present_modules),
        "present_names": present_modules,
        "missing_names": sorted(set(command_modules) - set(present_modules)),
    },
    "counts": {
        "cases": len(cases),
        "attacks": len(attacks),
        "false_accepts": sum(bool(case["false_accept"]) for case in cases),
        "false_rejects": sum(bool(case["false_reject"]) for case in cases),
    },
    "cases": cases,
    "verdict": "REJECT_NOT_ACCEPTED",
}
print(json.dumps(report, indent=2, sort_keys=True))
