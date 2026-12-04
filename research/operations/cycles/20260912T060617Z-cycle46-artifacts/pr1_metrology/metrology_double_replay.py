"""Independent deterministic replay of PR #1 semantics evidence.

This script reads an already authenticated exact-head snapshot and predecessor
review artifacts. It does not edit repository source or operations state.
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys


WORKSPACE = Path(__file__).resolve().parents[2]
SNAPSHOT = WORKSPACE / "cycle45" / "pr1_semantics"
SAFETY = WORKSPACE / "cycle46" / "pr1_safety_recovery"
EXPECTED_TREE = Path(__file__).with_name("expected-tree.tsv")
EXACT_HEAD = "934fc0194b014b65588191f61ec698ffe1d864d0"
EXACT_TREE = "43e679a004c91db861c7072438c6e3d86ceee677"


def sha256(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def git_blob(payload: bytes) -> str:
    prefix = f"blob {len(payload)}\0".encode()
    return hashlib.sha1(prefix + payload).hexdigest()


def authenticate_tree() -> dict[str, object]:
    results = []
    for line in EXPECTED_TREE.read_text().splitlines():
        expected, path = line.split("\t", 1)
        payload = (SNAPSHOT / path).read_bytes()
        actual = git_blob(payload)
        results.append({"path": path, "expected": expected, "actual": actual, "matched": actual == expected})
    return {
        "tree": EXACT_TREE,
        "tracked_blobs": len(results),
        "mismatches": sum(not item["matched"] for item in results),
        "all_matched": all(item["matched"] for item in results),
    }


def run(command: list[str], cwd: Path) -> dict[str, object]:
    env = os.environ.copy()
    env["PYTHONPATH"] = "."
    completed = subprocess.run(command, cwd=cwd, env=env, capture_output=True, check=False)
    return {
        "command": command,
        "exit_code": completed.returncode,
        "stdout": completed.stdout,
        "stderr": completed.stderr,
        "stdout_sha256": sha256(completed.stdout),
        "stderr_sha256": sha256(completed.stderr),
    }


def replay_json(label: str, command: list[str], cwd: Path) -> dict[str, object]:
    first = run(command, cwd)
    second = run(command, cwd)
    if first["exit_code"] != 0 or second["exit_code"] != 0:
        raise RuntimeError(f"{label} replay failed")
    first_json = json.loads(first["stdout"])
    second_json = json.loads(second["stdout"])
    return {
        "label": label,
        "command": command,
        "runs": 2,
        "exit_codes": [first["exit_code"], second["exit_code"]],
        "stdout_sha256": [first["stdout_sha256"], second["stdout_sha256"]],
        "byte_identical": first["stdout"] == second["stdout"],
        "json_identical": first_json == second_json,
        "counts": first_json.get("counts"),
        "scientific_boundaries": first_json.get("scientific_boundaries"),
    }


def package_authentication() -> list[dict[str, object]]:
    expected = {
        SNAPSHOT / "terminal-report.md": "2febfbd791d7808dd7be3b3c79d1ac24065eda09",
        SNAPSHOT / "run-manifest.json": "9525b0f018bee6c0cafd6037e8d31bddacd3b013",
        SNAPSHOT / "cycle45_semantics_challenge.py": "59dc6390d0a75841cd20c73e3f28798530a27c0f",
        SAFETY / "terminal-report.md": "b108e5fbdeb56354dd0a02d1acab7036d9dba7d8",
        SAFETY / "run-manifest.json": "98b00fffd57d56270c8379655b104766a17dd50f",
        SAFETY / "schema-conformance-results.json": "608daba51580f4fba42078972f354044a70939c6",
        SAFETY / "schema_conformance_review.py": "4f05fb9e8896894acef6a8420acad1846651575d",
    }
    rows = []
    for path, expected_blob in expected.items():
        payload = path.read_bytes()
        actual_blob = git_blob(payload)
        rows.append({
            "path": str(path.relative_to(WORKSPACE)),
            "expected_git_blob": expected_blob,
            "actual_git_blob": actual_blob,
            "sha256": sha256(payload),
            "matched": actual_blob == expected_blob,
        })
    return rows


def main() -> None:
    tree = authenticate_tree()
    packages = package_authentication()
    if not tree["all_matched"] or not all(row["matched"] for row in packages):
        raise SystemExit("authentication failure")

    replays = [
        replay_json(
            "stored_cycle40_matrix",
            [sys.executable, "tests/fixtures/pna/cycle40_review_harness.py"],
            SNAPSHOT,
        ),
        replay_json(
            "cycle45_semantics_matrix",
            [sys.executable, "cycle45_semantics_challenge.py"],
            SNAPSHOT,
        ),
        replay_json(
            "cycle46_safety_matrix",
            [sys.executable, str(SAFETY / "schema_conformance_review.py")],
            SNAPSHOT,
        ),
    ]
    tests = [
        run([sys.executable, "-m", "unittest", "tests.test_pna_contract", "-v"], SNAPSHOT),
        run([sys.executable, "-m", "unittest", "tests.test_water_reference", "-v"], SNAPSHOT),
        run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py", "-v"], SNAPSHOT),
    ]
    receipt = {
        "schema_version": "project-om-cycle46-pr1-metrology-replay-v1",
        "cycle_id": "20260912T060617Z",
        "task_id": "phase1-contract-semantics-review-1/metrology_verification::reproducibility_reviewer",
        "team_id": "metrology_verification",
        "role": "reproducibility_reviewer",
        "execution_reference": "/root/c46_pr1_metrology",
        "exact_head": EXACT_HEAD,
        "exact_tree": EXACT_TREE,
        "tree_authentication": tree,
        "package_authentication": packages,
        "replays": replays,
        "tests": [
            {
                "command": item["command"],
                "exit_code": item["exit_code"],
                "stdout_sha256": item["stdout_sha256"],
                "stderr_sha256": item["stderr_sha256"],
            }
            for item in tests
        ],
        "all_replays_byte_identical": all(item["byte_identical"] for item in replays),
        "all_tests_passed": all(item["exit_code"] == 0 for item in tests),
        "scientific_boundaries": {
            "external_source_bodies": "EXPLICITLY_UNAVAILABLE_UNVERIFIED",
            "isotope_identity": "UNRESOLVED",
            "nuclide_balance": "NOT_EVALUATED",
            "minimum_electricity_kJ": None,
            "upstream_energy_kJ": None,
            "physical_execution": False,
            "security_certification": False,
        },
    }
    print(json.dumps(receipt, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
