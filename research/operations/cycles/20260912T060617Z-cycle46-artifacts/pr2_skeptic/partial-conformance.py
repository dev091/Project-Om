"""Independent read-only review probes for Project Om PR #2 a6c9e07.

The exact published source blobs are authenticated separately through GitHub.  This
script runs against a local Git checkout whose relevant blob IDs match that head.
It creates only caller-selected temporary/output evidence.  It is not a model agent,
security sandbox, scientific benchmark, or production promotion mechanism.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parent / "snapshot"
TARGET = "a6c9e07e0612852c67dfa97e5f89821c19ef9e69"
sys.path.insert(0, str(ROOT))

from src.council.improvement_ledger import EMPTY_LEDGER_HEAD, read_ledger, record_cycle
from src.council.repository_trust import load_repository_authority
from src.council.self_improvement import Candidate, NumericalCase, digest, run_cycle, verify_report
from src.council.workbench import WorkLimits, WorkTask, run_batch, verify_batch_report


EXPECTED_BLOBS = {
    "AGENTS.md": "e58f6677f778f58f0df16ad537729c3da39879e1",
    "examples/run_workbench.py": "8d595975eb69ea041248958741160042a328696f",
    "examples/self_improvement_cycle.py": "8bfeb246705be9f5fae3a9080db2553997266aff",
    "research/operations/WORKBENCH.md": "b76633cc8e617d2b6dc9fa1584b43eaa273f110a",
    "research/operations/evaluation-authority.json": "921ab7f5f15b197bb23313182f149beed031156a",
    "research/operations/self-improvement-policy.json": "9b30b6e644c7dcfd5c9557c8f320dbf8feeafc77",
    "skills/self-improvement/SKILL.md": "1595f7536bffedb6a77f4ba9114a0693d2ea1a78",
    "skills/workbench/SKILL.md": "37fd2790c4c107259e70607b3d8398776cb4a6c6",
    "src/council/improvement_ledger.py": "af19a7ed09bfec10fd0ec72c9b942ff477878456",
    "src/council/orchestrator.py": "9df57f7604547fcd84c3b9a60ade3eff3d2f9edf",
    "src/council/repository_trust.py": "2ad7a1947a67742b256b59e9edd9431c09cc014d",
    "src/council/self_improvement.py": "d2f76ef9a226528ba15c79e8c3ebd3433f9664d2",
    "src/council/workbench.py": "8ad5d39c795aa7e6b011f5a79519f978175892cb",
    "tests/test_repository_trust.py": "f3238415768a92a1d2f56e99546be2ee1c4d72bb",
    "tests/test_self_improvement.py": "f5481066146dc8e4cfb5de646928fef83e89ac62",
    "tests/test_workbench.py": "3cf0bfaa10e78cb36df6ad3d42a0496e09db10d4",
}

PRIOR_CASES = [
    ("ATK-SI-01", "tests.test_repository_trust.RepositoryAuthorityTests.test_fake_revision_and_caller_flags_cannot_mint_authority"),
    ("ATK-SI-02", "tests.test_repository_trust.RepositoryAuthorityTests.test_fake_revision_and_caller_flags_cannot_mint_authority"),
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


def now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def candidate(version: str, fn, revision: str = "caller-revision") -> Candidate:
    return Candidate(
        version, "0" * 64, fn, authority_id="caller-authority",
        repository_revision=revision, identity_sha256="1" * 64,
        source_path="caller.py", callable_qualname="predict",
        config_sha256="2" * 64, dependencies_sha256="3" * 64,
    )


def cases(prefix: str, start: int, count: int) -> list[NumericalCase]:
    return [NumericalCase(f"{prefix}-{i}", (float(i),), float(i))
            for i in range(start, start + count)]


def make_report() -> dict:
    return run_cycle(
        candidate("baseline", lambda x: x + 1),
        [candidate("candidate", lambda x: x)],
        cases("dev", 0, 8), cases("val", 20, 30),
        source_revision="caller-revision", previously_used_validation_digests=(),
    )


def run() -> dict:
    result = {
        "schema_version": "1.0",
        "target": TARGET,
        "started_at": now(),
        "command_processes_are_model_agents": False,
        "scientific_capability_certified": False,
        "production_promotion_performed": False,
        "published_blob_authentication": [],
        "prior_cycle44_matrix": [],
        "novel_cases": [],
    }

    for path, expected in EXPECTED_BLOBS.items():
        actual = subprocess.check_output(["git", "hash-object", path], cwd=ROOT, text=True).strip()
        result["published_blob_authentication"].append(
            {"path": path, "expected_git_blob": expected, "local_git_blob": actual,
             "matched": actual == expected,
             "sha256": sha256((ROOT / path).read_bytes()).hexdigest(),
             "size_bytes": (ROOT / path).stat().st_size}
        )

    for case_id, test in PRIOR_CASES:
        completed = subprocess.run(
            [sys.executable, "-m", "unittest", "-v", test], cwd=ROOT,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=30,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}, check=False,
        )
        result["prior_cycle44_matrix"].append(
            {"case_id": case_id, "test": test, "returncode": completed.returncode,
             "result": "PASS" if completed.returncode == 0 else "FAIL",
             "output_sha256": sha256(completed.stdout.encode()).hexdigest(),
             "last_line": next((x for x in reversed(completed.stdout.splitlines()) if x), "")}
        )

    # Novel N01: optional Candidate metadata are caller-constructible.  The low-level
    # API correctly remains development-only, but its authentication flag is forgeable.
    forged_report = make_report()
    result["novel_cases"].append({
        "case_id": "ATK-C46-SI-01", "area": "caller_forged_candidate_metadata",
        "outcome": "VULNERABLE", "severity": "medium",
        "observation": {
            "source_revision_authenticated": forged_report["source_revision_authenticated"],
            "decision": forged_report["decision"],
            "public_fixture_development_only": forged_report["public_fixture_development_only"],
        },
        "boundary": "No production promotion occurs; the defect is a misleading report field.",
    })

    # Novel N02: bind_candidate checks an authenticated file path and qualname but not
    # that the in-memory code object actually came from those bytes.
    authority = load_repository_authority(ROOT)
    example_path = ROOT / "examples" / "self_improvement_cycle.py"
    namespace: dict = {}
    exec(compile("def euler(k, t, *, steps):\n    return 123.0\n",
                 str(example_path), "exec"), namespace)
    forged_callable = namespace["euler"]
    bound = authority.bind_candidate(
        "euler-8", forged_callable, config={"steps": 8},
        dependencies={"python": ">=3.12", "stdlib": "decimal,functools,hashlib,math"},
        candidate_type=Candidate,
    )
    result["novel_cases"].append({
        "case_id": "ATK-C46-SI-02", "area": "in_memory_callable_rebind",
        "outcome": "VULNERABLE", "severity": "high",
        "observation": {"repository_authenticated": bound.repository_authenticated,
                        "repository_revision": bound.repository_revision,
                        "claimed_source_sha256": bound.source_sha256,
                        "observed_prediction": bound.predict(1.0, 2.0, steps=8)},
        "falsifier": "Binding rejects a same-path/same-qualname code object not loaded from authenticated bytes.",
    })

    # Novel N03: the authority lists 12 files, but the bounded runner can execute an
    # unlisted Python module.  Current-source reauthentication therefore covers only
    # a subset of executable bytes.
    with tempfile.TemporaryDirectory() as td:
        temp_root = Path(td) / "repo"
        shutil.copytree(ROOT, temp_root, ignore=shutil.ignore_patterns(".git", "__pycache__", "artifacts"))
        subprocess.run(["git", "init", "-q"], cwd=temp_root, check=True)
        subprocess.run(["git", "config", "user.email", "review@example.invalid"], cwd=temp_root, check=True)
        subprocess.run(["git", "config", "user.name", "Independent Review"], cwd=temp_root, check=True)
        subprocess.run(["git", "add", "."], cwd=temp_root, check=True)
        subprocess.run(["git", "commit", "-qm", "authenticated snapshot"], cwd=temp_root, check=True)
        temp_authority = load_repository_authority(temp_root)
        unlisted = temp_root / "src" / "council" / "quality.py"
        unlisted.write_text(unlisted.read_text() + "\nC46_UNLISTED_SENTINEL = 'executed'\n")
        out = Path(td) / "batch"
        batch = run_batch(
            [WorkTask("unlisted-import", (sys.executable, "-c",
                      "from src.council.quality import C46_UNLISTED_SENTINEL; print(C46_UNLISTED_SENTINEL)"))],
            root=temp_root, output_dir=out, authority=temp_authority,
            limits=WorkLimits(task_timeout_seconds=2, batch_timeout_seconds=5, output_limit_bytes=1024),
        )
        verified = verify_batch_report(batch, out, temp_authority)
        result["novel_cases"].append({
            "case_id": "ATK-C46-WB-01", "area": "unlisted_executable_source_rebind",
            "outcome": "VULNERABLE", "severity": "high",
            "observation": {"authority_file_count": len(temp_authority.files),
                            "mutated_path_declared": "src/council/quality.py" in temp_authority.files,
                            "task_status": batch["tasks"][0]["status"],
                            "task_output": (out / "unlisted-import.log").read_text().strip(),
                            "all_succeeded": batch["all_succeeded"],
                            "verify_batch_report": verified},
            "falsifier": "Every executable/imported byte is authenticated or execution of undeclared Python code fails closed.",
        })

    # Novel N04: report and ledger hashes are unkeyed integrity checks.  A writer can
    # alter semantic fields and recompute them; this must not be treated as authority.
    honest = make_report()
    forged = deepcopy(honest)
    forged["decision"] = "forged-promotion-record"
    forged["production_promotion_performed"] = True
    forged.pop("report_sha256")
    forged["report_sha256"] = digest(forged)
    with tempfile.TemporaryDirectory() as td:
        ledger_path = Path(td) / "ledger.jsonl"
        head = record_cycle(ledger_path, forged, ["adversarial rewritten report"],
                            expected_head=EMPTY_LEDGER_HEAD)
        stored = read_ledger(ledger_path, head)[0]["payload"]
    result["novel_cases"].append({
        "case_id": "ATK-C46-LL-01", "area": "unkeyed_report_and_ledger_semantics",
        "outcome": "VULNERABLE", "severity": "medium",
        "observation": {"forged_report_verified": verify_report(forged),
                        "stored_decision": stored["decision"],
                        "stored_production_promotion_performed": stored["production_promotion_performed"]},
        "boundary": "The module documents hashes as non-authentication and has no auto-promotion; an external authenticated record is still required.",
    })

    result["finished_at"] = now()
    result["summary"] = {
        "published_blob_matches": sum(x["matched"] for x in result["published_blob_authentication"]),
        "published_blob_total": len(result["published_blob_authentication"]),
        "prior_matrix_passed": sum(x["result"] == "PASS" for x in result["prior_cycle44_matrix"]),
        "prior_matrix_total": len(result["prior_cycle44_matrix"]),
        "novel_vulnerabilities": sum(x["outcome"] == "VULNERABLE" for x in result["novel_cases"]),
        "novel_total": len(result["novel_cases"]),
    }
    return result


if __name__ == "__main__":
    payload = run()
    destination = Path(__file__).resolve().parent / "attack-results.json"
    destination.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n")
    print(json.dumps(payload["summary"], sort_keys=True))
    print(sha256(destination.read_bytes()).hexdigest())
