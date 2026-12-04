#!/usr/bin/env python3
"""Bounded, detached reproducibility replay for Epistemology Council artifacts."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent
BASE = ROOT.parents[1]
LIT = BASE / "cycle34" / "epistemology_lit_c34"
THEORY = BASE / "cycle33" / "epistemology_theory_c33"
EXPERIMENT = BASE / "cycle33" / "epistemology_experimental_c33"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_inventory(folder: Path) -> dict:
    rows = []
    for line in (folder / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        expected, rel = line.split(maxsplit=1)
        rel = rel.lstrip(" *")
        actual = sha(folder / rel)
        rows.append({"path": rel, "expected_sha256": expected, "actual_sha256": actual, "match": expected == actual})
    return {"declared": len(rows), "matched": sum(row["match"] for row in rows), "mismatched": sum(not row["match"] for row in rows), "files": rows}


def replay(folder: Path, script: str, inputs: list[str], label: str) -> dict:
    runs = []
    for ordinal in (1, 2):
        with tempfile.TemporaryDirectory(prefix=f"om-{label}-{ordinal}-") as temp:
            work = Path(temp)
            for rel in inputs + [script]:
                target = work / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(folder / rel, target)
            env = os.environ.copy()
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            proc = subprocess.run(
                ["python", script],
                cwd=work,
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=False,
            )
            output_name = "validation_results.json"
            output = (work / output_name).read_bytes() if (work / output_name).exists() else proc.stdout
            runs.append({
                "ordinal": ordinal,
                "exit_code": proc.returncode,
                "stdout_sha256": hashlib.sha256(proc.stdout).hexdigest(),
                "stderr_sha256": hashlib.sha256(proc.stderr).hexdigest(),
                "result_sha256": hashlib.sha256(output).hexdigest(),
                "stdout_bytes": len(proc.stdout),
                "stderr_bytes": len(proc.stderr),
                "result_bytes": len(output),
                "parsed": json.loads(output) if output else None,
            })
            (ROOT / f"{label}_replay_run{ordinal}.stdout").write_bytes(proc.stdout)
            (ROOT / f"{label}_replay_run{ordinal}.stderr").write_bytes(proc.stderr)
            (ROOT / f"{label}_replay_run{ordinal}.json").write_bytes(output)
    return {
        "runs": runs,
        "stdout_byte_equal": (ROOT / f"{label}_replay_run1.stdout").read_bytes() == (ROOT / f"{label}_replay_run2.stdout").read_bytes(),
        "stderr_byte_equal": (ROOT / f"{label}_replay_run1.stderr").read_bytes() == (ROOT / f"{label}_replay_run2.stderr").read_bytes(),
        "result_byte_equal": (ROOT / f"{label}_replay_run1.json").read_bytes() == (ROOT / f"{label}_replay_run2.json").read_bytes(),
    }


def main() -> None:
    literature_replay = replay(
        LIT,
        "validate_literature.py",
        ["claim_source_ledger.json", "evidence_grade_contract.json", "fixtures/negative_mutations.json"],
        "literature",
    )
    theory_replay = replay(
        THEORY,
        "validate_contract.py",
        ["claim_state_contract.json", "source_claim_ledger.json", "fixtures/positive_cases.json", "fixtures/negative_cases.json"],
        "theory",
    )
    experimental_results = json.loads((EXPERIMENT / "results.json").read_text(encoding="utf-8"))
    experimental_validation = json.loads((EXPERIMENT / "validation_results.json").read_text(encoding="utf-8"))
    legacy = {}
    for rel in (
        "cycle5/epistemology_frontier_pi_retry.md",
        "cycle8/epistemology_compute_report.md",
        "cycle9/epistemology_skeptic_report.md",
    ):
        path = BASE / rel
        legacy[rel] = {"sha256": sha(path), "bytes": path.stat().st_size}

    result = {
        "schema_id": "OM-EPISTEMOLOGY-REPRODUCTION-v1",
        "run_id": "20260911T190342Z-epistemology-reproducibility",
        "status": "COMPLETED_WITH_SEMANTIC_GAPS",
        "inventories": {
            "cycle34_literature": verify_inventory(LIT),
            "cycle33_theory": verify_inventory(THEORY),
            "cycle33_experiment": verify_inventory(EXPERIMENT),
        },
        "literature_replay": literature_replay,
        "theory_replay": theory_replay,
        "experiment_recheck": {
            "run1_sha256": sha(EXPERIMENT / "results_run1.json"),
            "run2_sha256": sha(EXPERIMENT / "results_run2.json"),
            "byte_equal": (EXPERIMENT / "results_run1.json").read_bytes() == (EXPERIMENT / "results_run2.json").read_bytes(),
            "counts": experimental_results["counts"],
            "artifact_validation_counts": experimental_validation["counts"],
        },
        "legacy_context_digests": legacy,
        "scope": "Exact local bytes and deterministic software artifacts only; no scientific replication, source authentication, production integration or physical validation.",
    }
    output = json.dumps(result, indent=2, sort_keys=True) + "\n"
    (ROOT / "reproduction_results.json").write_text(output, encoding="utf-8")
    print(output, end="")


if __name__ == "__main__":
    main()
