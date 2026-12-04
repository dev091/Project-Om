#!/usr/bin/env python3
"""Replay immutable Cycle 32 Safety/Governance harness inputs in an isolated directory."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PROJECT = ROOT / "Project-Om"
PREV = ROOT / "cycle32"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(cmd: list[str], stdout_path: Path, stderr_path: Path) -> int:
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    result = subprocess.run(cmd, cwd=ROOT, env=env, text=True, capture_output=True)
    stdout_path.write_text(result.stdout)
    stderr_path.write_text(result.stderr)
    return result.returncode


def main() -> int:
    exp_script = HERE / "experimental_run_experiments.py"
    exp_manifest = HERE / "experimental_manifest.json"
    skeptic_script = HERE / "skeptic_harness.py"
    skeptic_manifest = HERE / "skeptic_manifest.json"

    # The experimental harness writes fixed output names next to itself.
    exp_runs = []
    for number in (1, 2):
        code = run(
            [sys.executable, str(exp_script)],
            HERE / f"experimental_stdout_run{number}.log",
            HERE / f"experimental_stderr_run{number}.log",
        )
        result = HERE / "results.json"
        runtime = HERE / "runtime_measurement.json"
        copied_result = HERE / f"experimental_results_run{number}.json"
        copied_runtime = HERE / f"experimental_runtime_run{number}.json"
        copied_result.write_bytes(result.read_bytes())
        copied_runtime.write_bytes(runtime.read_bytes())
        exp_runs.append({"run": number, "exit_code": code, "result_sha256": sha(copied_result), "runtime_sha256": sha(copied_runtime)})

    skeptic_runs = []
    for number in (1, 2):
        out = HERE / f"skeptic_results_run{number}.json"
        err = HERE / f"skeptic_stderr_run{number}.log"
        code = run(
            [sys.executable, str(skeptic_script), "--project-root", str(PROJECT), "--manifest", str(skeptic_manifest)],
            out,
            err,
        )
        skeptic_runs.append({"run": number, "exit_code": code, "result_sha256": sha(out), "stderr_sha256": sha(err)})

    exp_replay = json.loads((HERE / "experimental_results_run1.json").read_text())
    exp_prev = json.loads((PREV / "safety_experimental_c32" / "results_run1.json").read_text())
    sk_replay = json.loads((HERE / "skeptic_results_run1.json").read_text())
    sk_prev = json.loads((PREV / "safety_skeptic_c32" / "adversarial_results_run1.json").read_text())

    result = {
        "schema_version": "1.0.0",
        "identity": {
            "team_id": "safety_ethics_governance",
            "role": "reproducibility_reviewer",
            "task_id": "phase1-initial/safety_ethics_governance::reproducibility_reviewer",
            "run_id": "20260911T170223Z-safety-reproducibility",
            "access_date": "2026-09-11",
        },
        "project_revision": {
            "main": "9a6265a503dcaf2e56298927355859e9e8aa6b9c",
            "pr_head": "7ff36f13825f40adbd424b4e1eaa691b32e1b982",
            "locally_authenticated": False,
        },
        "replays": {
            "experimental": {
                "runs": exp_runs,
                "run1_run2_byte_identical": (HERE / "experimental_results_run1.json").read_bytes() == (HERE / "experimental_results_run2.json").read_bytes(),
                "predecessor_replay_byte_identical": (PREV / "safety_experimental_c32" / "results_run1.json").read_bytes() == (HERE / "experimental_results_run1.json").read_bytes(),
                "predecessor_semantic_sha256": exp_prev["semantic_sha256"],
                "replay_semantic_sha256": exp_replay["semantic_sha256"],
                "semantic_identical": exp_prev["semantic_sha256"] == exp_replay["semantic_sha256"],
                "counts": exp_replay["counts"],
            },
            "skeptic": {
                "runs": skeptic_runs,
                "run1_run2_byte_identical": (HERE / "skeptic_results_run1.json").read_bytes() == (HERE / "skeptic_results_run2.json").read_bytes(),
                "predecessor_replay_byte_identical": (PREV / "safety_skeptic_c32" / "adversarial_results_run1.json").read_bytes() == (HERE / "skeptic_results_run1.json").read_bytes(),
                "predecessor_semantic_sha256": sk_prev["semantic_sha256"],
                "replay_semantic_sha256": sk_replay["semantic_sha256"],
                "semantic_identical": sk_prev["semantic_sha256"] == sk_replay["semantic_sha256"],
                "counts": sk_replay["counts"],
            },
        },
        "denominators": {
            "experimental_manifest": {"total": 28, "detached_candidate": 21, "current_api": 7, "unsafe_accepts": 5},
            "skeptic_manifest": {"total": 24, "expected_reject": 20, "unsafe_accepts": 19},
            "pooled": False,
            "reason": "Different manifests and oracles; results are reported separately.",
        },
        "boundaries": {
            "full_repository_gate_rerun": False,
            "physical_actions": 0,
            "hil_actions": 0,
            "device_or_sample_actions": 0,
            "external_mutations": 0,
            "actual_energy_j": None,
            "upstream_energy_j": None,
        },
    }
    (HERE / "reproduction_results.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"experimental": result["replays"]["experimental"], "skeptic": result["replays"]["skeptic"]}, sort_keys=True))
    return 0 if all(r["exit_code"] == 0 for group in (exp_runs, skeptic_runs) for r in group) else 1


if __name__ == "__main__":
    raise SystemExit(main())
