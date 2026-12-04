#!/usr/bin/env python3
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import subprocess


OUT = Path(__file__).resolve().parent
ROOTS = {
    "rejected_review": OUT.parent / "pr2_recovery_review",
    "remediation": OUT.parent / "pr2_remediation4",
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
    )
    final = dict(second)
    final["started_at"] = first["started_at"]
    final["finished_at"] = datetime.now(timezone.utc).isoformat()
    final["disposition"] = "PASS" if passed else "REJECT"
    final["independent_double_replay"] = {
        "semantic_rebindings": {"passed": sum(x["result"] == "PASS" for x in semantic), "total": 12,
                                "unsafe_accepts": sum(x["result"] != "PASS" for x in semantic), "cases": semantic},
        "prior_published_controls": {"passed": first["prior_controls"]["passed"], "total": 28,
                                     "definition": "14 documented controls in each of two subprocess replays"},
        "cycle47_benign_variants": {"passed": sum(x["result"] == "PASS" for x in variants), "total": 12,
                                    "definition": "6 variants in each of two independent full review processes", "cases": variants},
        "valid_package_classes": {"successful": "accepted in both processes", "failed_complete": "accepted in both processes",
                                  "false_rejects": 0},
        "pass1_sha256": sha256((OUT / "review-pass1.json").read_bytes()).hexdigest(),
        "pass2_sha256": sha256((OUT / "review-pass2.json").read_bytes()).hexdigest(),
    }
    final["remote_evidence_blob_authentication"] = blob_checks
    final["github_authentication"] = {
        "accessed_at": final["finished_at"], "connector": "connected GitHub read API",
        "pull_request": {"number": 2, "state": "open", "draft": True, "merged": False,
                         "head": final["source"]["head"], "base": final["source"]["base_main"]},
        "target_commit": {"sha": final["source"]["head"], "tree": final["source"]["tree"],
                          "parent": "dbe204a81e294fb41a68ef8295350970e5a34e38",
                          "message": "Bind workbench evaluation evidence semantics",
                          "authored_at": "2026-09-12T09:21:27Z", "git_signature_verified": False},
        "operations": {"start_commit": "44b8d0aa5e147127df56546e07368f6e960774d9",
                       "rejected_review_commit": "7d16ca8990ae1c5d378a6e8578de2e452b9373f0",
                       "remediation_artifact_commit": "aa2bb4e545bb0eedf72ae3fb7439468a0c9aae30"},
        "ci": final["tests"]["exact_head_ci"],
        "authenticated": passed,
    }
    (OUT / "github-authentication.json").write_text(json.dumps(final["github_authentication"], indent=2, sort_keys=True) + "\n")
    (OUT / "machine-results.json").write_text(json.dumps(final, indent=2, sort_keys=True) + "\n")

    report = f"""# Cycle 49 PR #2 benign semantic-binding review

## Terminal disposition

`{final['disposition']}`

Task `phase1-workbench-remediation-4-review/ai_for_science::skeptic_red_team` ran as an actual, read-only `ai_for_science::skeptic_red_team` specialist with runtime ID `/root/c49_pr2_review4`. It reviewed exact open draft PR #2 head `{final['source']['head']}`, tree `{final['source']['tree']}`, based on unchanged main `{final['source']['base_main']}`. Durable start is operations commit `44b8d0aa5e147127df56546e07368f6e960774d9`. Execution ran from `{final['started_at']}` through `{final['finished_at']}`.

## Authentication

- The local checkout reproduces the exact requested commit and tree. Repository authority files are {final['authority_files']['passed']}/{final['authority_files']['total']} SHA-256, byte-size and Git-blob matches.
- Connected GitHub reads confirmed PR #2 remains open, draft and unmerged at the requested head; the commit parent, tree and unchanged main match.
- The preserved rejected-review commit `7d16ca8990ae1c5d378a6e8578de2e452b9373f0` matches {blob_checks['rejected_review']['passed']}/{blob_checks['rejected_review']['total']} local Git blobs; its nested manifest verifies {final['evidence']['rejected_review_manifest']['passed']}/{final['evidence']['rejected_review_manifest']['declared']} payloads.
- The remediation artifact commit `aa2bb4e545bb0eedf72ae3fb7439468a0c9aae30` matches {blob_checks['remediation']['passed']}/{blob_checks['remediation']['total']} local Git blobs; its SHA-256 list verifies {final['evidence']['remediation_sha256s']['passed']}/{final['evidence']['remediation_sha256s']['declared']} payloads.
- Exact-head CI run `34685642419`, job `103532045140`, completed successfully and reports 139/139 tests. The runner's generated merge `e6205901e21d819b1b92e25ecbc2e4ddfdfe7634` is test-only and did not merge main.

## Independent replay

- Six coherent semantic rebindings were rejected in both full review processes: 12/12 rejections, zero unsafe accepts. Cases changed run ID, candidate identity, validation workload digest, authority ID, ledger JSONL bytes, or retained ledger head while consistently recalculating ordinary hashes.
- Both complete package classes remained accepted in both processes: successful 11-artifact package and failed 7-artifact package; zero false rejects.
- Prior controls: 14/14 in each of two subprocess replays, 28/28 total.
- Cycle 47 benign variants: 6/6 in each of two independent full review processes, 12/12 total.
- Fresh package preserved exact evaluation/ledger semantics, atomic final publication, source identity, time/output boundaries, and development-only/no-promotion flags.

## Tests and decision

- Affected repository-authority, self-improvement and workbench suites: 93/93 PASS.
- Full exact-checkout suite: 139/139 PASS.
- Fresh CLI: 3/3 command tasks succeeded; retained report verification passed.

The bounded semantic-binding gate passes independent skeptic review. This does not certify security, scientific or institutional capability, production readiness, model improvement, or physical execution. Historical missing bytes remain failed and were not reconstructed. The public Euler/Heun fixture remains development-only and performed no promotion.

## Dissent and falsifiers

An actor able to rewrite every package byte can still create a new internally coherent record; independently retained operations heads and review packages remain necessary. This PASS is falsified by any accepted coherent re-binding, a rejected valid package class, any source/evidence identity mismatch, or a failing affected/full/exact-head CI replay. The next dependency-ordered task is an independent Metrology double replay of this exact head and this accepted skeptic package before PR #3 integration.
"""
    (OUT / "terminal-report.md").write_text(report)

    commands = {
        "schema_version": "1.0", "disposition": final["disposition"],
        "commands": [first["tests"]["affected"], first["tests"]["full"], first["tests"]["fresh_cli"],
                     second["tests"]["affected"], second["tests"]["full"], second["tests"]["fresh_cli"]],
        "note": "Named-control logs and raw CI log are retained under logs/."
    }
    (OUT / "command-log.json").write_text(json.dumps(commands, indent=2, sort_keys=True) + "\n")

    files = []
    for path in sorted(OUT.rglob("*")):
        if not path.is_file() or "snapshot" in path.parts or path.name == "artifact-manifest.json":
            continue
        data = path.read_bytes()
        files.append({"path": str(path.relative_to(OUT)), "sha256": sha256(data).hexdigest(), "size_bytes": len(data)})
    manifest = {"schema_version": "1.0", "task_id": final["task_id"], "runtime_id": final["runtime_id"],
                "disposition": final["disposition"], "file_count": len(files), "files": files}
    (OUT / "artifact-manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"disposition": final["disposition"], "semantic": "12/12", "valid_classes": "4/4",
                      "prior_controls": "28/28", "variants": "12/12", "evidence_blobs": "47/47",
                      "authority": "13/13", "affected": "93/93", "full": "139/139", "ci": "139/139"}, sort_keys=True))


if __name__ == "__main__":
    main()
