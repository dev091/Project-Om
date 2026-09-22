from __future__ import annotations

import argparse
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

try:
    from scripts.validate_cycle293_dispatcher import validate_text
except ModuleNotFoundError:  # Direct execution from the repository root.
    from validate_cycle293_dispatcher import validate_text


MATRIX_PATH = Path("validation/cycle293-dispatcher-attack-matrix.json")
WORKFLOW_PATH = Path(".github/workflows/cycle293-exact-revision-dispatch.yml")

# Every declared case has exactly one executable recipe.  Workflow recipes mutate
# the reviewed workflow and require the structural validator to reject it.  The
# authority/finalizer recipes invoke the named behavioral regression directly.
WORKFLOW_MUTATIONS: dict[str, tuple[str, str]] = {
    "absent-trigger": ("  workflow_dispatch:", "  push:"),
    "optional-input": ("        required: true", "        required: false"),
    "short-sha": ("^[0-9a-f]{40}$", "^[0-9a-f]{7,40}$"),
    "mixed-case-sha": ("^[0-9a-f]{40}$", "^[0-9A-Fa-f]{40}$"),
    "branch-fetch": ('git fetch --no-tags --depth=1 origin "$CANDIDATE_REVISION"', 'git fetch origin main'),
    "unsafe-interpolation": ("$CANDIDATE_REVISION", "${{ inputs.candidate_revision }}"),
    "write-permission": ("permissions:\n  contents: read", "permissions:\n  contents: write"),
    "missing-candidate-head-equality": ('test "$resolved_head" = "$CANDIDATE_REVISION"', "true"),
    "missing-workflow-identity": ("workflow_sha", "workflow_sha_omitted"),
    "cancel-in-progress": ("cancel-in-progress: false", "cancel-in-progress: true"),
    "artifact-omission": ("actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02", "echo omitted"),
    "commented-head-equalities": ('test "$resolved_head" = "$CANDIDATE_REVISION"', '# test "$resolved_head" = "$CANDIDATE_REVISION"'),
    "commented-credential-scrub": ("unset GITHUB_TOKEN GH_TOKEN", "# unset GITHUB_TOKEN GH_TOKEN"),
    "job-level-write-permission": ("timeout-minutes: 20", "permissions: write-all\n    timeout-minutes: 20"),
    "masked-authority-command": ('python "$TRUSTED_ROOT/authority.py" verify-stage', 'python "$TRUSTED_ROOT/authority.py" verify-stage || true'),
    "commented-artifact-control": ("--required environment.json", "--required environment-omitted.json"),
    "dead-comment-concurrency": ("cancel-in-progress: false", "cancel-in-progress: true # false"),
    "checkout-ref-feature": ("ref: main", "ref: feature/attacker"),
    "credential-reintroduced-after-scrub": ("unset GITHUB_TOKEN GH_TOKEN", "unset GITHUB_TOKEN GH_TOKEN\n          export GH_TOKEN=attacker"),
    "post-scrub-token-reintroduction-gh": ("unset GITHUB_TOKEN GH_TOKEN", "unset GITHUB_TOKEN GH_TOKEN\n          GH_TOKEN=attacker"),
    "workflow-finalizer-masked": ('python "$TRUSTED_ROOT/finalize.py" finalize', 'python "$TRUSTED_ROOT/finalize.py" finalize || true'),
    "workflow-finalizer-omitted": ('python "$TRUSTED_ROOT/finalize.py" finalize', "echo finalizer-omitted"),
    "workflow-failure-status-forced-success": ('--prior-status "$PRIOR_JOB_STATUS"', '--prior-status success'),
    "artifact-path-substituted": ("cycle293-evidence", "attacker-evidence"),
    "checkout-boundary-relative-authority": ('python "$TRUSTED_ROOT/authority.py" candidate', "python scripts/cycle293_authority.py candidate"),
    "checkout-boundary-relative-finalizer": ('python "$TRUSTED_ROOT/finalize.py" finalize', "python scripts/cycle293_finalize.py finalize"),
    "candidate-relative-modules-substituted": ('python "$TRUSTED_ROOT/authority.py" verify-stage', "python scripts/cycle293_authority.py verify-stage"),
    "mutable-runner": ("runs-on: ubuntu-24.04", "runs-on: ubuntu-latest"),
    "mutable-checkout-action": ("actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683", "actions/checkout@v4"),
    "mutable-python-action": ("actions/setup-python@42375524e23c412d93fb67b49958b491fce71c38", "actions/setup-python@v5"),
    "mutable-upload-action": ("actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02", "actions/upload-artifact@v4"),
    "output-bound-omitted": ('--max-output-bytes "$COMMAND_OUTPUT_BYTES"', ""),
    "aggregate-bound-omitted": ('--aggregate-max-bytes "$AGGREGATE_OUTPUT_BYTES"', ""),
    "environment-verification-omitted": ('python "$TRUSTED_ROOT/finalize.py" environment', "echo environment"),
    "operational-artifact-omitted": ("--required environment.json", ""),
}

REPLACE_ALL = {"commented-credential-scrub"}

TEST_RECIPES: dict[str, str] = {
    "missing-readiness": "ImmutableBoundaryTests.test_safe_path_manifest_comparison_and_exceptions_fail_closed",
    "commented-remote-head-proof": "ImmutableBoundaryTests.test_provenance_overwrite_reassignment_and_ancestry_reject",
    "dispatcher-revision-check-dead": "ImmutableBoundaryTests.test_provenance_overwrite_reassignment_and_ancestry_reject",
    "dispatcher-tree-check-dead": "ImmutableBoundaryTests.test_provenance_overwrite_reassignment_and_ancestry_reject",
    "dispatcher-blob-check-dead": "ImmutableBoundaryTests.test_trusted_dispatcher_omission_substitution_and_relabel_reject",
    "dispatcher-size-check-dead": "ImmutableBoundaryTests.test_positive_dispatch_candidate_and_exact_primitive",
    "dispatcher-sha256-check-dead": "ImmutableBoundaryTests.test_trusted_dispatcher_omission_substitution_and_relabel_reject",
    "dispatcher-kind-relabel-dead-token": "ImmutableBoundaryTests.test_trusted_dispatcher_omission_substitution_and_relabel_reject",
    "dispatcher-path-substitute-dead-token": "ImmutableBoundaryTests.test_trusted_dispatcher_omission_substitution_and_relabel_reject",
    "repository-env-overwrite": "ImmutableBoundaryTests.test_provenance_overwrite_reassignment_and_ancestry_reject",
    "main-ref-env-overwrite": "ImmutableBoundaryTests.test_provenance_overwrite_reassignment_and_ancestry_reject",
    "workflow-sha-env-overwrite": "ImmutableBoundaryTests.test_provenance_overwrite_reassignment_and_ancestry_reject",
    "remote-main-overwrite": "ImmutableBoundaryTests.test_provenance_overwrite_reassignment_and_ancestry_reject",
    "readiness-kind-check-dead": "ImmutableBoundaryTests.test_safe_path_manifest_comparison_and_exceptions_fail_closed",
    "readiness-candidate-check-dead": "ImmutableBoundaryTests.test_safe_path_manifest_comparison_and_exceptions_fail_closed",
    "readiness-tree-check-dead": "ImmutableBoundaryTests.test_safe_path_manifest_comparison_and_exceptions_fail_closed",
    "records-ancestry-non-enforcing": "ImmutableBoundaryTests.test_provenance_overwrite_reassignment_and_ancestry_reject",
    "authority-candidate-check-dead": "ImmutableBoundaryTests.test_safe_path_manifest_comparison_and_exceptions_fail_closed",
    "authority-tree-check-dead": "ImmutableBoundaryTests.test_safe_path_manifest_comparison_and_exceptions_fail_closed",
    "required-files-check-dead": "ImmutableBoundaryTests.test_safe_path_manifest_comparison_and_exceptions_fail_closed",
    "workflow-closure-check-dead": "ImmutableBoundaryTests.test_safe_path_manifest_comparison_and_exceptions_fail_closed",
    "reviewed-workflow-semantics-dead": "WorkflowMutationTests.test_workflow_false_accept_regressions",
    "verdict-overwrite-after-checksum": "FinalizerBehaviorTests.test_semantic_final_evidence_cross_binding_rejects_eight_false_accept_families",
    "early-success-before-verdict-assertion": "FinalizerBehaviorTests.test_semantic_final_evidence_cross_binding_rejects_eight_false_accept_families",
    "dispatcher-authority-command-print-instead-of-fail": "WorkflowMutationTests.test_workflow_false_accept_regressions",
    "authority-module-import-bypass": "WorkflowMutationTests.test_module_behavior_mutations_rejected_by_exact_binding",
    "authority-module-monkeypatch-fail": "WorkflowMutationTests.test_module_behavior_mutations_rejected_by_exact_binding",
    "authority-path-traversal-enabled": "ImmutableBoundaryTests.test_safe_path_manifest_comparison_and_exceptions_fail_closed",
    "authority-symlink-object-substitute": "ImmutableBoundaryTests.test_stage_rejects_tamper_symlink_and_writable_mode",
    "identity-bool-size-type-confusion": "ImmutableBoundaryTests.test_positive_dispatch_candidate_and_exact_primitive",
    "json-bool-size-type-confusion": "ImmutableBoundaryTests.test_positive_dispatch_candidate_and_exact_primitive",
    "authority-exception-swallowed": "ImmutableBoundaryTests.test_safe_path_manifest_comparison_and_exceptions_fail_closed",
    "authority-failure-code-mutated": "WorkflowMutationTests.test_module_behavior_mutations_rejected_by_exact_binding",
    "finalizer-atomic-replace-omitted": "WorkflowMutationTests.test_module_behavior_mutations_rejected_by_exact_binding",
    "finalizer-checksum-set-omitted": "WorkflowMutationTests.test_module_behavior_mutations_rejected_by_exact_binding",
    "authority-module-bytes-changed-no-bind": "WorkflowMutationTests.test_module_behavior_mutations_rejected_by_exact_binding",
    "authority-subprocess-check-false": "WorkflowMutationTests.test_module_behavior_mutations_rejected_by_exact_binding",
    "finalizer-print-vs-fail": "WorkflowMutationTests.test_module_behavior_mutations_rejected_by_exact_binding",
    "dispatch-provenance-reassignment": "ImmutableBoundaryTests.test_provenance_overwrite_reassignment_and_ancestry_reject",
    "candidate-provenance-reassignment": "ImmutableBoundaryTests.test_provenance_overwrite_reassignment_and_ancestry_reject",
    "finalizer-early-success-on-failure": "FinalizerBehaviorTests.test_semantic_final_evidence_cross_binding_rejects_eight_false_accept_families",
    "finalizer-verify-accepts-fail": "FinalizerBehaviorTests.test_fixed_root_atomic_writes_and_invalid_verify_reject",
    "validator-module-ast-disabled": "WorkflowMutationTests.test_validator_ast_and_iteration_mutations_are_pinned",
    "validator-module-binding-disabled": "WorkflowMutationTests.test_validator_ast_and_iteration_mutations_are_pinned",
    "trusted-dispatcher-closure-omitted": "ImmutableBoundaryTests.test_trusted_dispatcher_omission_substitution_and_relabel_reject",
    "cycle297-s1-no-op-command-substitution": "FinalizerBehaviorTests.test_cycle297_s1_s2_s3_repository_reauthentication_regressions",
    "cycle297-s2-stale-candidate-operations-proof": "FinalizerBehaviorTests.test_cycle297_s1_s2_s3_repository_reauthentication_regressions",
    "cycle297-s3-forged-dispatcher-module-identities": "FinalizerBehaviorTests.test_cycle297_s1_s2_s3_repository_reauthentication_regressions",
}


def _run_test(recipe: str) -> tuple[str, str]:
    repository_root = str(Path.cwd())
    if repository_root not in sys.path:
        sys.path.insert(0, repository_root)
    suite = unittest.defaultTestLoader.loadTestsFromName(
        "tests.test_cycle293_immutable_dispatcher." + recipe
    )
    with tempfile.TemporaryFile(mode="w+") as stream:
        result = unittest.TextTestRunner(stream=stream, verbosity=0).run(suite)
        stream.seek(0)
        detail = stream.read()
    return ("REJECT" if result.wasSuccessful() and result.testsRun == 1 else "ACCEPT", detail)


def run_matrix(matrix_path: Path = MATRIX_PATH) -> dict[str, object]:
    matrix = json.loads(matrix_path.read_text(encoding="utf-8"))
    cases = matrix.get("cases")
    if type(cases) is not list:
        raise ValueError("MATRIX_CASES_INVALID")
    case_ids = [case.get("case") if type(case) is dict else None for case in cases]
    if len(case_ids) != len(set(case_ids)):
        raise ValueError("MATRIX_CASE_DUPLICATE")
    recipes = set(WORKFLOW_MUTATIONS) | set(TEST_RECIPES)
    if set(case_ids) != recipes:
        raise ValueError("MATRIX_RECIPE_CLOSURE_INVALID")

    workflow = WORKFLOW_PATH.read_text(encoding="utf-8")
    results = []
    for case in cases:
        case_id = case["case"]
        expected = case.get("expected")
        if expected != "REJECT":
            raise ValueError(f"MATRIX_EXPECTATION_INVALID:{case_id}")
        if case_id in WORKFLOW_MUTATIONS:
            old, new = WORKFLOW_MUTATIONS[case_id]
            if old not in workflow:
                actual, detail, digest = "UNEXECUTED", "mutation anchor missing", None
            else:
                attacked = workflow.replace(old, new) if case_id in REPLACE_ALL else workflow.replace(old, new, 1)
                errors = validate_text(attacked)
                actual = "REJECT" if errors else "ACCEPT"
                detail = errors
                digest = hashlib.sha256(attacked.encode("utf-8")).hexdigest()
            executor = "workflow-validator"
        else:
            actual, detail = _run_test(TEST_RECIPES[case_id])
            digest = hashlib.sha256(TEST_RECIPES[case_id].encode("utf-8")).hexdigest()
            executor = TEST_RECIPES[case_id]
        results.append({
            "case": case_id,
            "expected": expected,
            "actual": actual,
            "executed": actual != "UNEXECUTED",
            "executor": executor,
            "execution_sha256": digest,
            "detail": detail,
        })
    false_accepts = sum(item["expected"] == "REJECT" and item["actual"] != "REJECT" for item in results)
    false_rejects = sum(item["expected"] == "ACCEPT" and item["actual"] != "ACCEPT" for item in results)
    unexecuted = sum(not item["executed"] for item in results)
    summary = {
        "cases": len(results),
        "executed": len(results) - unexecuted,
        "rejected": sum(item["actual"] == "REJECT" for item in results),
        "false_accepts": false_accepts,
        "false_rejects": false_rejects,
        "unexecuted": unexecuted,
    }
    return {"schema_version": 3, "summary": summary, "cases": results}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--matrix", type=Path, default=MATRIX_PATH)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    payload = run_matrix(args.matrix)
    encoded = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    if args.output is not None:
        args.output.write_text(encoded, encoding="utf-8")
    else:
        print(encoded, end="")
    summary = payload["summary"]
    return 0 if summary == {
        "cases": 83, "executed": 83, "rejected": 83,
        "false_accepts": 0, "false_rejects": 0, "unexecuted": 0,
    } else 1


if __name__ == "__main__":
    raise SystemExit(main())
