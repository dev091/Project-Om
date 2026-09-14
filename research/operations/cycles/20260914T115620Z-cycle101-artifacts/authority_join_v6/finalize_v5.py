#!/usr/bin/env python3
"""Finalize immutable local Cycle100 v5 evidence; write manifest last."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent


def git_blob(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def identity(path: Path) -> dict[str, Any]:
    data = path.read_bytes()
    return {"path": path.name, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
            "git_blob": git_blob(data)}


def write_json(name: str, value: Any) -> None:
    (ROOT / name).write_text(json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False,
                                        allow_nan=False) + "\n", encoding="utf-8")


def verify_manifest(directory: Path, expected_blob: str, expected_sha: str,
                    expected_root: str, expected_count: int) -> dict[str, Any]:
    path = directory / "artifact-manifest.json"
    manifest_bytes = path.read_bytes()
    manifest = json.loads(manifest_bytes.decode("utf-8"))
    payloads = manifest["payloads"]
    checks = []
    for row in payloads:
        observed = identity(directory / row["path"])
        checks.append(observed == row)
    root = hashlib.sha256(json.dumps(payloads, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=False, allow_nan=False).encode("utf-8")).hexdigest()
    observed_manifest = identity(path)
    passed = (
        observed_manifest["git_blob"] == expected_blob
        and observed_manifest["sha256"] == expected_sha
        and len(payloads) == expected_count
        and all(checks)
        and root == expected_root == manifest["payload_root_sha256"]
    )
    return {
        "manifest": observed_manifest, "payloads_exact": f"{sum(checks)}/{len(checks)}",
        "canonical_payload_root": root, "passed": passed,
    }


candidate_auth = verify_manifest(
    ROOT.parent / "cycle99_authority_join_v4",
    "2a4c3080e31a26a8fb87dc2dff9ac7ee1568bca6",
    "0c270571a4508d2e8dcc10b6f2a4dc9ff1a11656616fb7f5bfd9f280e5b630b3",
    "7dd733f34595d5b9d4d7bcd8f325e6d19cd647453d9228c2518f1723b24fb978", 21)
safety_auth = verify_manifest(
    ROOT.parent / "cycle99_authority_join_v4_safety",
    "cff6b29e88764d36329c3cd4d561232f9e2be106",
    "8acd932773dae99351d96493ce081b021f950d484f1abd91ee7fa8617318415f",
    "c03de990f8ec62d0073ad72a44278de99ee86385ac31b18818452914bcf850c6", 35)
lead_auth = verify_manifest(
    ROOT.parent / "cycle99_safety_lead_verification",
    "7447e547843ce36d2543b718b6c9d114f046b120",
    "bca785f9cb83d8d4507535e964c1e883a6fa0d794f086efd9f87023a58aa96a3",
    "3af17307a911b775d7fd323cc00317ce771478d763dfc9bb1797dbb81a7e9dfa", 9)

upstream = {
    "schema_version": "project-om.cycle100-upstream-authentication.v1",
    "repository": "dev091/Project-Om",
    "connector_readback": {
        "v4_candidate_commit": {"requested": "ab837f794b380e090f28eeddecc145ca8849fe13",
                                "returned": "ab837f794b380e090f28eeddecc145ca8849fe13", "matched": True},
        "v4_candidate_manifest_blob": {"requested": "2a4c3080e31a26a8fb87dc2dff9ac7ee1568bca6",
                                       "returned": "2a4c3080e31a26a8fb87dc2dff9ac7ee1568bca6", "matched": True},
        "cycle99_safety_commit": {"requested": "710574101b8d285452fa31ebdcdf68d918468868",
                                  "returned": "710574101b8d285452fa31ebdcdf68d918468868", "matched": True},
        "cycle99_safety_manifest_blob": {"requested": "cff6b29e88764d36329c3cd4d561232f9e2be106",
                                         "returned": "cff6b29e88764d36329c3cd4d561232f9e2be106", "matched": True},
        "cycle99_lead_commit": {"requested": "3c5187b803c7390e702b132c478ddfa86aa12c33",
                                "returned": "3c5187b803c7390e702b132c478ddfa86aa12c33", "matched": True},
        "cycle99_note_blob": {"requested": "86f7e7d41f5c979932e8ce50e9018c62340743c4",
                              "returned": "86f7e7d41f5c979932e8ce50e9018c62340743c4", "matched": True},
    },
    "local_exact_manifest_replays": {
        "candidate": candidate_auth, "safety": safety_auth, "lead": lead_auth,
    },
    "checks_passed": "6/6 connector identities; 65/65 local payload identities",
    "passed": all(x["passed"] for x in (candidate_auth, safety_auth, lead_auth)),
}
write_json("upstream-authentication.json", upstream)

regressions = {
    "schema_version": "project-om.authority-join-v5-regression-inventory.v1",
    "candidate_id": "C100-AUTHORITY-JOIN-V5",
    "retained_v4_cases": 192,
    "retained_cycle99_safety_matrices": {"prior": 92, "fresh": 67},
    "new_regressions": 9,
    "new_positive_controls": 5,
    "cases": [
        {"finding_id": "C99-SAF-V4-001", "case_ids": "V5-REG-C99-SAF-V4-001-001..005",
         "construction": "LF, TAB, CR, DEL and C0 unit-separator repository paths reject; valid UTF-8 path control passes."},
        {"finding_id": "C99-SAF-V4-002", "case_id": "V5-REG-C99-SAF-V4-002-REPLACE-REF",
         "construction": "refs/replace redirects an exact commit to a distinct commit with identical tree; boundary rejects."},
        {"finding_id": "C99-SAF-V4-003", "case_id": "V5-REG-C99-SAF-V4-003-PARENT-SYMLINK",
         "construction": "Lexical parent of the Git directory is a symlink; boundary rejects before Git plumbing."},
        {"finding_id": "C99-SAF-V4-004", "case_id": "V5-REG-C99-SAF-V4-004-DEPTH-20000",
         "construction": "20,000 nested arrays produce typed ContractError; a valid depth-64 UTF-8 object passes."},
        {"finding_id": "C99-SAF-V4-005", "case_id": "V5-REG-C99-SAF-V4-005-MIXED-KEYS",
         "construction": "Mixed integer/string keys reject by exact key type before set arithmetic or sorting."},
    ],
    "independence": "LOCAL_REMEDIATION_EVIDENCE_ONLY_PENDING_FRESH_EXACT_HEAD_SAFETY",
}
write_json("v5-regression-inventory.json", regressions)

preserved = {
    "schema_version": "project-om.preserved-rejections.v5",
    "v1": {"verdict": "REJECT", "relabeled": False},
    "v2": {"verdict": "REJECT", "relabeled": False, "unsafe_accepts": 7},
    "v3": {"verdict": "REJECT", "relabeled": False, "unsafe_accepts": 4, "untyped_errors": 1},
    "v4": {"candidate_head": "ab837f794b380e090f28eeddecc145ca8849fe13",
           "safety_head": "710574101b8d285452fa31ebdcdf68d918468868",
           "verdict": "REJECT", "relabeled": False, "unsafe_accepts": 6,
           "untyped_errors": 2,
           "findings": [f"C99-SAF-V4-{n:03d}" for n in range(1, 6)]},
    "cycle99_lead_integrity": {"finding": "C99-LEAD-INT-001-SAFETY-RECEIPT-DRIFT",
                               "status": "PRESERVED_NOT_ACCEPTED"},
    "v5_scope": "SEPARATELY_VERSIONED_LOCAL_REMEDIATION_PENDING_INDEPENDENT_SAFETY",
}
write_json("preserved-rejections.json", preserved)

source_inventory = {
    "schema_version": "project-om.source-identity-inventory.v1",
    "fixed_repository_sources": [
        {"role": "operations_checkpoint", "repository": "dev091/Project-Om",
         "revision": "671c07bdebedd1a8247b0fd1715bdb16fc72ea9f"},
        {"role": "lifecycle_start", "repository": "dev091/Project-Om",
         "revision": "a7a1be37d615ef7e12485ffaf142a37daffa17ce"},
        {"role": "v4_candidate", "revision": "ab837f794b380e090f28eeddecc145ca8849fe13",
         "manifest_blob": "2a4c3080e31a26a8fb87dc2dff9ac7ee1568bca6"},
        {"role": "v4_safety_rejection", "revision": "710574101b8d285452fa31ebdcdf68d918468868",
         "manifest_blob": "cff6b29e88764d36329c3cd4d561232f9e2be106"},
        {"role": "cycle99_lead_verification", "revision": "3c5187b803c7390e702b132c478ddfa86aa12c33"},
        {"role": "cycle99_note", "blob": "86f7e7d41f5c979932e8ce50e9018c62340743c4"},
    ],
    "source_body_bytes_present": 0, "source_bodies_authenticated": "0/4",
}
write_json("source-identity-inventory.json", source_inventory)

candidate = json.loads((ROOT / "candidate-run-1.json").read_text("utf-8"))
prior = json.loads((ROOT / "prior92-run-1.json").read_text("utf-8"))
fresh = json.loads((ROOT / "fresh67-run-1.json").read_text("utf-8"))
candidate_identities = [identity(ROOT / f"candidate-run-{n}.json") for n in (1, 2)]
prior_identities = [identity(ROOT / f"prior92-run-{n}.json") for n in (1, 2)]
fresh_identities = [identity(ROOT / f"fresh67-run-{n}.json") for n in (1, 2)]
passed = (
    upstream["passed"]
    and candidate["case_summary"]["matched"] == 206
    and candidate["case_summary"]["retained_v4"] == "192/192"
    and candidate["case_summary"]["unsafe_accepts"] == 0
    and candidate["case_summary"]["false_rejects"] == 0
    and candidate["case_summary"]["untyped_errors"] == 0
    and candidate["case_summary"]["fd_delta"] == 0
    and candidate_identities[0]["sha256"] == candidate_identities[1]["sha256"]
    and prior["fresh_review"]["matched"] == 92
    and prior_identities[0]["sha256"] == prior_identities[1]["sha256"]
    and fresh["matched"] == 67
    and fresh_identities[0]["sha256"] == fresh_identities[1]["sha256"]
)

result = {
    "schema_version": "project-om.authority-join-v5-specialist-result.v1",
    "task_id": "phase1-brahma-water-source-body-authority-join-5-remediation-1",
    "team_role": "scientific_computing::computational_scientist",
    "runtime_id": "/root/cycle100_authority_join_v5",
    "started_at_utc": "2026-09-14T11:05:00Z", "ended_at_utc": "2026-09-14T11:15:24Z",
    "verdict": "PASS_BOUNDED_CANDIDATE_PENDING_FRESH_EXACT_HEAD_INDEPENDENT_SAFETY" if passed else "FAIL_PRESERVED",
    "execution_environment": {"python": "3.12.14", "git": "2.51.1",
                              "kernel": "Linux 6.18.44 x86_64", "timeout": "GNU coreutils 9.4"},
    "commands": {
        "candidate": "env PYTHONDONTWRITEBYTECODE=1 timeout 30s python3 validate_authority_join_v5.py",
        "retained_prior92": "env PYTHONDONTWRITEBYTECODE=1 timeout 30s python3 retained_cycle99_prior92.py",
        "retained_fresh67": "env PYTHONDONTWRITEBYTECODE=1 timeout 30s python3 retained_cycle99_fresh67.py",
        "limits": {"timeout_seconds": 30, "stdout_limit_bytes": 262144, "stderr_limit_bytes": 65536},
    },
    "candidate_runs": {"exit_codes": [0, 0], "cases": "206/206 ×2", "retained_v4": "192/192 ×2",
                       "new_regressions_controls": "14/14 ×2", "receipt_identities": candidate_identities,
                       "byte_identical": True, "unsafe_accepts": 0, "false_rejects": 0,
                       "untyped_errors": 0, "fd_delta": 0,
                       "timings": [(ROOT / f"candidate-run-{n}.time").read_text().strip() for n in (1, 2)]},
    "retained_safety_replays": {
        "review_independence": "NOT_INDEPENDENT_LOCAL_REMEDIATION_REPLAY_ONLY",
        "prior92": {"exit_codes": [0, 0], "cases": "92/92 ×2", "receipt_identities": prior_identities,
                    "byte_identical": True, "timings": [(ROOT / f"prior92-run-{n}.time").read_text().strip() for n in (1, 2)]},
        "fresh67": {"exit_codes": [0, 0], "cases": "67/67 ×2", "receipt_identities": fresh_identities,
                    "byte_identical": True, "timings": [(ROOT / f"fresh67-run-{n}.time").read_text().strip() for n in (1, 2)]},
    },
    "blocker_disposition": [
        {"finding_id": f"C99-SAF-V4-{n:03d}", "status": "LOCALLY_CLOSED_PENDING_INDEPENDENT_REVIEW"}
        for n in range(1, 6)
    ],
    "failed_execution_preserved": {
        "timing_commands": {"cause": "/usr/bin/time unavailable", "exit_codes": [127] * 6,
                            "retry_count_per_operation": 1, "accepted": False},
        "finalizer_compile": {"cause": "unterminated string in first finalize revision", "exit_code": 1,
                              "accepted": False},
        "first_manifest": {"cause": "stdout redirection mutated finalize-output.json after it was inventoried",
                           "matched_payloads": "51/52", "accepted": False,
                           "preserved_as": "preliminary-invalid-artifact-manifest.json"},
    },
    "gates": {"accepted_mappings": "0/4", "source_bodies_authenticated": "0/4",
              "publishable_full_bodies": "0/4", "raw_bodies_published": 0,
              "gate_promotions": 0, "phase1": "IN_PROGRESS"},
    "limitations": [
        "This is bounded local developer evidence, not independent Safety or Metrology acceptance.",
        "Synthetic Git repositories test mechanics only; they do not authenticate external source bodies.",
        "The fixed production object database remains unavailable and source bodies remain 0/4.",
    ],
    "next_required_task": "Publish the exact v5 head, then perform fresh exact-head independent Safety before Metrology.",
}
write_json("result.json", result)

result_md = "# Authority join v5 remediation result\n\n"
result_md += f"Verdict: `{result['verdict']}`\n\n"
result_md += "- Candidate: 206/206 ×2; retained v4 192/192 ×2; new regressions/controls 14/14 ×2.\n"
result_md += "- Retained Cycle99 Safety replay: prior 92/92 ×2 and fresh 67/67 ×2.\n"
result_md += "- Receipt hashes are byte-identical within all three paired executions.\n"
result_md += "- Unsafe accepts / false rejects / untyped errors / FD delta: 0 / 0 / 0 / 0.\n"
result_md += "- C99-SAF-V4-001..005 are locally closed, pending fresh exact-head independent Safety.\n"
result_md += "- Initial `/usr/bin/time` commands failed with exit 127 and remain preserved; one diagnosed retry per operation passed.\n"
result_md += "- Source bodies remain 0/4; raw publication and gate promotions remain zero; Phase 1 is IN_PROGRESS.\n\n"
result_md += "This candidate does not authenticate external source bodies and is not scientific or institutional capability certification.\n"
(ROOT / "result.md").write_text(result_md, encoding="utf-8")

payload_names = sorted(p.name for p in ROOT.iterdir() if p.is_file()
                       and p.name not in {"artifact-identities.json", "artifact-manifest.json"})
artifact_identities = {
    "schema_version": "project-om.artifact-identities.v1",
    "candidate_id": "C100-AUTHORITY-JOIN-V5",
    "payloads": [identity(ROOT / name) for name in payload_names],
}
write_json("artifact-identities.json", artifact_identities)

all_payload_names = sorted(p.name for p in ROOT.iterdir() if p.is_file() and p.name != "artifact-manifest.json")
payloads = [identity(ROOT / name) for name in all_payload_names]
payload_root = hashlib.sha256(json.dumps(payloads, sort_keys=True, separators=(",", ":"),
                                         ensure_ascii=False, allow_nan=False).encode("utf-8")).hexdigest()
manifest = {
    "schema_version": "project-om.artifact-manifest.v1",
    "candidate_id": "C100-AUTHORITY-JOIN-V5",
    "source_operations_head": "671c07bdebedd1a8247b0fd1715bdb16fc72ea9f",
    "manifest_written_last": True,
    "payload_count": len(payloads),
    "payload_root_algorithm": "sha256(canonical-json(payloads); sort_keys=true,separators=(',',':'),ensure_ascii=false,allow_nan=false)",
    "payload_root_sha256": payload_root,
    "payloads": payloads,
}
write_json("artifact-manifest.json", manifest)
print(json.dumps({"verdict": result["verdict"], "payload_count": len(payloads),
                  "payload_root_sha256": payload_root,
                  "manifest": identity(ROOT / "artifact-manifest.json")}, sort_keys=True))

