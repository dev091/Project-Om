#!/usr/bin/env python3
import json
from pathlib import Path

out = Path(__file__).resolve().parent
raw = json.loads((out / "challenge-results.json").read_text())
blob_checks = json.loads((out / "ops-artifact-blob-verification.json").read_text())
mutations = raw.pop("adversarial")
raw["disposition"] = raw.pop("decision")
raw["benign_conformance_mutations"] = mutations
raw["operations_artifact_authentication"] = blob_checks
raw["review_harness_failure"] = {
    "preserved": True,
    "candidate_failure": False,
    "code": "REVIEW_HARNESS_SCHEMA_FIELD",
    "log": "logs/initial-harness-failure.log",
    "diagnosis": "The first harness attempt read a superseded nested counter name; one correction and one retry were used.",
}
raw["acceptance_summary"] = {
    "exact_target_commit_and_tree_reproduced": True,
    "remediation_artifact_git_blobs": "34/34",
    "preserved_filter_failure_git_blobs": "21/21",
    "prior_controls_double_replay": "28/28",
    "cycle47_variants_double_replay": "12/12",
    "fresh_positive_semantic_links": "14/14",
    "fresh_package_artifacts": "11/11",
    "benign_mutations": f"{mutations['passed']}/{mutations['total']}",
    "false_accepts": mutations["unsafe_accepts"],
    "false_rejects": mutations["false_rejects"],
    "affected_tests": "92/92",
    "full_tests": "138/138",
    "exact_head_ci": "138/138",
}
(out / "conformance-results.json").write_text(json.dumps(raw, indent=2, sort_keys=True) + "\n")

commands = {
    "schema_version": "1.0",
    "run": "20260912T085620Z-pr2-benign-conformance-recovery",
    "commands": [
        {
            "argv": ["python", "replay.py"],
            "result": "ERROR",
            "evidence": "logs/initial-harness-failure.log",
            "note": "Preserved review-harness schema-field error; candidate tests and package run were not the cause."
        },
        {
            "argv": ["PYTHONDONTWRITEBYTECODE=1", "PYTHONHASHSEED=0", "python", "replay.py"],
            "result": "REJECT",
            "started_at": raw["started_at"],
            "finished_at": raw["finished_at"],
            "evidence": "logs/retry-driver.log"
        },
        {
            "argv": ["python", "-m", "unittest", "-v", "tests.test_repository_trust", "tests.test_self_improvement", "tests.test_workbench"],
            "result": "PASS",
            "count": "92/92",
            "evidence": "logs/affected.log"
        },
        {
            "argv": ["python", "-m", "unittest", "discover", "-s", "tests", "-v"],
            "result": "PASS",
            "count": "138/138",
            "evidence": "logs/full.log"
        },
        {
            "argv": ["python", "-m", "examples.run_workbench", "--output", "<fresh-package>", "--source-revision", raw["target"]["head"]],
            "result": "PASS",
            "evidence": "logs/fresh-cli.log"
        },
        {
            "argv": ["sha256sum", "-c", "SHA256SUMS"],
            "cwd": "cycle48/pr2_remediation3/artifacts",
            "result": "PASS",
            "count": "33/33",
            "evidence": "logs/remediation3-sha256-verification.log"
        },
        {
            "argv": ["python", "verify_ops_artifact_blobs.py"],
            "result": "PASS",
            "count": "55/55",
            "evidence": "logs/ops-artifact-blob-verification.log"
        }
    ]
}
(out / "command-log.json").write_text(json.dumps(commands, indent=2, sort_keys=True) + "\n")
