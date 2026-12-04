"""Benign offline conformance review for immutable PR #2 a6c9e07.

This script executes only inspected repository unit tests plus small local fixtures.
It is not a security sandbox, scientific benchmark, or independent model backend.
"""
from __future__ import annotations

from dataclasses import replace
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


WORKSPACE = Path(__file__).resolve().parents[2]
ROOT = WORKSPACE / "cycle46" / "pr2_skeptic" / "snapshot"
TARGET = "a6c9e07e0612852c67dfa97e5f89821c19ef9e69"
OUTPUT = Path(__file__).with_name("conformance-results.json")

PUBLISHED_CASES = [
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


def run_unittest(test: str) -> dict:
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    completed = subprocess.run(
        [sys.executable, "-m", "unittest", "-v", test], cwd=ROOT, env=env,
        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, timeout=30, check=False,
    )
    data = completed.stdout.encode()
    return {
        "returncode": completed.returncode,
        "result": "PASS" if completed.returncode == 0 else "FAIL",
        "output_sha256": sha256(data).hexdigest(),
        "output_bytes": len(data),
        "last_line": next((line for line in reversed(completed.stdout.splitlines()) if line), ""),
    }


def run_suite(command: list[str], expected_count: int) -> dict:
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    completed = subprocess.run(
        command, cwd=ROOT, env=env, stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        timeout=120, check=False,
    )
    data = completed.stdout.encode()
    marker = f"Ran {expected_count} tests"
    return {
        "command": command,
        "expected_count": expected_count,
        "returncode": completed.returncode,
        "result": "PASS" if completed.returncode == 0 and marker in completed.stdout and "\nOK\n" in completed.stdout else "FAIL",
        "output_sha256": sha256(data).hexdigest(),
        "output_bytes": len(data),
        "tail": completed.stdout.splitlines()[-5:],
    }


def canonical_hash(value: dict) -> str:
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def main() -> int:
    sys.path.insert(0, str(ROOT))
    from src.council.improvement_ledger import EMPTY_LEDGER_HEAD, read_ledger, record_cycle
    from src.council.repository_trust import load_repository_authority
    from src.council.self_improvement import Candidate, ImprovementPolicy, NumericalCase, digest, run_cycle
    from src.council.workbench import WorkLimits, WorkTask, run_batch, verify_batch_report

    published = []
    for case_id, label, expectation, test in PUBLISHED_CASES:
        row = run_unittest(test)
        published.append({"case_id": case_id, "label": label, "expectation": expectation, "test": test, **row})

    test_suites = [
        run_suite([sys.executable, "-m", "unittest", "-v",
                   "tests.test_repository_trust", "tests.test_self_improvement", "tests.test_workbench"], 79),
        run_suite([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"], 125),
    ]

    authority_manifest = json.loads((ROOT / "research/operations/evaluation-authority.json").read_text())
    file_checks = []
    for item in authority_manifest["files"]:
        path = ROOT / item["path"]
        actual_sha = sha256(path.read_bytes()).hexdigest()
        actual_blob = subprocess.check_output(["git", "hash-object", str(path)], text=True).strip()
        file_checks.append({
            "path": item["path"],
            "sha256_match": actual_sha == item["sha256"],
            "size_match": path.stat().st_size == item["size_bytes"],
            "git_blob_match": actual_blob == item["git_blob_sha"],
        })

    def plain_candidate(name, fn):
        return Candidate(name, digest({"fixture": name}), fn)

    development = [NumericalCase(f"d{i}", (float(i),), float(i)) for i in range(5)]
    validation = [NumericalCase(f"v{i}", (float(i),), float(i)) for i in range(10, 40)]

    variants = []
    def add(case_id: str, label: str, expected: str, observed: str, passed: bool, detail: str):
        variants.append({"case_id": case_id, "label": label, "expected": expected,
                         "observed": observed, "result": "PASS" if passed else "FAIL", "detail": detail})

    # A caller should not be able to mint repository-authenticated report metadata
    # merely by filling every public Candidate field.
    forged = Candidate(
        "forged", "0" * 64, lambda x: x,
        authority_id="caller", repository_revision=TARGET, identity_sha256="1" * 64,
        source_path="caller.py", callable_qualname="predict",
        config_sha256="2" * 64, dependencies_sha256="3" * 64,
    )
    forged_report = run_cycle(
        forged, [replace(forged, version="forged-2", predict=lambda x: x)],
        development, validation, source_revision=TARGET,
        previously_used_validation_digests=(), policy=ImprovementPolicy(),
    )
    observed = forged_report["source_revision_authenticated"]
    add("VAR-ID-01", "fully_forged_candidate_metadata", "source_revision_authenticated=false",
        f"source_revision_authenticated={str(observed).lower()}", observed is False,
        "Candidate.repository_authenticated checks public fields for truthiness; no authority-minted token is carried by Candidate.")

    # Public fixtures must never nominate or promote.
    public = run_cycle(
        plain_candidate("base", lambda x: x + 1),
        [plain_candidate("better", lambda x: x + 0.5)],
        development, validation, source_revision="review-fixture",
        previously_used_validation_digests=(), policy=ImprovementPolicy(),
    )
    public_ok = (public["decision"] == "development_candidate_only"
                 and public["production_promotion_performed"] is False
                 and public["scientific_capability_certified"] is False)
    add("VAR-EVAL-01", "public_fixture_is_development_only", "development-only/no promotion",
        f"{public['decision']}/promotion={public['production_promotion_performed']}", public_ok,
        "Measured output is a public finite numerical fixture, not a protected scientific evaluation.")

    # Regression result must be retained while baseline remains champion.
    regression = run_cycle(
        plain_candidate("champion", lambda x: x + 1),
        [plain_candidate("regression", lambda x: x + 2)],
        development, validation, source_revision="review-fixture",
        previously_used_validation_digests=(), policy=ImprovementPolicy(),
    )
    with tempfile.TemporaryDirectory() as td:
        ledger = Path(td) / "ledger.jsonl"
        head = record_cycle(ledger, regression, ["bounded review regression retained"], expected_head=EMPTY_LEDGER_HEAD)
        rows = read_ledger(ledger, head)
        retain_ok = (regression["decision"] == "hold_baseline"
                     and regression["recommended_version"] == "champion"
                     and rows[0]["payload"]["report_sha256"] == regression["report_sha256"])
    add("VAR-LL-01", "failed_candidate_retention", "hold baseline and append failure",
        f"decision={regression['decision']};rows={len(rows)}", retain_ok,
        "Append-only head was independently supplied to the read in this fixture.")

    # Wrong expected heads must fail closed.
    wrong_head_rejected = False
    with tempfile.TemporaryDirectory() as td:
        ledger = Path(td) / "ledger.jsonl"
        head = record_cycle(ledger, public, ["first"], expected_head=EMPTY_LEDGER_HEAD)
        try:
            record_cycle(ledger, regression, ["wrong"], expected_head="f" * 64)
        except ValueError:
            wrong_head_rejected = True
    add("VAR-LL-02", "expected_ledger_head_continuity", "wrong head rejected",
        "wrong head rejected" if wrong_head_rejected else "wrong head accepted", wrong_head_rejected,
        f"First stored head: {head}")

    # Verify normal report, then test whether removing checkpoint from the hashed
    # artifact manifest can still verify after ordinary report/checkpoint rewrites.
    authority = load_repository_authority(ROOT)
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "batch"
        report = run_batch(
            [WorkTask("one", (sys.executable, "-c", "print('bounded')"))],
            root=ROOT, output_dir=out, authority=authority,
            limits=WorkLimits(task_timeout_seconds=1, batch_timeout_seconds=3, output_limit_bytes=1024),
        )
        original_verified = verify_batch_report(report, out, authority)
        mutated = json.loads(json.dumps(report))
        mutated["artifact_manifest"].pop("checkpoint.json", None)
        unsigned = dict(mutated); unsigned.pop("report_sha256", None)
        mutated["report_sha256"] = canonical_hash(unsigned)
        (out / "report.json").write_text(json.dumps(mutated, sort_keys=True, separators=(",", ":")))
        omitted_checkpoint_verified = verify_batch_report(mutated, out, authority)
    add("VAR-ART-01", "checkpoint_hash_manifest_completeness", "omission rejected",
        f"original={original_verified};omitted_checkpoint={omitted_checkpoint_verified}",
        original_verified and not omitted_checkpoint_verified,
        "Verifier reads checkpoint task rows but does not require checkpoint.json to remain in artifact_manifest.")

    # A benign unlisted Python -c task demonstrates whether executed command source
    # must be present in repository authority. No external effect is performed.
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "unlisted"
        unlisted = run_batch(
            [WorkTask("unlisted", (sys.executable, "-c", "print('unlisted-source')"))],
            root=ROOT, output_dir=out, authority=authority,
            limits=WorkLimits(task_timeout_seconds=1, batch_timeout_seconds=3, output_limit_bytes=1024),
        )
        unlisted_verified = verify_batch_report(unlisted, out, authority)
    add("VAR-SRC-01", "executed_command_source_binding", "unlisted source rejected",
        f"batch_succeeded={unlisted['all_succeeded']};verified={unlisted_verified}",
        not (unlisted["all_succeeded"] and unlisted_verified),
        "WorkTask permits arbitrary Python -c text not listed by evaluation-authority.json; this is trusted-code execution, not authenticated command provenance.")

    # Dependency failure must leave dependent code unexecuted.
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "deps"
        dep = run_batch(
            [WorkTask("fail", (sys.executable, "-c", "raise RuntimeError('fixture')")),
             WorkTask("blocked", (sys.executable, "-c", "print('must-not-run')"), ("fail",)),
             WorkTask("ready", (sys.executable, "-c", "print('ready')"))],
            root=ROOT, output_dir=out, authority=authority,
            limits=WorkLimits(task_timeout_seconds=1, batch_timeout_seconds=3, output_limit_bytes=1024),
        )
        statuses = {row["task_id"]: row["status"] for row in dep["tasks"]}
        dep_ok = statuses == {"fail": "failed", "blocked": "blocked_dependency", "ready": "succeeded"}
    add("VAR-WB-01", "dependency_blocking", "failed/blocked/succeeded",
        json.dumps(statuses, sort_keys=True), dep_ok,
        "The unrelated ready task executes; the dependent task has no PID and no command log.")

    failed_variants = [row["case_id"] for row in variants if row["result"] == "FAIL"]
    payload = {
        "schema_version": "1.0",
        "target_pr_head": TARGET,
        "execution_checkout": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "execution_checkout_note": "Local execution commit carries the same authority-listed source/test blobs as immutable PR head; remote exact-head CI is assessed separately.",
        "authority_manifest_sha256": sha256((ROOT / "research/operations/evaluation-authority.json").read_bytes()).hexdigest(),
        "authority_manifest_blob": subprocess.check_output(["git", "hash-object", str(ROOT / "research/operations/evaluation-authority.json")], text=True).strip(),
        "authority_file_checks": file_checks,
        "published_matrix": published,
        "test_suites": test_suites,
        "variants": variants,
        "summary": {
            "authority_files_passed": sum(all(row[k] for k in ("sha256_match", "size_match", "git_blob_match")) for row in file_checks),
            "authority_files_total": len(file_checks),
            "published_cases_passed": sum(row["result"] == "PASS" for row in published),
            "published_cases_total": len(published),
            "test_suites_passed": sum(row["result"] == "PASS" for row in test_suites),
            "test_suites_total": len(test_suites),
            "variants_passed": sum(row["result"] == "PASS" for row in variants),
            "variants_total": len(variants),
            "failed_variants": failed_variants,
            "bounded_decision": "REJECT_PENDING_REMEDIATION" if failed_variants else "CONFORMANT_WITH_BOUNDED_DISSENT",
        },
        "independent_model_agents_started_by_script": 0,
        "scientific_capability_certified": False,
        "security_certified": False,
        "production_promotion_performed": False,
    }
    OUTPUT.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    print(json.dumps(payload["summary"], sort_keys=True))
    print(sha256(OUTPUT.read_bytes()).hexdigest())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
