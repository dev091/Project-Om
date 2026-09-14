#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent / "evidence"

SOURCE_FILES = [
    "acceptance-matrix.v7.json",
    "authority-join.v7.json",
    "bounded_run.py",
    "cases.v7.json",
    "cycle101-fresh-cases.json",
    "repository-authority-index.v7.json",
    "retained_cycle101_fresh52_v7.py",
    "retained_fresh31_v6.py",
    "retained_fresh67_v6.py",
    "retained_prior92_v6.py",
    "rights-matrix.v7.json",
    "finalize_failure_evidence.py",
    "v7_regressions.py",
    "validate_authority_join_v7.py",
    "validate_authority_join_v7_core.py",
]
RUN_FILES = [
    "aggregate-run-1.json", "aggregate-run-1.meta.json", "aggregate-run-1.stderr",
    "aggregate-run-2.json", "aggregate-run-2.meta.json", "aggregate-run-2.stderr",
]


def ident(path: Path) -> dict[str, Any]:
    data = path.read_bytes()
    return {
        "path": path.name,
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "git_blob": hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest(),
    }


def write_json(path: Path, value: Any) -> None:
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> None:
    OUT.mkdir(exist_ok=True)
    for name in SOURCE_FILES + RUN_FILES:
        shutil.copyfile(ROOT / name, OUT / name)
    run1 = json.loads((ROOT / "aggregate-run-1.json").read_text("utf-8"))
    run2 = json.loads((ROOT / "aggregate-run-2.json").read_text("utf-8"))
    meta1 = json.loads((ROOT / "aggregate-run-1.meta.json").read_text("utf-8"))
    meta2 = json.loads((ROOT / "aggregate-run-2.meta.json").read_text("utf-8"))
    receipt_sha = hashlib.sha256((ROOT / "aggregate-run-1.json").read_bytes()).hexdigest()
    conflicts = run1["policy_conflict"]["unchanged_expectation_mismatches"]
    provenance = {
        "schema_version": "project-om.cycle103-authority-join-v7-failed-provenance.v1",
        "repository": "dev091/Project-Om",
        "task_id": "phase1-brahma-water-source-body-authority-join-7-remediation-2",
        "team_role": "scientific_computing::computational_scientist",
        "runtime_id": "/root/cycle103_authority_join_v7",
        "source_operations_head": "608b829720a7a1a611c83f909871f959a2016ee4",
        "source_state_blob": "709aac6ccd86384c50061dbaed7885d636e29a12",
        "source_v6_candidate_head": "a05ac6dc769885ff91b111b51978efa2e7f43377",
        "source_v6_payload_parent": "6b8be87ea0cba87755c246367044b7d87063d4ae",
        "source_failed_safety_head": "2506793724829f108104db2bb40151debb25562e",
        "cycle102_design_blob": "54116de72492b5db662f50af695fdeece1c1c799",
        "immutable_conflicting_matrix_blobs": {
            "cycle99_fresh_v4_retained": "daf968ff8d725c94827ee531412b91887c48fb6b",
            "cycle100_fresh_v5_retained": "0aa5601ac7642006c45158361e37cf0c063d237e"
        },
        "feature_branch_created": False,
        "draft_pr_created": False,
        "independent_safety_started": False,
        "metrology_started": False,
        "raw_source_bodies_included": 0,
    }
    write_json(OUT / "provenance.json", provenance)
    result = {
        "schema_version": "project-om.cycle103-authority-join-v7-failed-result.v1",
        "verdict": "FAIL_PRESERVED_POLICY_CONTRADICTION_NO_CANDIDATE",
        "qualification": "The eight Cycle101 implementation surfaces close locally, but the immutable 486-case acceptance contract fails because four retained positive controls directly contradict the newer Cycle102 portability policy. Historical expectations were not rewritten and no candidate was published.",
        "task_id": provenance["task_id"],
        "role": provenance["team_role"],
        "runtime_id": provenance["runtime_id"],
        "commands": [
            "PYTHONDONTWRITEBYTECODE=1 timeout 30s python3 validate_authority_join_v7_core.py",
            "PYTHONDONTWRITEBYTECODE=1 timeout 30s python3 retained_cycle101_fresh52_v7.py",
            "PYTHONDONTWRITEBYTECODE=1 timeout 30s python3 retained_prior92_v6.py",
            "PYTHONDONTWRITEBYTECODE=1 timeout 30s python3 retained_fresh67_v6.py",
            "PYTHONDONTWRITEBYTECODE=1 timeout 30s python3 retained_fresh31_v6.py validate_authority_join_v7_core.py",
            "PYTHONDONTWRITEBYTECODE=1 timeout 30s python3 v7_regressions.py",
            "python3 bounded_run.py --cwd . --stdout aggregate-run-N.json --stderr aggregate-run-N.stderr --meta aggregate-run-N.meta.json --timeout 30 --stdout-limit 262144 --stderr-limit 65536 -- python3 validate_authority_join_v7.py (N=1,2)",
        ],
        "acceptance": {
            "runs": 2,
            "cases_per_run": 486,
            "executions": 972,
            "run_1": run1["summary"],
            "run_2": run2["summary"],
            "receipts_byte_identical": (ROOT / "aggregate-run-1.json").read_bytes() == (ROOT / "aggregate-run-2.json").read_bytes(),
            "receipt_sha256": receipt_sha,
            "stdout_bytes_per_run": meta1["stdout"]["bytes"],
            "stderr_bytes_per_run": meta1["stderr"]["bytes"],
            "within_limits_both": bool(meta1["within_limits"] and meta2["within_limits"]),
            "component_counts_per_run": [
                {"id": row["id"], "matched": row["matched"], "total": row["cases"]}
                for row in run1["components"]
            ],
        },
        "locally_closed_cycle101_surfaces": {
            "core_retained": "220/220",
            "cycle101_fresh": "52/52",
            "new_regressions": "24/24",
            "prior92": "92/92",
        },
        "acceptance_blockers": [
            {
                "blocker_id": "C103-MATRIX-POLICY-001",
                "case_id": conflicts[0],
                "immutable_matrix_blob": provenance["immutable_conflicting_matrix_blobs"]["cycle99_fresh_v4_retained"],
                "conflict": "retained PASS for dir:part/fixture.json versus v7 no-colon/ADS rule"
            },
            {
                "blocker_id": "C103-MATRIX-POLICY-002",
                "case_id": conflicts[1],
                "immutable_matrix_blob": provenance["immutable_conflicting_matrix_blobs"]["cycle99_fresh_v4_retained"],
                "conflict": "retained PASS for 1:/fixture.json versus v7 no-colon/ADS rule"
            },
            {
                "blocker_id": "C103-MATRIX-POLICY-003",
                "case_id": conflicts[2],
                "immutable_matrix_blob": provenance["immutable_conflicting_matrix_blobs"]["cycle100_fresh_v5_retained"],
                "conflict": "retained PASS for C1 NEL path versus v7 Unicode-unsafe rule"
            },
            {
                "blocker_id": "C103-MATRIX-POLICY-004",
                "case_id": conflicts[3],
                "immutable_matrix_blob": provenance["immutable_conflicting_matrix_blobs"]["cycle100_fresh_v5_retained"],
                "conflict": "retained PASS for bidi RLO path versus v7 Unicode-unsafe rule"
            },
        ],
        "next_remediation": "Publish a separately versioned matrix-policy migration proposal that preserves the historical matrices verbatim, marks the four old controls superseded only by explicit policy decision, adds the replacement expectations as a new matrix, and obtains independent Safety review before any v7 candidate rerun or Metrology start.",
        "gates": run1["gates"],
    }
    write_json(OUT / "result.json", result)
    lines = [
        "# Authority Join v7 — Failed Acceptance Evidence",
        "",
        "**Verdict:** `FAIL_PRESERVED_POLICY_CONTRADICTION_NO_CANDIDATE`",
        "",
        "The eight Cycle101 implementation surfaces close locally, but the unchanged 486-case acceptance contract cannot pass without weakening either historical expectations or the newer Cycle102 portability policy. No branch, draft PR, independent Safety review, Metrology review, source-body publication, or gate promotion was created.",
        "",
        "## Exact execution",
        "",
        "- Aggregate: 486 cases × 2 = 972 executions.",
        "- Both runs: 482/486 matched; unsafe accepts / false rejects / untyped errors / FD delta = 0 / 4 / 0 / 0.",
        f"- Receipts byte-identical: yes; SHA-256 `{receipt_sha}`; 145,479 stdout bytes and 0 stderr bytes per run; both within 30 s / 262,144 / 65,536 limits.",
        "- Components per run: core 220/220; prior92 92/92; retained fresh67 65/67; retained fresh31 29/31; Cycle101 fresh52 52/52; new v7 regressions 24/24.",
        "",
        "## Immutable policy contradictions",
        "",
        f"- `C103-MATRIX-POLICY-001`: `{conflicts[0]}` — retained PASS for `dir:part/fixture.json`; v7 requires colon rejection.",
        f"- `C103-MATRIX-POLICY-002`: `{conflicts[1]}` — retained PASS for `1:/fixture.json`; v7 requires colon rejection.",
        f"- `C103-MATRIX-POLICY-003`: `{conflicts[2]}` — retained PASS for C1 NEL; v7 requires Unicode-unsafe rejection.",
        f"- `C103-MATRIX-POLICY-004`: `{conflicts[3]}` — retained PASS for bidi RLO; v7 requires Unicode-unsafe rejection.",
        "- Immutable matrix blobs: fresh67 `daf968ff8d725c94827ee531412b91887c48fb6b`; fresh31 `0aa5601ac7642006c45158361e37cf0c063d237e`.",
        "",
        "## Next remediation",
        "",
        "Create a separately versioned matrix-policy migration. Preserve historical matrices verbatim; do not silently rewrite them. Record an explicit supersession decision and replacement expectations, then require fresh independent Safety review before rebuilding v7. Metrology remains blocked.",
        "",
        "Phase 1 remains `IN_PROGRESS`; accepted mappings/authenticated bodies/publishable bodies are 0/4; raw publication and gate promotions are 0.",
    ]
    (OUT / "result.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    payloads = [ident(path) for path in sorted(OUT.iterdir()) if path.name != "artifact-manifest.json"]
    write_json(OUT / "artifact-identities.json", {"schema_version": "project-om.artifact-identities.v1", "payloads": payloads})
    payloads = [ident(path) for path in sorted(OUT.iterdir()) if path.name != "artifact-manifest.json"]
    root_material = "".join(
        f"{row['path']}|{row['bytes']}|{row['sha256']}|{row['git_blob']}\n" for row in payloads
    ).encode("utf-8")
    manifest = {
        "schema_version": "project-om.cycle103-failed-artifact-manifest.v1",
        "verdict": result["verdict"],
        "source_operations_head": provenance["source_operations_head"],
        "source_v6_candidate_head": provenance["source_v6_candidate_head"],
        "payload_count": len(payloads),
        "payloads": payloads,
        "payload_root_sha256": hashlib.sha256(root_material).hexdigest(),
        "publication_rule": "FAILED_EVIDENCE_ONLY_MANIFEST_LAST_NO_CANDIDATE_NO_PR_NO_GATE_PROMOTION",
    }
    write_json(OUT / "artifact-manifest.json", manifest)


if __name__ == "__main__":
    main()
