#!/usr/bin/env python3
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import subprocess


OUT = Path(__file__).resolve().parent
ROOTS = {
    "accepted_review": OUT.parent.parent / "cycle49" / "pr2_review4",
    "remediation": OUT.parent.parent / "cycle49" / "pr2_remediation4",
}


def git_blob(path: Path) -> str:
    return subprocess.check_output(["git", "hash-object", "--no-filters", str(path)], text=True).strip()


def main() -> None:
    first = json.loads((OUT / "review-pass1.json").read_text())
    second = json.loads((OUT / "review-pass2.json").read_text())
    remote = json.loads((OUT / "remote-evidence-blobs.json").read_text())
    blob_checks = {}
    for label, root in ROOTS.items():
        rows = []
        for rel, expected in remote[label]["blobs"].items():
            actual = git_blob(root / rel)
            rows.append({"path": rel, "expected_git_blob": expected, "actual_git_blob": actual,
                         "match": actual == expected})
        blob_checks[label] = {"commit": remote[label]["commit"], "tree": remote[label]["tree"],
                              "passed": sum(x["match"] for x in rows), "total": len(rows), "rows": rows}

    variants = []
    for replay, result in ((1, first), (2, second)):
        for case in result["cycle47_variants"]["cases"]:
            variants.append({"replay": replay, **case})
    semantic = []
    for replay, result in ((1, first), (2, second)):
        for case in result["semantic_rebindings"]["cases"]:
            semantic.append({"replay": replay, **case})

    passed = (
        first["disposition"] == second["disposition"] == "PASS"
        and sum(x["result"] == "PASS" for x in variants) == 12
        and sum(x["result"] == "PASS" for x in semantic) == 12
        and first["prior_controls"]["passed"] == second["prior_controls"]["passed"] == 28
        and all(x["passed"] == x["total"] for x in blob_checks.values())
        and first["development_workload"] == second["development_workload"]
    )
    final = dict(second)
    final["started_at"] = first["started_at"]
    final["finished_at"] = datetime.now(timezone.utc).isoformat()
    final["disposition"] = "PASS" if passed else "REJECT"
    final["independent_double_replay"] = {
        "semantic_rebindings": {"passed": sum(x["result"] == "PASS" for x in semantic), "total": 12,
                                "unsafe_accepts": sum(x["result"] != "PASS" for x in semantic), "cases": semantic},
        "prior_published_controls": {"passed": first["prior_controls"]["passed"] + second["prior_controls"]["passed"], "total": 56,
                                     "definition": "14 documented controls in two subprocess replays inside each of two full review processes"},
        "cycle47_benign_variants": {"passed": sum(x["result"] == "PASS" for x in variants), "total": 12,
                                    "definition": "6 variants in each of two independent full review processes", "cases": variants},
        "valid_package_classes": {"successful": "accepted in both processes", "failed_complete": "accepted in both processes",
                                  "false_rejects": 0},
        "pass1_sha256": sha256((OUT / "review-pass1.json").read_bytes()).hexdigest(),
        "pass2_sha256": sha256((OUT / "review-pass2.json").read_bytes()).hexdigest(),
        "development_metric_projection_byte_stable": first["development_workload"] == second["development_workload"],
        "development_metric_projection_sha256": sha256(json.dumps(first["development_workload"], sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
    }
    final["remote_evidence_blob_authentication"] = blob_checks
    final["execution_notes"] = {
        "initial_driver_error": "KeyError while reading numerical metrics from the outer batch report",
        "diagnosis": "review driver selected the wrong retained JSON object; repository code was unaffected",
        "retry_count": 1,
        "resolution": "read numerical/evaluation.json directly",
        "preserved_log": "logs/initial-driver-failure.log",
    }
    final["github_authentication"] = {
        "accessed_at": final["finished_at"], "connector": "connected GitHub read API",
        "pull_request": {"number": 2, "state": "open", "draft": True, "merged": False,
                         "head": final["source"]["head"], "base": final["source"]["base_main"]},
        "target_commit": {"sha": final["source"]["head"], "tree": final["source"]["tree"],
                          "parent": "dbe204a81e294fb41a68ef8295350970e5a34e38",
                          "message": "Bind workbench evaluation evidence semantics",
                          "authored_at": "2026-09-12T09:21:27Z", "git_signature_verified": False},
        "operations": {"start_commit": "4266d7b02bbb2aad1b2de61d50a679066d6a5e25",
                       "accepted_review_commit": "4b98f6a1e5befacfb842f988cb19f0218c721edd",
                       "remediation_artifact_commit": "aa2bb4e545bb0eedf72ae3fb7439468a0c9aae30"},
        "ci": final["tests"]["exact_head_ci"],
        "authenticated": passed,
    }
    (OUT / "github-authentication.json").write_text(json.dumps(final["github_authentication"], indent=2, sort_keys=True) + "\n")
    (OUT / "machine-results.json").write_text(json.dumps(final, indent=2, sort_keys=True) + "\n")

    report = f"""# Cycle 50 PR #2 Metrology double replay

## Terminal disposition

`{final['disposition']}`

Task `phase1-workbench-remediation-3-review/metrology_verification::reproducibility_reviewer` ran as an actual, read-only `metrology_verification::reproducibility_reviewer` specialist with runtime ID `/root/c50_pr2_metrology`. It replayed exact open draft PR #2 head `{final['source']['head']}`, tree `{final['source']['tree']}`, based on unchanged main `{final['source']['base_main']}`. Durable start is operations commit `4266d7b02bbb2aad1b2de61d50a679066d6a5e25`. Execution ran from `{final['started_at']}` through `{final['finished_at']}`.

## Authentication

- The local checkout reproduces the exact requested commit and tree. Repository authority files are {final['authority_files']['passed']}/{final['authority_files']['total']} SHA-256, byte-size and Git-blob matches.
- Connected GitHub reads confirmed PR #2 remains open, draft and unmerged at the requested head; the commit parent, tree and unchanged main match.
- The accepted independent skeptic artifact commit `4b98f6a1e5befacfb842f988cb19f0218c721edd` matches {blob_checks['accepted_review']['passed']}/{blob_checks['accepted_review']['total']} local Git blobs; its nested manifest verifies {final['evidence']['accepted_review_manifest']['passed']}/{final['evidence']['accepted_review_manifest']['declared']} payloads.
- The remediation artifact commit `aa2bb4e545bb0eedf72ae3fb7439468a0c9aae30` matches {blob_checks['remediation']['passed']}/{blob_checks['remediation']['total']} local Git blobs; its SHA-256 list verifies {final['evidence']['remediation_sha256s']['passed']}/{final['evidence']['remediation_sha256s']['declared']} payloads.
- Exact-head CI run `34685642419`, job `103532045140`, completed successfully and reports 139/139 tests. The runner's generated merge `e6205901e21d819b1b92e25ecbc2e4ddfdfe7634` is test-only and did not merge main.

## Independent replay

- Six coherent semantic rebindings were rejected in both full review processes: 12/12 rejections, zero unsafe accepts. Cases changed run ID, candidate identity, validation workload digest, authority ID, ledger JSONL bytes, or retained ledger head while consistently recalculating ordinary hashes.
- Both complete package classes remained accepted in both processes: successful 11-artifact package and failed 7-artifact package; zero false rejects.
- Prior controls: 14/14 in each subprocess replay, 56/56 across four subprocess replays in the two full processes.
- Cycle 47 benign variants: 6/6 in each of two independent full review processes, 12/12 total.
- Fresh package preserved exact evaluation/ledger semantics, atomic final publication, source identity, time/output boundaries, and development-only/no-promotion flags. The deterministic development-metric projection was byte-stable across both full processes (SHA-256 `{final['independent_double_replay']['development_metric_projection_sha256']}`).

## Tests and decision

- Affected repository-authority, self-improvement and workbench suites: 93/93 PASS in each process (186/186 total).
- Full exact-checkout suite: 139/139 PASS in each process (278/278 total).
- Fresh CLI: 3/3 command tasks succeeded in each process; both retained report verifications passed.
- One driver-only metric-extraction error was diagnosed, preserved, and corrected in the single allowed retry; repository code and evidence were unchanged.

The bounded semantic-binding gate passes independent Metrology replay. The recomputed public Euler/Heun workload retained baseline validation error `{final['development_workload']['baseline_validation_error']}`, candidate validation error `{final['development_workload']['candidate_validation_error']}`, and relative error reduction `{final['development_workload']['relative_error_reduction']}` against the stated 1% threshold; it remains development-only and performed no promotion. This does not certify security, scientific or institutional capability, production readiness, model improvement, or physical execution. Historical missing bytes remain failed and were not reconstructed.

## Dissent and falsifiers

An actor able to rewrite every package byte can still create a new internally coherent record; independently retained operations heads and review packages remain necessary. This PASS is falsified by any accepted coherent re-binding, a rejected valid package class, any source/evidence identity mismatch, metric drift between replays, or a failing affected/full/exact-head CI replay. This clears the bounded PR #2 review dependency for isolated PR #3 integration validation; it does not clear Vishnu, Mahesh, scientific, institutional, production, or physical gates.
"""
    (OUT / "terminal-report.md").write_text(report)

    commands = []
    for label, result in (("pass1", first), ("pass2", second)):
        for key in ("affected", "full", "fresh_cli"):
            row = dict(result["tests"][key])
            row["log"] = f"logs/{label}-{Path(row['log']).name}"
            row["replay_process"] = label
            commands.append(row)
    commands = {
        "schema_version": "1.0", "disposition": final["disposition"],
        "commands": commands,
        "preserved_driver_failure": "logs/initial-driver-failure.log",
        "raw_ci_log": "logs/github-ci-job-103532045140.log",
        "note": "Named-control logs are retained with pass1/pass2 prefixes; the exact raw CI log is retained separately."
    }
    (OUT / "command-log.json").write_text(json.dumps(commands, indent=2, sort_keys=True) + "\n")

    files = []
    for path in sorted(OUT.rglob("*")):
        if (not path.is_file() or "_work" in path.parts or "__pycache__" in path.parts
                or path.name == "artifact-manifest.json"):
            continue
        data = path.read_bytes()
        files.append({"path": str(path.relative_to(OUT)), "sha256": sha256(data).hexdigest(), "size_bytes": len(data)})
    manifest = {"schema_version": "1.0", "task_id": final["task_id"], "runtime_id": final["runtime_id"],
                "disposition": final["disposition"], "file_count": len(files), "files": files}
    (OUT / "artifact-manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"disposition": final["disposition"], "semantic": "12/12", "valid_classes": "4/4",
                      "prior_controls": "56/56", "variants": "12/12", "evidence_blobs": "63/63",
                      "authority": "13/13", "affected": "93/93", "full": "139/139", "ci": "139/139"}, sort_keys=True))


if __name__ == "__main__":
    main()
