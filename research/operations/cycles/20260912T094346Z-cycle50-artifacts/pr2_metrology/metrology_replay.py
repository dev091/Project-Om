#!/usr/bin/env python3
"""Independent Metrology double replay of exact PR #2 remediation-4.

This executes inspected local Python and deterministic consistency fixtures only.
It is not a security assessment, scientific benchmark, model backend, or promotion.
"""
from __future__ import annotations

from dataclasses import replace
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone


OUT = Path(__file__).resolve().parent
ROOT = OUT / "_work" / "repo"
TARGET = "5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d"
TREE = "86fb08597d4aa22a8e6852ae58d944cfcb9dc46a"
MAIN = "9a6265a503dcaf2e56298927355859e9e8aa6b9c"
REMEDIATION = "aa2bb4e545bb0eedf72ae3fb7439468a0c9aae30"
ACCEPTED_REVIEW = "4b98f6a1e5befacfb842f988cb19f0218c721edd"
PREVIOUS_REVIEW = OUT.parent.parent / "cycle49" / "pr2_review4"
REMEDIATION_DIR = OUT.parent.parent / "cycle49" / "pr2_remediation4"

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


def command(argv: list[str], log_name: str, timeout: float = 180) -> dict:
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONHASHSEED": "0"}
    started = datetime.now(timezone.utc).isoformat()
    done = subprocess.run(argv, cwd=ROOT, env=env, stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          text=True, timeout=timeout, check=False)
    finished = datetime.now(timezone.utc).isoformat()
    raw = done.stdout.encode()
    (OUT / "logs").mkdir(exist_ok=True)
    (OUT / "logs" / log_name).write_bytes(raw)
    return {"argv": argv, "returncode": done.returncode,
            "result": "PASS" if done.returncode == 0 else "FAIL",
            "started_at": started, "finished_at": finished,
            "output_sha256": sha256(raw).hexdigest(), "output_bytes": len(raw),
            "log": f"logs/{log_name}", "tail": done.stdout.splitlines()[-6:]}


def run_named(pass_no: int, case_id: str, test: str) -> dict:
    row = command([sys.executable, "-m", "unittest", "-v", test],
                  f"prior-{pass_no}-{case_id}.log", 60)
    return {"case_id": case_id, "test": test, **row}


def identity(path: Path) -> dict[str, object]:
    data = path.read_bytes()
    return {"sha256": sha256(data).hexdigest(), "size_bytes": len(data)}


def edit(path: Path, change) -> None:
    value = json.loads(path.read_text())
    change(value)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def rebind(package: Path, mutate) -> dict:
    report_path = package / "report.json"
    report = json.loads(report_path.read_text())
    mutate(package)
    task = next(x for x in report["tasks"] if x["task_id"] == "numerical-example")
    for name in task["artifact_paths"]:
        item = identity(package / name)
        task["artifacts"][name] = item
        report["artifact_manifest"][name] = item
    receipt = package / "numerical-example.json"
    receipt.write_text(json.dumps(task, indent=2, sort_keys=True) + "\n")
    report["artifact_manifest"]["numerical-example.json"] = identity(receipt)
    checkpoint_path = package / "checkpoint.json"
    checkpoint = json.loads(checkpoint_path.read_text())
    checkpoint["tasks"] = report["tasks"]
    checkpoint_path.write_text(json.dumps(checkpoint, indent=2, sort_keys=True) + "\n")
    report["artifact_manifest"]["checkpoint.json"] = identity(checkpoint_path)
    unsigned = dict(report)
    unsigned.pop("report_sha256", None)
    report["report_sha256"] = canonical_hash(unsigned)
    report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    return report


def verify_manifest(directory: Path, manifest_name: str = "artifact-manifest.json") -> dict:
    manifest = json.loads((directory / manifest_name).read_text())
    rows = []
    for item in manifest["files"]:
        path = directory / item["path"]
        rows.append({"path": item["path"], "exists": path.is_file(),
                     "sha256_match": path.is_file() and sha256(path.read_bytes()).hexdigest() == item["sha256"],
                     "size_match": path.is_file() and path.stat().st_size == item["size_bytes"]})
    return {"declared": len(rows), "passed": sum(r["exists"] and r["sha256_match"] and r["size_match"] for r in rows),
            "rows": rows}


def verify_sha256s(directory: Path) -> dict:
    rows = []
    for line in (directory / "SHA256SUMS").read_text().splitlines():
        expected, rel = line.split("  ", 1)
        path = directory / rel
        rows.append({"path": rel, "exists": path.is_file(),
                     "sha256_match": path.is_file() and sha256(path.read_bytes()).hexdigest() == expected})
    return {"declared": len(rows), "passed": sum(r["exists"] and r["sha256_match"] for r in rows), "rows": rows}


def main() -> int:
    started = datetime.now(timezone.utc).isoformat()
    sys.path.insert(0, str(ROOT))
    from src.council.improvement_ledger import EMPTY_LEDGER_HEAD, read_ledger, record_cycle
    from src.council.repository_trust import load_repository_authority
    from src.council.self_improvement import Candidate, ImprovementPolicy, NumericalCase, digest, run_cycle
    from src.council.workbench import WorkLimits, WorkTask, run_batch, verify_batch_report

    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    tree = subprocess.check_output(["git", "rev-parse", "HEAD^{tree}"], cwd=ROOT, text=True).strip()
    authority = load_repository_authority(ROOT, revision=TARGET)
    authority_rows = []
    for rel, rec in authority.files.items():
        path = ROOT / rel
        authority_rows.append({"path": rel,
            "sha256_match": sha256(path.read_bytes()).hexdigest() == rec.sha256,
            "size_match": path.stat().st_size == rec.size_bytes,
            "git_blob_match": subprocess.check_output(["git", "hash-object", str(path)], cwd=ROOT, text=True).strip() == rec.git_blob_sha})

    prior = {str(n): [run_named(n, case, test) for case, test in PUBLISHED_CASES] for n in (1, 2)}
    affected = command([sys.executable, "-m", "unittest", "-v", "tests.test_repository_trust",
                        "tests.test_self_improvement", "tests.test_workbench"], "affected.log")
    full = command([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"], "full.log")

    with tempfile.TemporaryDirectory(dir=OUT) as td:
        temporary = Path(td)
        fresh = temporary / "fresh"
        cli = command([sys.executable, "-m", "examples.run_workbench", "--output", str(fresh),
                       "--source-revision", TARGET], "fresh-cli.log")
        valid_report = json.loads((fresh / "report.json").read_text())
        evaluation = json.loads((fresh / "numerical/evaluation.json").read_text())
        valid_success = verify_batch_report(valid_report, fresh, authority)
        artifact_set = set(valid_report["artifact_manifest"])
        expected_artifacts = {"checkpoint.json", "compile.json", "compile.log",
            "improvement-tests.json", "improvement-tests.log", "numerical-example.json",
            "numerical-example.log", "numerical/evaluation.json",
            "development-learning-ledger.jsonl", "numerical/ledger-entry.json", "numerical/ledger-head.json"}

        semantic = []
        mutations = {
            "run_id": lambda p: edit(p / "numerical/evaluation.json", lambda x: x.__setitem__("run_id", "different-run")),
            "candidate_identity": lambda p: edit(p / "numerical/evaluation.json", lambda x: x["candidate_validation"].__setitem__("identity_sha256", "f" * 64)),
            "validation_workload_digest": lambda p: edit(p / "numerical/evaluation.json", lambda x: x.__setitem__("validation_digest", "e" * 64)),
            "authority_id": lambda p: edit(p / "numerical/evaluation.json", lambda x: x["repository_authority"].__setitem__("authority_id", "different-authority")),
            "ledger_jsonl_bytes": lambda p: (p / "development-learning-ledger.jsonl").write_bytes((p / "development-learning-ledger.jsonl").read_bytes() + b"\n"),
            "retained_ledger_head": lambda p: edit(p / "numerical/ledger-head.json", lambda x: x.__setitem__("ledger_head", "d" * 64)),
        }
        for name, mutation in mutations.items():
            trial = temporary / name
            shutil.copytree(fresh, trial)
            rebound = rebind(trial, mutation)
            accepted = verify_batch_report(rebound, trial, authority)
            semantic.append({"case": name, "expected": "reject", "observed": "accept" if accepted else "reject",
                             "result": "FAIL" if accepted else "PASS"})

        failed_dir = temporary / "failed-complete"
        failed_tasks = [
            WorkTask("a", (sys.executable, "examples/verified_task.py", "compile"), source_path="examples/verified_task.py"),
            WorkTask("b", (sys.executable, "examples/verified_task.py", "invalid-choice"), source_path="examples/verified_task.py"),
            WorkTask("c", (sys.executable, "examples/verified_task.py", "compile"), source_path="examples/verified_task.py"),
        ]
        failed_report = run_batch(failed_tasks, root=ROOT, output_dir=failed_dir, authority=authority,
                                  limits=WorkLimits(parallel_commands=1, task_timeout_seconds=10, batch_timeout_seconds=30),
                                  run_id="review-valid-failed-package")
        valid_failed = (not failed_report["all_succeeded"] and verify_batch_report(failed_report, failed_dir, authority)
                        and len(failed_report["artifact_manifest"]) == 7)

        variants = []
        def add(case, passed, observed): variants.append({"case": case, "result": "PASS" if passed else "FAIL", "observed": observed})
        forged = Candidate("forged", "0" * 64, lambda x: x, authority_id="caller", repository_revision=TARGET,
            identity_sha256="1" * 64, source_path="caller.py", callable_qualname="predict",
            config_sha256="2" * 64, dependencies_sha256="3" * 64)
        dev = [NumericalCase(f"d{i}", (float(i),), float(i)) for i in range(5)]
        val = [NumericalCase(f"v{i}", (float(i),), float(i)) for i in range(10, 40)]
        forged_report = run_cycle(forged, [replace(forged, version="forged-2", predict=lambda x: x)], dev, val,
                                  source_revision=TARGET, previously_used_validation_digests=(), policy=ImprovementPolicy())
        add("VAR-ID-01", not forged_report["source_revision_authenticated"], str(forged_report["source_revision_authenticated"]))

        valid_task = WorkTask("valid", (sys.executable, "examples/verified_task.py", "compile"), source_path="examples/verified_task.py")
        omission = temporary / "omission"
        omission_report = run_batch([valid_task], root=ROOT, output_dir=omission, authority=authority,
                                    limits=WorkLimits(parallel_commands=1), run_id="variant-omission")
        original_ok = verify_batch_report(omission_report, omission, authority)
        altered = json.loads(json.dumps(omission_report)); altered["artifact_manifest"].pop("checkpoint.json")
        unsigned = dict(altered); unsigned.pop("report_sha256")
        altered["report_sha256"] = canonical_hash(unsigned)
        (omission / "report.json").write_text(json.dumps(altered, sort_keys=True, separators=(",", ":")))
        add("VAR-ART-01", original_ok and not verify_batch_report(altered, omission, authority), "original accepted; omission rejected")

        invalid = [
            WorkTask("inline", (sys.executable, "-c", "print(1)"), source_path="examples/verified_task.py"),
            WorkTask("module", (sys.executable, "-m", "examples.verified_task"), source_path="examples/verified_task.py"),
            WorkTask("unlisted", (sys.executable, "unlisted.py"), source_path="unlisted.py"),
            WorkTask("escaping", (sys.executable, "../verified_task.py"), source_path="examples/verified_task.py"),
            WorkTask("mismatch", (sys.executable, "examples/self_improvement_cycle.py"), source_path="examples/verified_task.py"),
        ]
        invalid_ok = True
        for index, task in enumerate(invalid):
            try: run_batch([task], root=ROOT, output_dir=temporary / f"invalid-{index}", authority=authority)
            except ValueError: pass
            else: invalid_ok = False
        add("VAR-SRC-01", invalid_ok, "five source-shape cases rejected pre-execution")

        listed = temporary / "listed"
        listed_report = run_batch([valid_task], root=ROOT, output_dir=listed, authority=authority,
                                  limits=WorkLimits(parallel_commands=1), run_id="variant-listed")
        add("VAR-SRC-02", listed_report["all_succeeded"] and verify_batch_report(listed_report, listed, authority),
            json.dumps(listed_report["command_source_authentication"]["valid"], sort_keys=True))

        def plain(name, fn): return Candidate(name, digest({"fixture": name}), fn)
        public = run_cycle(plain("base", lambda x: x + 1), [plain("better", lambda x: x + .5)], dev, val,
                           source_revision="public-review-fixture", previously_used_validation_digests=(), policy=ImprovementPolicy())
        add("VAR-EVAL-01", public["decision"] == "development_candidate_only" and not public["production_promotion_performed"]
            and not public["scientific_capability_certified"], public["decision"])

        regression = run_cycle(plain("champion", lambda x: x + 1), [plain("regression", lambda x: x + 2)], dev, val,
                               source_revision="public-review-fixture", previously_used_validation_digests=(), policy=ImprovementPolicy())
        ledger = temporary / "ledger.jsonl"
        ledger_head = record_cycle(ledger, regression, ["bounded negative retained"], expected_head=EMPTY_LEDGER_HEAD)
        rows = read_ledger(ledger, ledger_head)
        wrong_rejected = False
        try: record_cycle(ledger, public, ["wrong head"], expected_head="f" * 64)
        except ValueError: wrong_rejected = True
        add("VAR-LL-01", regression["decision"] == "hold_baseline" and rows[0]["payload"]["report_sha256"] == regression["report_sha256"] and wrong_rejected,
            f"decision={regression['decision']};rows={len(rows)};wrong_head_rejected={wrong_rejected}")

    previous_auth = verify_manifest(PREVIOUS_REVIEW)
    remediation_auth = verify_sha256s(REMEDIATION_DIR)
    shutil.copy2(REMEDIATION_DIR / "logs/github-ci-job-103532045140.log", OUT / "logs/github-ci-job-103532045140.log")

    semantic_pass = sum(x["result"] == "PASS" for x in semantic)
    prior_pass = sum(x["result"] == "PASS" for rows in prior.values() for x in rows)
    variants_pass = sum(x["result"] == "PASS" for x in variants)
    all_ok = all([
        head == TARGET, tree == TREE,
        all(all(r[k] for k in ("sha256_match", "size_match", "git_blob_match")) for r in authority_rows),
        previous_auth["passed"] == previous_auth["declared"],
        remediation_auth["passed"] == remediation_auth["declared"],
        prior_pass == 28, affected["result"] == "PASS", full["result"] == "PASS", cli["result"] == "PASS",
        valid_success, valid_failed, artifact_set == expected_artifacts,
        semantic_pass == 6, variants_pass == 6,
    ])
    result = {
        "schema_version": "1.0", "cycle_id": "20260912T094346Z",
        "task_id": "phase1-workbench-remediation-3-review/metrology_verification::reproducibility_reviewer",
        "runtime_id": "/root/c50_pr2_metrology", "started_at": started,
        "finished_at": datetime.now(timezone.utc).isoformat(),
        "disposition": "PASS" if all_ok else "REJECT",
        "source": {"repository": "dev091/Project-Om", "pr": 2, "head": TARGET, "tree": TREE,
                   "base_main": MAIN, "local_head": head, "local_tree": tree},
        "durable_start": {"operations_commit": "4266d7b02bbb2aad1b2de61d50a679066d6a5e25",
                          "state_blob": "304c01e1f23a1354fdbd4791b57960d9fdfd2735",
                          "receipt_blob": "839caf5e6eede71d0ed7acf0f4b036503f58d51b"},
        "evidence": {"accepted_review_commit": ACCEPTED_REVIEW, "accepted_review_manifest": previous_auth,
                     "remediation_commit": REMEDIATION, "remediation_sha256s": remediation_auth},
        "authority_files": {"passed": sum(all(r[k] for k in ("sha256_match", "size_match", "git_blob_match")) for r in authority_rows),
                            "total": len(authority_rows), "rows": authority_rows},
        "semantic_rebindings": {"passed": semantic_pass, "total": 6, "unsafe_accepts": 6 - semantic_pass, "cases": semantic},
        "valid_packages": {"successful_accepted": valid_success, "successful_artifacts": len(artifact_set),
                           "successful_artifact_set_exact": artifact_set == expected_artifacts,
                           "failed_complete_accepted": valid_failed, "failed_artifacts": 7, "false_rejects": int(not valid_success) + int(not valid_failed)},
        "prior_controls": {"passed": prior_pass, "total": 28, "replays": prior},
        "cycle47_variants": {"passed": variants_pass, "total": 6, "cases": variants},
        "development_workload": {
            "scope": evaluation.get("scope"),
            "decision": evaluation.get("decision"),
            "metric": evaluation.get("metric"),
            "baseline_version": evaluation.get("baseline_version"),
            "recommended_version": evaluation.get("recommended_version"),
            "development_digest": evaluation.get("development_digest"),
            "validation_digest": evaluation.get("validation_digest"),
            "validation_content_digest": evaluation.get("validation_content_digest"),
            "baseline_development_error": evaluation["baseline_development"]["mean_normalized_absolute_error"],
            "baseline_validation_error": evaluation["baseline_validation"]["mean_normalized_absolute_error"],
            "candidate_development_error": evaluation["candidate_development"][-1]["mean_normalized_absolute_error"],
            "candidate_validation_error": evaluation["candidate_validation"]["mean_normalized_absolute_error"],
            "relative_error_reduction": evaluation.get("relative_error_reduction"),
            "validation_regressions": evaluation.get("validation_regressions"),
            "prediction_calls": evaluation.get("prediction_calls"),
            "public_fixture_development_only": evaluation.get("public_fixture_development_only"),
            "production_promotion_performed": evaluation.get("production_promotion_performed"),
        },
        "tests": {"affected": affected, "full": full, "fresh_cli": cli,
                  "exact_head_ci": {"run_id": 34685642419, "job_id": 103532045140, "status": "completed",
                    "conclusion": "success", "tests": "139/139", "generated_merge": "e6205901e21d819b1b92e25ecbc2e4ddfdfe7634",
                    "head": TARGET, "base": MAIN, "raw_log": "logs/github-ci-job-103532045140.log"}},
        "boundaries": {"historical_missing_bytes_reclassified": False, "public_workload_development_only": True,
                       "production_promotion": False, "security_certified": False,
                       "scientific_capability_certified": False, "institutional_capability_certified": False,
                       "physical_execution": False, "paid_api": False},
        "dissent": "Internally coherent package rewriting remains possible to an actor able to rewrite every retained byte; independently retained operations heads remain necessary.",
        "falsifiers": ["any of six coherent semantic rebindings is accepted", "either valid complete package class is rejected",
                       "source or evidence identity mismatch", "affected/full tests or exact-head CI fail"],
    }
    (OUT / "machine-results.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"disposition": result["disposition"], "semantic": f"{semantic_pass}/6",
                      "valid": f"{2-result['valid_packages']['false_rejects']}/2", "prior": f"{prior_pass}/28",
                      "variants": f"{variants_pass}/6", "affected": affected["result"], "full": full["result"]}, sort_keys=True))
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
