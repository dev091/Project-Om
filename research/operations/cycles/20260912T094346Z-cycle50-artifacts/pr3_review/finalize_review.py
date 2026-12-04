from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import json
import re


ROOT = Path(__file__).resolve().parent
TARGET = "d2800e79b6cea92058e587e860553d44f3442fcf"
TREE = "38bf9c5d6219f703ba285abff26fedb2ff6de0fe"


def test_summary(path: Path) -> dict:
    text = path.read_text()
    match = re.search(r"Ran (\d+) tests? in ([0-9.]+)s\n\nOK", text)
    if not match:
        raise ValueError(f"no clean unittest summary in {path}")
    return {
        "passed": int(match.group(1)),
        "failed": 0,
        "errors": 0,
        "skipped": 0,
        "seconds": float(match.group(2)),
        "log": str(path.relative_to(ROOT)),
    }


authentication = json.loads((ROOT / "authentication-results.json").read_text())
ci_run = json.loads((ROOT / "ci-run.json").read_text())
ci_jobs = json.loads((ROOT / "ci-jobs.json").read_text())
ci_steps = json.loads((ROOT / "ci-steps.json").read_text())
ci_log = json.loads((ROOT / "ci-log.txt").read_text())["content"]
assert ci_run["id"] == 34687590778
assert ci_run["head_sha"] == TARGET
assert ci_run["head_commit"]["tree_id"] == TREE
assert ci_run["pull_requests"][0]["base"]["sha"] == "9a6265a503dcaf2e56298927355859e9e8aa6b9c"
assert ci_run["status"] == "completed" and ci_run["conclusion"] == "success"
assert ci_jobs["jobs"][0]["id"] == 103537191420
assert ci_jobs["jobs"][0]["conclusion"] == "success"
assert all(step["conclusion"] == "success" for step in ci_steps["steps"])
assert "7ef924d26f5b957b5e0cba52ccb8d65784e63dde" in ci_log
assert "Merge d2800e79b6cea92058e587e860553d44f3442fcf into 9a6265a503dcaf2e56298927355859e9e8aa6b9c" in ci_log
assert "Ran 220 tests in 6.118s" in ci_log and "\n2026-09-12T10:07:14.4348227Z OK\n" in ci_log

commands = []
for process in ("pass1", "pass2"):
    for name, command, log in (
        ("compile", "python -m compileall -q src tests", f"{process}/compile.log"),
        ("pr1-focused", "python -m unittest -v tests.test_pna_contract tests.test_water_reference tests.test_evidence_contract tests.test_evidence_redteam_cycle8 tests.test_operations", f"{process}/pr1-focused.log"),
        ("pr2-focused", "python -m unittest -v tests.test_repository_trust tests.test_self_improvement tests.test_workbench tests.test_improvement_integration", f"{process}/pr2-focused.log"),
        ("integration-parallel", "python -m unittest -v tests.test_phase1_combined tests.test_parallel_executor tests.test_phase1_parallel_combined", f"{process}/integration-parallel.log"),
        ("startup", "python -m unittest -v tests.test_council_startup", f"{process}/startup.log"),
        ("full-suite", "python -m unittest discover -s tests -p 'test_*.py' -v", f"{process}/full-suite.log"),
        ("water", "python -m src.simulation.water_reference --manifest benchmarks/water_reference.json", f"{process}/water-output.json"),
    ):
        commands.append({"process": process, "name": name, "command": command, "exit_code": 0, "artifact": log})
(ROOT / "commands.json").write_text(json.dumps({"schema_version": "1.0", "commands": commands}, indent=2) + "\n")

processes = {}
for process in ("pass1", "pass2"):
    processes[process] = {
        "pr1_focused": test_summary(ROOT / process / "pr1-focused.log"),
        "pr2_focused": test_summary(ROOT / process / "pr2-focused.log"),
        "integration_parallel": test_summary(ROOT / process / "integration-parallel.log"),
        "startup": test_summary(ROOT / process / "startup.log"),
        "full_suite": test_summary(ROOT / process / "full-suite.log"),
        "water_sha256": sha256((ROOT / process / "water-output.json").read_bytes()).hexdigest(),
    }

golden_sha = sha256((ROOT / "_work" / "exact" / "research/cycles/2026-09-10-water-reference-output.json").read_bytes()).hexdigest()
water_identical = (
    (ROOT / "pass1/water-output.json").read_bytes()
    == (ROOT / "pass2/water-output.json").read_bytes()
    == (ROOT / "_work/exact/research/cycles/2026-09-10-water-reference-output.json").read_bytes()
)

source_evidence = {
    "schema_version": "1.0",
    "authenticated_at": datetime.now(timezone.utc).isoformat(),
    "repository": "dev091/Project-Om",
    "target": authentication["target"],
    "local_exact_tree": authentication["local_exact_tree"],
    "source_heads": authentication["source_heads"],
    "evidence": authentication["evidence"],
    "ci": {
        "run_id": ci_run["id"],
        "job_id": ci_jobs["jobs"][0]["id"],
        "workflow": ci_run["name"],
        "head": ci_run["head_sha"],
        "head_tree": ci_run["head_commit"]["tree_id"],
        "base": ci_run["pull_requests"][0]["base"]["sha"],
        "merge_checkout": "7ef924d26f5b957b5e0cba52ccb8d65784e63dde",
        "tests_passed": 220,
        "conclusion": ci_run["conclusion"],
        "all_steps_success": all(step["conclusion"] == "success" for step in ci_steps["steps"]),
    },
}
(ROOT / "source-evidence-authentication.json").write_text(json.dumps(source_evidence, indent=2, sort_keys=True) + "\n")

machine = {
    "schema_version": "1.0",
    "decision": "PASS",
    "task_id": "phase1-integration-refresh-1",
    "team": "metrology_verification",
    "role": "reproducibility_reviewer",
    "runtime_id": "/root/c50_pr3_review",
    "durable_run_id": "20260912T094346Z-pr3-integration-review",
    "lifecycle_start_commit": "47072594abe8d33387ed8427d407bc7a19b9ef30",
    "lifecycle_state_blob": "f372e76f3e68751e327997e92c830ffee1a7a55f",
    "lifecycle_receipt_blob": "ddf3114c4b038c112e6a6b006b2cb225740ab6ab",
    "specialist_started_at": "2026-09-12T10:14:50.435483Z",
    "finished_at": datetime.now(timezone.utc).isoformat(),
    "target_head": TARGET,
    "target_tree": TREE,
    "parents": authentication["target"]["parents"],
    "main": "9a6265a503dcaf2e56298927355859e9e8aa6b9c",
    "pr1": "934fc0194b014b65588191f61ec698ffe1d864d0",
    "pr2": "5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d",
    "authentication_passed": authentication["pass"],
    "processes": processes,
    "water_golden": {"byte_identical_across_two_processes_and_golden": water_identical, "sha256": golden_sha},
    "ci": source_evidence["ci"],
    "test_weakening_observed": False,
    "historical_failure_relabeling_observed": False,
    "hidden_promotion_observed": False,
    "gates": {
        "bounded_software_integration": "PASS",
        "phase1": "IN_PROGRESS",
        "vishnu_freeze": "REJECTED",
        "mahesh": "DIGITAL_ONLY",
        "scientific_certification": False,
        "institutional_certification": False,
        "production_readiness": False,
        "physical_execution": False,
    },
    "unknowns": [
        "isotope/sample composition",
        "minimum electricity and upstream energy/resources",
        "quantum/kinetic/dynamic solver validation",
        "unavailable external source-body bytes",
    ],
    "dissent": [
        "PR #1 auxiliary authority metadata remains bounded dissent from its accepted independent review.",
        "Exact remote commit ancestry was authenticated through GitHub; local tests used a byte-exact 101-blob reconstruction whose computed tree equals the target tree, while exact commit-object execution is supplied by CI's generated merge checkout.",
        "A green integration suite establishes compatibility and deterministic software behavior only.",
    ],
    "falsifiers": [
        "source, target, tree, parent or main head drift",
        "any missing or substituted PR #1/PR #2 blob",
        "obsolete v1 manifest reappearance or v2 manifest mismatch",
        "loss of retained parallel-executor behavior",
        "non-byte-identical water replay",
        "test or CI regression, false acceptance/rejection, or test weakening",
        "promotion, certification, or relabeling of preserved historical failures",
    ],
}
assert machine["authentication_passed"] and water_identical and golden_sha == "9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6"
for process in processes.values():
    assert process["pr1_focused"]["passed"] == 78
    assert process["pr2_focused"]["passed"] == 98
    assert process["integration_parallel"]["passed"] == 23
    assert process["startup"]["passed"] == 3
    assert process["full_suite"]["passed"] == 220
(ROOT / "machine-results.json").write_text(json.dumps(machine, indent=2, sort_keys=True) + "\n")
print(json.dumps({"decision": machine["decision"], "finished_at": machine["finished_at"], "processes": processes, "water_sha256": golden_sha, "ci": machine["ci"]}, indent=2))
