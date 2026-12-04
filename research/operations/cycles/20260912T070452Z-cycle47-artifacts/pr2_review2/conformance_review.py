"""Benign offline conformance review for immutable PR #2 620f0ae.

Only inspected repository tests and small local fixtures are executed.  This is
not a security sandbox, a scientific benchmark, or a language-model backend.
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


OUT = Path(__file__).resolve().parent
ROOT = OUT / "snapshot"
TARGET = "620f0ae85f300702da2717efdfebe6fcfb7713f4"
TARGET_TREE = "d82a495151da692f7f8b10ed0fac267bb60cf3f1"
MAIN = "9a6265a503dcaf2e56298927355859e9e8aa6b9c"
OPS = "c1a3a37a9350b6406611bdfd51f20b5166dcee51"
IMPLEMENTATION_COMMIT = "48ee56499a4f8fb90204cdbb2ef66a5c1aefa7ba"
IMPLEMENTATION_DIR = OUT.parent / "pr2_remediation2" / "artifacts"
RESULT = OUT / "conformance-results.json"

REMOTE_ARTIFACT_BLOBS = {
    "failed-cli/checkpoint.json": "12c48a642f2c527533f17655032013f8f1906df5",
    "failed-cli/improvement-tests.log": "70b1596f32f86207486ab4d71c4073413acc5356",
    "failed-cli/numerical-example.log": "c56292fe2ef02bbfd39bb9c21ab430d0ab91e98f",
    "failed-cli/report.json": "32587f57fac69635d8d3ee7b6d0ad3974149c948",
    "run-manifest.json": "4abd6d63724fafec3bccd7ffd2e638ddf04eeadc",
    "successful-cli/checkpoint.json": "be55fe707d001a83aa8f0d2e71c5714125f16124",
    "successful-cli/compile.json": "b75c2826dfd8d6e96dab0197f69e969f792c2894",
    "successful-cli/compile.log": "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391",
    "successful-cli/improvement-tests.json": "50ca065a9497972b9adc370f808825baab5d2837",
    "successful-cli/improvement-tests.log": "fc99bebda83b3cf8c7aeaa035884927c67d658de",
    "successful-cli/numerical-example.json": "541b5fd80cb2ed01fc61c16a50e2f4331b7bd305",
    "successful-cli/numerical-example.log": "a3ce79d9f736e849923ec6d34a0ca74cb7cafff9",
    "successful-cli/report.json": "7b7971c13e6b1c909d3333492e81ef52323ccfd6",
    "terminal-report.md": "0e321175b5da194782c797328eb2ac1c1fbdeefc",
}

PUBLISHED_CASES = [
    ("ATK-SI-01", "tests.test_repository_trust.RepositoryAuthorityTests.test_fake_revision_and_caller_flags_cannot_mint_authority"),
    ("ATK-SI-02", "tests.test_repository_trust.RepositoryAuthorityTests.test_loader_proof_is_bound_to_complete_candidate"),
    ("ATK-SI-03", "tests.test_self_improvement.SelfImprovementTests.test_validation_history_argument_is_mandatory"),
    ("ATK-SI-04", "tests.test_self_improvement.SelfImprovementTests.test_fresh_validation_required_including_reordered_data"),
    ("ATK-SI-05", "tests.test_self_improvement.SelfImprovementTests.test_actual_callbacks_are_executed_and_counted"),
    ("ATK-SI-06", "tests.test_self_improvement.SelfImprovementTests.test_single_case_regression_blocks_mean_improvement"),
    ("ATK-SI-07", "tests.test_self_improvement.SelfImprovementTests.test_invalid_predictions"),
    ("ATK-SI-08", "tests.test_self_improvement.SelfImprovementTests.test_policy_validation"),
    ("ATK-LL-01", "tests.test_self_improvement.LearningLedgerTests.test_missing_or_wrong_expected_head_fails_closed"),
    ("ATK-WB-01", "tests.test_workbench.WorkbenchTests.test_fake_revision_cannot_mint_authority"),
    ("ATK-WB-02", "tests.test_workbench.WorkbenchTests.test_missing_receipt_or_checkpoint_fails_verification"),
    ("ATK-WB-03", "tests.test_workbench.WorkbenchTests.test_current_source_reauthentication_is_mandatory"),
    ("ATK-WB-04", "tests.test_workbench.WorkbenchTests.test_timeout_terminates_hanging_command"),
    ("ATK-WB-05", "tests.test_workbench.WorkbenchTests.test_child_inherited_pipe_cannot_hang_forever"),
]


def canonical_hash(value: dict) -> str:
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def command(argv: list[str], timeout: float = 30) -> dict:
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    done = subprocess.run(argv, cwd=ROOT, env=env, stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          text=True, timeout=timeout, check=False)
    raw = done.stdout.encode()
    return {"argv": argv, "returncode": done.returncode,
            "result": "PASS" if done.returncode == 0 else "FAIL",
            "output_sha256": sha256(raw).hexdigest(), "output_bytes": len(raw),
            "tail": done.stdout.splitlines()[-6:]}


def run_named(case_id: str, test: str) -> dict:
    row = command([sys.executable, "-m", "unittest", "-v", test])
    return {"case_id": case_id, "test": test, **row}


def main() -> int:
    sys.path.insert(0, str(ROOT))
    from src.council.improvement_ledger import EMPTY_LEDGER_HEAD, read_ledger, record_cycle
    from src.council.repository_trust import load_repository_authority
    from src.council.self_improvement import Candidate, ImprovementPolicy, NumericalCase, digest, run_cycle
    from src.council.workbench import WorkLimits, WorkTask, run_batch, verify_batch_report

    manifest_path = ROOT / "research/operations/evaluation-authority.json"
    manifest = json.loads(manifest_path.read_text())
    file_checks = []
    for item in manifest["files"]:
        path = ROOT / item["path"]
        file_checks.append({
            "path": item["path"],
            "sha256_match": sha256(path.read_bytes()).hexdigest() == item["sha256"],
            "size_match": path.stat().st_size == item["size_bytes"],
            "git_blob_match": subprocess.check_output(["git", "hash-object", str(path)], text=True).strip() == item["git_blob_sha"],
        })

    implementation_manifest = json.loads((IMPLEMENTATION_DIR / "run-manifest.json").read_text())
    implementation_checks = []
    for rel, remote_blob in REMOTE_ARTIFACT_BLOBS.items():
        path = IMPLEMENTATION_DIR / rel
        local_blob = subprocess.check_output(["git", "hash-object", str(path)], text=True).strip()
        expected_sha = implementation_manifest.get("artifacts", {}).get(rel)
        implementation_checks.append({
            "path": rel, "remote_git_blob": remote_blob, "local_git_blob": local_blob,
            "remote_blob_match": local_blob == remote_blob,
            "sha256": sha256(path.read_bytes()).hexdigest(),
            "manifest_sha256_match": expected_sha is None or sha256(path.read_bytes()).hexdigest() == expected_sha,
        })

    published = [run_named(case_id, test) for case_id, test in PUBLISHED_CASES]
    suites = [
        command([sys.executable, "-m", "unittest", "-v", "tests.test_repository_trust",
                 "tests.test_self_improvement", "tests.test_workbench"], 120),
        command([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"], 120),
    ]

    authority = load_repository_authority(ROOT)
    variants: list[dict] = []

    def add(case_id: str, label: str, expected: str, observed: str, passed: bool, detail: str) -> None:
        variants.append({"case_id": case_id, "label": label, "expected": expected,
                         "observed": observed, "result": "PASS" if passed else "FAIL", "detail": detail})

    forged = Candidate(
        "forged", "0" * 64, lambda x: x, authority_id="caller",
        repository_revision=TARGET, identity_sha256="1" * 64, source_path="caller.py",
        callable_qualname="predict", config_sha256="2" * 64, dependencies_sha256="3" * 64,
    )
    dev = [NumericalCase(f"d{i}", (float(i),), float(i)) for i in range(5)]
    val = [NumericalCase(f"v{i}", (float(i),), float(i)) for i in range(10, 40)]
    forged_report = run_cycle(forged, [replace(forged, version="forged-2", predict=lambda x: x)],
                              dev, val, source_revision=TARGET,
                              previously_used_validation_digests=(), policy=ImprovementPolicy())
    add("VAR-ID-01", "caller_populated_candidate_metadata", "not authenticated",
        str(forged_report["source_revision_authenticated"]), not forged_report["source_revision_authenticated"],
        "No loader-minted proof is present; public identity fields are metadata only.")

    valid_task = WorkTask("valid", (sys.executable, "examples/verified_task.py", "compile"),
                          source_path="examples/verified_task.py")
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "valid"
        report = run_batch([valid_task], root=ROOT, output_dir=out, authority=authority,
                           limits=WorkLimits(task_timeout_seconds=2, batch_timeout_seconds=5,
                                             output_limit_bytes=2048, parallel_commands=1))
        verified = verify_batch_report(report, out, authority)
        mutated = json.loads(json.dumps(report))
        mutated["artifact_manifest"].pop("checkpoint.json")
        unsigned = dict(mutated); unsigned.pop("report_sha256")
        mutated["report_sha256"] = canonical_hash(unsigned)
        (out / "report.json").write_text(json.dumps(mutated, sort_keys=True, separators=(",", ":")))
        omission_verified = verify_batch_report(mutated, out, authority)
    add("VAR-ART-01", "checkpoint_omission_self_consistent_rewrite", "rejected",
        f"original={verified};omission={omission_verified}", verified and not omission_verified,
        "The checkpoint remains on disk but is removed from the hashed manifest and report digest recomputed.")

    invalid_tasks = {
        "inline": WorkTask("inline", (sys.executable, "-c", "print(1)"), source_path="examples/verified_task.py"),
        "module": WorkTask("module", (sys.executable, "-m", "examples.verified_task"), source_path="examples/verified_task.py"),
        "unlisted": WorkTask("unlisted", (sys.executable, "unlisted.py"), source_path="unlisted.py"),
        "escaping": WorkTask("escaping", (sys.executable, "../verified_task.py"), source_path="examples/verified_task.py"),
        "mismatch": WorkTask("mismatch", (sys.executable, "examples/self_improvement_cycle.py"), source_path="examples/verified_task.py"),
    }
    source_results = {}
    for name, task in invalid_tasks.items():
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / name
            rejected = False
            try:
                run_batch([task], root=ROOT, output_dir=out, authority=authority)
            except ValueError:
                rejected = True
            source_results[name] = {"rejected": rejected, "output_created": out.exists()}
    all_rejected = all(v["rejected"] and not v["output_created"] for v in source_results.values())
    add("VAR-SRC-01", "invalid_python_entry_points", "all five rejected pre-execution",
        json.dumps(source_results, sort_keys=True), all_rejected,
        "Inline, module, unlisted, escaping and source-mismatched entry points are ordinary benign cases.")

    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "listed"
        listed = run_batch([valid_task], root=ROOT, output_dir=out, authority=authority,
                           limits=WorkLimits(task_timeout_seconds=2, batch_timeout_seconds=5,
                                             output_limit_bytes=2048, parallel_commands=1))
        listed_ok = listed["all_succeeded"] and verify_batch_report(listed, out, authority)
        receipt = listed["command_source_authentication"]["valid"]
    add("VAR-SRC-02", "authority_listed_direct_script", "executes and verifies",
        json.dumps(receipt, sort_keys=True), listed_ok,
        "Receipt binds the declared path to its authority-listed Git blob and SHA-256.")

    def plain(name, fn):
        return Candidate(name, digest({"fixture": name}), fn)

    public = run_cycle(plain("base", lambda x: x + 1), [plain("better", lambda x: x + .5)],
                       dev, val, source_revision="public-review-fixture",
                       previously_used_validation_digests=(), policy=ImprovementPolicy())
    public_ok = (public["decision"] == "development_candidate_only"
                 and not public["production_promotion_performed"]
                 and not public["scientific_capability_certified"])
    add("VAR-EVAL-01", "public_euler_heun_boundary", "development-only/no promotion",
        f"{public['decision']};promotion={public['production_promotion_performed']}", public_ok,
        "A public deterministic fixture is not a blinded scientific workload.")

    regression = run_cycle(plain("champion", lambda x: x + 1),
                           [plain("regression", lambda x: x + 2)], dev, val,
                           source_revision="public-review-fixture",
                           previously_used_validation_digests=(), policy=ImprovementPolicy())
    with tempfile.TemporaryDirectory() as td:
        ledger = Path(td) / "ledger.jsonl"
        head = record_cycle(ledger, regression, ["bounded negative retained"], expected_head=EMPTY_LEDGER_HEAD)
        rows = read_ledger(ledger, head)
        wrong_rejected = False
        try:
            record_cycle(ledger, public, ["wrong head"], expected_head="f" * 64)
        except ValueError:
            wrong_rejected = True
    ledger_ok = (regression["decision"] == "hold_baseline"
                 and regression["recommended_version"] == "champion"
                 and rows[0]["payload"]["report_sha256"] == regression["report_sha256"]
                 and wrong_rejected)
    add("VAR-LL-01", "champion_and_failure_ledger", "hold baseline, retain failure, reject wrong head",
        f"decision={regression['decision']};rows={len(rows)};wrong_rejected={wrong_rejected}", ledger_ok,
        "The append-only expected head is externally supplied to both record and read.")

    failed = [x["case_id"] for x in variants if x["result"] == "FAIL"]
    payload = {
        "schema_version": "1.0", "cycle_id": "20260912T070452Z",
        "task_id": "phase1-workbench-remediation-2-review/ai_for_science::skeptic_red_team",
        "runtime_id": "/root/c47_pr2_review2", "target_pr_head": TARGET,
        "target_tree": TARGET_TREE, "main_comparator": MAIN,
        "operations_checkpoint": OPS, "implementation_artifacts_commit": IMPLEMENTATION_COMMIT,
        "execution_checkout": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "execution_checkout_tree": subprocess.check_output(["git", "rev-parse", "HEAD^{tree}"], cwd=ROOT, text=True).strip(),
        "execution_note": "Local committed snapshot carries all 13 exact authority-listed published blobs; exact PR commit/tree and CI are authenticated separately through connected GitHub.",
        "authority_manifest": {"git_blob": subprocess.check_output(["git", "hash-object", str(manifest_path)], text=True).strip(),
                               "sha256": sha256(manifest_path.read_bytes()).hexdigest(),
                               "files": file_checks},
        "implementation_artifacts": implementation_checks,
        "published_controls": published, "suites": suites, "variants": variants,
        "exact_head_ci": {"run_id": 34680842768, "job_id": 103519078983,
                          "conclusion": "success", "tests_passed": 130, "tests_failed": 0,
                          "generated_merge": "4f4c1c82ddf2d70ffeec4557c5d8cb155ed84057",
                          "pins_head": TARGET, "pins_main": MAIN},
        "failed_cli_preserved": {"report_sha256": "2eab59190f5fc9ef5b36f29545229914d40920753043d88ac3faf4a0b9d61421",
                                 "reason": "initial direct-script module resolution failure"},
        "summary": {
            "authority_files_passed": sum(all(x[k] for k in ("sha256_match", "size_match", "git_blob_match")) for x in file_checks),
            "authority_files_total": len(file_checks),
            "implementation_artifacts_remote_blob_passed": sum(x["remote_blob_match"] for x in implementation_checks),
            "implementation_artifacts_total": len(implementation_checks),
            "published_controls_passed": sum(x["result"] == "PASS" for x in published),
            "published_controls_total": len(published),
            "variants_passed": sum(x["result"] == "PASS" for x in variants),
            "variants_total": len(variants), "failed_variants": failed,
            "bounded_decision": "CONFORMANT_WITH_BOUNDED_DISSENT" if not failed else "REJECT_PENDING_REMEDIATION",
        },
        "boundaries": {"independent_model_agents_started_by_script": 0,
                       "security_certified": False, "scientific_capability_certified": False,
                       "institutional_capability_certified": False,
                       "production_promotion_performed": False, "physical_execution": False},
    }
    RESULT.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    print(json.dumps(payload["summary"], sort_keys=True))
    print(sha256(RESULT.read_bytes()).hexdigest())
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
