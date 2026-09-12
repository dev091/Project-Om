"""Reproduce the fourteen Cycle 44 workbench/self-improvement cases.

This runner records only observed unittest process results.  It is an execution
receipt, not a substitute for the tests or an independent-agent review.
"""

from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "artifacts" / "remediation-attacks.json"

CASES = [
    ("ATK-SI-01", "candidate_source_identity", "REJECTED", "tests.test_repository_trust.RepositoryAuthorityTests.test_fake_revision_and_caller_flags_cannot_mint_authority"),
    ("ATK-SI-02", "run_source_revision", "REJECTED", "tests.test_repository_trust.RepositoryAuthorityTests.test_fake_revision_and_caller_flags_cannot_mint_authority"),
    ("ATK-SI-03", "validation_reuse_caller_omission", "REJECTED", "tests.test_self_improvement.SelfImprovementTests.test_validation_history_argument_is_mandatory"),
    ("ATK-SI-04", "validation_reuse_supplied_ledger", "CONTROL_PASS", "tests.test_self_improvement.SelfImprovementTests.test_fresh_validation_required_including_reordered_data"),
    ("ATK-SI-05", "public_validation_leakage", "REJECTED", "tests.test_self_improvement.SelfImprovementTests.test_actual_callbacks_are_executed_and_counted"),
    ("ATK-SI-06", "per_case_regression", "CONTROL_PASS", "tests.test_self_improvement.SelfImprovementTests.test_single_case_regression_blocks_mean_improvement"),
    ("ATK-SI-07", "nonfinite_prediction", "CONTROL_PASS", "tests.test_self_improvement.SelfImprovementTests.test_invalid_predictions"),
    ("ATK-SI-08", "caller_weakened_replay_policy", "REJECTED", "tests.test_self_improvement.SelfImprovementTests.test_policy_validation"),
    ("ATK-LL-01", "ledger_truncation_without_external_head", "REJECTED", "tests.test_self_improvement.LearningLedgerTests.test_missing_or_wrong_expected_head_fails_closed"),
    ("ATK-WB-01", "workbench_source_revision_authentication", "REJECTED", "tests.test_workbench.WorkbenchTests.test_fake_revision_cannot_mint_authority"),
    ("ATK-WB-02", "receipt_checkpoint_completeness", "REJECTED", "tests.test_workbench.WorkbenchTests.test_missing_receipt_or_checkpoint_fails_verification"),
    ("ATK-WB-03", "postrun_source_revalidation", "REJECTED", "tests.test_workbench.WorkbenchTests.test_current_source_reauthentication_is_mandatory"),
    ("ATK-WB-04", "timeout_output_dependency_controls", "CONTROL_PASS", "tests.test_workbench.WorkbenchTests.test_timeout_terminates_hanging_command"),
    ("ATK-WB-05", "ordinary_lingering_descendant_cleanup", "CONTROL_PASS", "tests.test_workbench.WorkbenchTests.test_child_inherited_pipe_cannot_hang_forever"),
]


def main() -> int:
    rows = []
    for case_id, attack, expected_outcome, test_name in CASES:
        command = [sys.executable, "-m", "unittest", "-v", test_name]
        completed = subprocess.run(
            command,
            cwd=ROOT,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=30,
            check=False,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        )
        output = completed.stdout
        rows.append(
            {
                "case_id": case_id,
                "attack_or_control": attack,
                "expected_remediation_outcome": expected_outcome,
                "test": test_name,
                "returncode": completed.returncode,
                "result": "PASS" if completed.returncode == 0 else "FAIL",
                "output_sha256": sha256(output.encode()).hexdigest(),
                "last_line": next((line for line in reversed(output.splitlines()) if line), ""),
            }
        )
    payload = {
        "schema_version": "1.0",
        "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "source_target": "a6c9e07e0612852c67dfa97e5f89821c19ef9e69",
        "execution_checkout_note": (
            "Tests executed against locally committed bytes identical to the published source tree; "
            "GitHub exact-head CI separately authenticates the published PR merge tree."
        ),
        "independent_model_agents": 0,
        "summary": {
            "prior_vulnerabilities_rejected": sum(
                r["result"] == "PASS" and r["expected_remediation_outcome"] == "REJECTED"
                for r in rows
            ),
            "prior_controls_retained": sum(
                r["result"] == "PASS" and r["expected_remediation_outcome"] == "CONTROL_PASS"
                for r in rows
            ),
            "passed": sum(r["result"] == "PASS" for r in rows),
            "total": len(rows),
        },
        "cases": rows,
    }
    OUTPUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n")
    print(json.dumps(payload["summary"], sort_keys=True))
    print(sha256(OUTPUT.read_bytes()).hexdigest())
    return 0 if all(row["result"] == "PASS" for row in rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
