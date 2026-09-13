#!/usr/bin/env python3
"""Run one bounded PR29 reproducibility replay in an isolated exact-tree clone."""

from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import time


EXPECTED_TREE = "a04dfcd2a47b10b0bd5d232f5a9bb644859fb906"
EXPECTED_PARENT = "88f0617d4c6bed4fe08c279a6e823f4cc19a480c"
REMOTE_HEAD = "ad4f55ca571ffc5f08d68ed647dc33a57a35d058"
EXPECTED_ORIGIN = "https://github.com/dev091/Project-Om.git"
VENV_PYTHON = Path(
    "/workspace/scratch/54c3adaf339c/cycle65/"
    "external_anchor_remediation/.venv/bin/python"
)
DEFAULT_PYTHON = Path(
    "/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python"
)


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds").replace(
        "+00:00", "Z"
    )


def run(name: str, command: list[str], cwd: Path, output: Path) -> dict[str, object]:
    started = utc_now()
    before = time.monotonic()
    completed = subprocess.run(
        command,
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        env={**os.environ, "PYTHONHASHSEED": "0"},
        check=False,
    )
    raw = completed.stdout
    output.write_bytes(raw)
    return {
        "name": name,
        "command": command,
        "started_at": started,
        "finished_at": utc_now(),
        "seconds": round(time.monotonic() - before, 6),
        "exit": completed.returncode,
        "output_path": output.name,
        "output_bytes": len(raw),
        "output_sha256": sha256(raw).hexdigest(),
    }


def git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["/usr/bin/git", "-C", os.fspath(repo), *args],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


def main(repo: Path, output: Path, harnesses: Path) -> int:
    output.mkdir(parents=True, exist_ok=False)
    started = utc_now()
    target = {
        "local_commit": git(repo, "rev-parse", "HEAD"),
        "tree": git(repo, "rev-parse", "HEAD^{tree}"),
        "parents": git(repo, "show", "-s", "--format=%P", "HEAD").split(),
        "origin": git(repo, "remote", "get-url", "origin"),
        "tracked_status_before": git(repo, "status", "--short", "--untracked-files=no"),
    }
    if target["tree"] != EXPECTED_TREE:
        raise SystemExit("wrong tree")
    if target["parents"] != [EXPECTED_PARENT]:
        raise SystemExit("wrong parent")
    if target["origin"] != EXPECTED_ORIGIN:
        raise SystemExit("wrong origin")
    if target["tracked_status_before"]:
        raise SystemExit("tracked tree dirty before replay")

    receipts: list[dict[str, object]] = []
    receipts.append(run(
        "negative_default_environment_dependency_probe",
        [os.fspath(DEFAULT_PYTHON), "-c", "import fastapi"],
        repo,
        output / "negative-default-environment.log",
    ))
    receipts.append(run(
        "retained_matrix",
        [
            os.fspath(VENV_PYTHON),
            os.fspath(harnesses / "run_retained_conformance.py"),
            os.fspath(repo),
            REMOTE_HEAD,
            os.fspath(harnesses / "retained_conformance.py"),
            os.fspath(output / "retained.json"),
        ],
        repo,
        output / "retained.log",
    ))
    receipts.append(run(
        "fresh_process_lifecycle_matrix",
        [
            os.fspath(VENV_PYTHON),
            os.fspath(harnesses / "fresh_process_lifecycle.py"),
            os.fspath(repo),
            os.fspath(output / "fresh.json"),
        ],
        repo,
        output / "fresh.log",
    ))

    suites = {
        "focused": ["-m", "unittest", "-v", "tests.test_brahma_remote_binding_controller"],
        "affected": [
            "-m", "unittest", "-v",
            "tests.test_brahma_remote_binding_controller",
            "tests.test_brahma_safe_water_contract",
        ],
        "full": ["-m", "unittest", "discover", "-s", "tests", "-v"],
        "startup": ["-m", "unittest", "-v", "tests.test_council_startup"],
        "safe_water": ["-m", "unittest", "-v", "tests.test_brahma_safe_water_contract"],
        "water_reference": ["-m", "unittest", "-v", "tests.test_water_reference"],
    }
    for name, args in suites.items():
        receipts.append(run(
            name,
            [os.fspath(VENV_PYTHON), *args],
            repo,
            output / f"{name}.log",
        ))

    for suffix in ("a", "b"):
        receipts.append(run(
            f"water_output_{suffix}",
            [os.fspath(VENV_PYTHON), "-m", "src.simulation.water_reference"],
            repo,
            output / f"water-{suffix}.json",
        ))

    tracked_after = git(repo, "status", "--short", "--untracked-files=no")
    water_hashes = []
    for suffix in ("a", "b"):
        raw = (output / f"water-{suffix}.json").read_bytes()
        water_hashes.append({
            "path": f"water-{suffix}.json",
            "bytes": len(raw),
            "sha256": sha256(raw).hexdigest(),
            "reference_equal": raw == (
                repo / "research/cycles/2026-09-10-water-reference-output.json"
            ).read_bytes(),
        })
    matrix = {
        name: json.loads((output / f"{name}.json").read_text())
        for name in ("retained", "fresh")
    }
    finished = utc_now()
    expected_successes = [r for r in receipts if r["name"] != "negative_default_environment_dependency_probe"]
    pass_bounded = (
        receipts[0]["exit"] != 0
        and all(r["exit"] == 0 for r in expected_successes)
        and not tracked_after
        and all(w["reference_equal"] for w in water_hashes)
        and water_hashes[0]["sha256"] == water_hashes[1]["sha256"]
        and matrix["retained"]["classification"] == {
            "false_rejects": 0,
            "invalid_cases": 32,
            "rejected": 32,
            "unsafe_accepts": 0,
            "valid_controls": 3,
            "valid_controls_accepted": 3,
        }
        and matrix["fresh"]["classification"] == {
            "false_rejects": 0,
            "invalid_cases": 17,
            "rejected": 17,
            "unsafe_accepts": 0,
            "valid_controls": 9,
            "valid_controls_accepted": 9,
        }
    )
    receipt = {
        "schema_version": "project-om.cycle69-pr29-metrology-replay.v1",
        "started_at": started,
        "finished_at": finished,
        "target": target,
        "tracked_status_after": tracked_after,
        "commands": receipts,
        "retained_classification": matrix["retained"]["classification"],
        "fresh_classification": matrix["fresh"]["classification"],
        "source_body_limit": matrix["fresh"]["source_body_limit"],
        "external_service_instantiated": False,
        "water_outputs": water_hashes,
        "decision": "PASS_BOUNDED" if pass_bounded else "REJECT",
    }
    (output / "replay-receipt.json").write_text(
        json.dumps(receipt, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return 0 if pass_bounded else 1


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("usage: run_replay.py REPO OUTPUT HARNESS_DIR")
    raise SystemExit(main(
        Path(sys.argv[1]).resolve(),
        Path(sys.argv[2]).resolve(),
        Path(sys.argv[3]).resolve(),
    ))
