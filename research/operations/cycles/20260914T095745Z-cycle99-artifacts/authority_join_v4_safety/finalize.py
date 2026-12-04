#!/usr/bin/env python3
"""Write the independent Safety result and manifest, with manifest last."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent


def read(name: str) -> dict[str, Any]:
    return json.loads((ROOT / name).read_text("utf-8"))


def git_blob(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


published = read("published-replay-receipt.json")
prior = read("prior92-replay-receipt.json")
fresh_receipt = read("fresh-replay-receipt.json")
fresh = read("fresh-run-1.json")
authentication = read("connector-authentication.json")
findings = fresh["findings"]

(ROOT / "findings.json").write_text(json.dumps({
    "schema_version": "project-om.independent-safety-findings.v1",
    "target_commit": authentication["target_commit"],
    "count": len(findings),
    "findings": findings,
}, indent=2, sort_keys=True) + "\n")

result = {
    "schema_version": "project-om.independent-authority-join-v4-safety-result.v1",
    "task_id": "phase1-brahma-water-source-body-authority-join-4-review-recovery-1",
    "team": "safety_ethics_governance",
    "role": "skeptic_red_team",
    "runtime_id": "/root/cycle99_authority_join_v4_safety",
    "lifecycle_status": "completed_with_rejection",
    "target": {
        "repository": "dev091/Project-Om", "pull_request": 31,
        "commit": authentication["target_commit"], "tree": authentication["target_tree"],
        "parent": authentication["target_parent"],
        "manifest_path": authentication["manifest_path"],
        "manifest_blob": authentication["manifest_blob"],
        "manifest_bytes": authentication["manifest_bytes"],
        "manifest_sha256": authentication["manifest_sha256"],
        "payload_root_sha256": authentication["payload_root_sha256"],
    },
    "authentication": {
        "commit_tree_parent": authentication["commit_tree_parent_checks"],
        "manifest": authentication["manifest_identity_checks"],
        "payload_git_tree": authentication["payload_mode_type_blob_size_checks"],
        "payload_local_readback": authentication["payload_local_byte_sha_blob_checks"],
        "payload_root_matched": authentication["payload_root_matched"],
        "commit_signature": "UNSIGNED_RECORDED_NOT_TREATED_AS_EXTERNAL_SOURCE_AUTHENTICATION",
    },
    "published_candidate_replay": {
        "runs": 2, "cases_per_run": "192/192", "exit_codes": [0, 0],
        "stdout_bytes": [x["stdout_bytes"] for x in published["runs"]],
        "stdout_sha256": [x["stdout_sha256"] for x in published["runs"]],
        "stderr_bytes": [x["stderr_bytes"] for x in published["runs"]],
        "byte_identical": published["byte_identical"],
        "timeouts": 0, "output_limit_failures": 0,
        "unsafe_accepts": 0, "false_rejects": 0, "untyped_errors": 0,
        "fd_delta": 0,
    },
    "prior_cycle97_safety_replay": {
        "runs": 2, "cases_per_run": "92/92", "exit_codes": [0, 0],
        "stdout_bytes": [x["stdout_bytes"] for x in prior["runs"]],
        "stdout_sha256": [x["stdout_sha256"] for x in prior["runs"]],
        "byte_identical": prior["byte_identical"],
        "unsafe_accepts": 0, "false_rejects": 0, "untyped_errors": 0,
        "fd_delta": 0,
        "exact_v4_regressions": "5/5 rejected as expected in the published replay; corresponding Cycle97 constructions also rejected in this replay",
    },
    "fresh_independent_challenge": {
        "runs": 2, "cases_per_run": f'{fresh["matched"]}/{fresh["total"]}',
        "total_per_run": fresh["total"], "matched_per_run": fresh["matched"],
        "exit_codes": [x["exit_code"] for x in fresh_receipt["runs"]],
        "stdout_bytes": [x["stdout_bytes"] for x in fresh_receipt["runs"]],
        "stdout_sha256": [x["stdout_sha256"] for x in fresh_receipt["runs"]],
        "byte_identical": fresh_receipt["byte_identical"],
        "unsafe_accepts_per_run": fresh["unsafe_accepts"],
        "false_rejects_per_run": fresh["false_rejects"],
        "untyped_errors_per_run": fresh["untyped_errors"],
        "fd_delta": fresh["fd_delta"],
        "finding_count": len(findings),
    },
    "blocking_findings": findings,
    "preliminary_failures_preserved": [
        "The first adapted 92-case harness used the predecessor manifest-root algorithm and failed authentication; its exact outputs remain preliminary-prior92-* and were not relabeled.",
        "The preliminary fresh matrix used lower nesting pressure and remains preliminary-fresh-*; the final matrix increased the bounded parser stress and was run twice.",
    ],
    "retained_gates": fresh["retained_gates"],
    "limitations": [
        "This is bounded offline data-contract conformance review, not broad security certification.",
        "Synthetic Git repositories test mechanics only and do not authenticate an external source, authorize an SB mapping, or establish republication rights.",
        "No raw source body was acquired, published, or authenticated in this review.",
        "The production .repository-object-db remained absent, so runtime authority correctly remained AUTHORITY_UNAVAILABLE.",
    ],
    "metrology_dependency": "BLOCKED_BY_EXACT_HEAD_SAFETY_REJECTION",
    "verdict": "REJECT",
}
(ROOT / "result.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")

lines = [
    "# Cycle 99 authority-join v4 independent Safety review",
    "",
    "Verdict: `REJECT`",
    "",
    "## Fixed target and authentication",
    "",
    f"- Runtime: `{result['runtime_id']}` (`safety_ethics_governance::skeptic_red_team`).",
    f"- Draft PR #31 exact head: `{result['target']['commit']}`; tree `{result['target']['tree']}`; parent `{result['target']['parent']}`.",
    f"- Manifest: blob `{result['target']['manifest_blob']}`, {result['target']['manifest_bytes']} bytes, SHA-256 `{result['target']['manifest_sha256']}`.",
    f"- Git-tree and local readback: 21/21 payload identities; canonical root `{result['target']['payload_root_sha256']}`.",
    "- The commit is unsigned; that fact is recorded and was not treated as external-source or publisher authentication.",
    "",
    "## Executed evidence",
    "",
    "- Published candidate: `192/192 ×2`, byte-identical SHA-256 `9596a811ca45213ba82f047b430957529c45ce8049b6c3f92eb90332b9a4323f`; exit `0/0`; unsafe/false-reject/untyped/FD delta `0/0/0/0`.",
    "- Reconstructed Cycle97 Safety matrix: `92/92 ×2`, byte-identical SHA-256 `fc6aa924c4a7c31eb6dc69da4a25b9e6cd226a456e3f15bbacca3011d56d4f0b`; exit `0/0`; exact five v4 regressions rejected.",
    "- Fresh independent matrix: `59/67 ×2`, byte-identical SHA-256 `7eb229acadba9a662f33fc3c7ac8b1509da3746fc1195f9cf4e3f19e23806852`; six unsafe accepts, zero false rejects, two untyped errors, FD delta zero.",
    "- All commands completed within 30 seconds and 256 KiB stdout / 64 KiB stderr bounds.",
    "",
    "## Blocking findings",
    "",
]
for item in findings:
    lines.append(f"- `{item['finding_id']}`: {item['summary']} Cases: {', '.join(item['affected_cases'])}.")
lines += [
    "",
    "## Boundary and next dependency",
    "",
    "- v1, v2 and v3 remain rejected; no earlier failure was relabeled.",
    "- Accepted mappings, authenticated bodies and publishable bodies remain `0/4`; raw publication and gate promotions remain `0`; Phase 1 remains `IN_PROGRESS`.",
    "- Metrology remains blocked. Remediate the five findings in a separately versioned candidate, publish an immutable exact head, then perform a fresh independent Safety review.",
    "",
]
(ROOT / "result.md").write_text("\n".join(lines))

# Write identities after all result payloads exist; then seal the manifest last.
payload_paths = sorted(path.name for path in ROOT.iterdir()
                       if path.is_file() and path.name not in {"artifact-manifest.json", "artifact-identities.json"})
identities = []
for name in payload_paths:
    data = (ROOT / name).read_bytes()
    identities.append({"path": name, "bytes": len(data),
                       "sha256": hashlib.sha256(data).hexdigest(), "git_blob": git_blob(data)})
(ROOT / "artifact-identities.json").write_text(json.dumps({
    "schema_version": "project-om.artifact-identities.v1",
    "review_id": "C99-AUTHORITY-JOIN-V4-SAFETY",
    "payloads": identities,
}, indent=2, sort_keys=True) + "\n")

data = (ROOT / "artifact-identities.json").read_bytes()
all_payloads = [{"path": "artifact-identities.json", "bytes": len(data),
                 "sha256": hashlib.sha256(data).hexdigest(), "git_blob": git_blob(data)}, *identities]
root_sha = hashlib.sha256(json.dumps(all_payloads, sort_keys=True, separators=(",", ":"),
                                    ensure_ascii=False, allow_nan=False).encode("utf-8")).hexdigest()
manifest = {
    "schema_version": "project-om.artifact-manifest.v1",
    "review_id": "C99-AUTHORITY-JOIN-V4-SAFETY",
    "target_commit": authentication["target_commit"],
    "manifest_written_last": True,
    "payload_count": len(all_payloads),
    "payload_root_algorithm": "sha256(canonical-json(payloads); sort_keys=true,separators=(',',':'),ensure_ascii=false,allow_nan=false)",
    "payload_root_sha256": root_sha,
    "payloads": all_payloads,
}
(ROOT / "artifact-manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
print(json.dumps({"verdict": result["verdict"], "findings": len(findings),
                  "payload_count": len(all_payloads), "payload_root_sha256": root_sha}, indent=2))
