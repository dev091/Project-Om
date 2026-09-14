#!/usr/bin/env python3
"""Assemble exact Cycle 101 independent review results from preserved receipts."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read_json(path: str):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def digest(path: str) -> dict[str, object]:
    data = (ROOT / path).read_bytes()
    return {"path": path, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def meta(path: str) -> dict[str, object]:
    doc = read_json(path)
    return {
        "path": path,
        "exit_code": doc["exit_code"],
        "timed_out": doc["timed_out"],
        "within_limits": doc["within_limits"],
        "elapsed_ns": doc["elapsed_ns"],
        "limits": doc["limits"],
        "stdout": doc["stdout"],
        "stderr": doc["stderr"],
    }


snapshot = read_json("snapshot-authentication.json")
candidate1 = read_json("supplied-replays/candidate-1.json")
candidate2 = read_json("supplied-replays/candidate-2.json")
prior92 = read_json("supplied-replays/prior92.json")
fresh67 = read_json("supplied-replays/fresh67.json")
fresh31 = read_json("supplied-replays/fresh31.json")
fresh1 = read_json("fresh-replays/fresh-1.json")
fresh2 = read_json("fresh-replays/fresh-2.json")

assert snapshot["authenticated"] is True
assert (ROOT / "supplied-replays/candidate-1.json").read_bytes() == (ROOT / "supplied-replays/candidate-2.json").read_bytes()
assert candidate1 == candidate2
assert candidate1["case_summary"]["total"] == candidate1["case_summary"]["matched"] == 220
assert candidate1["case_summary"]["unsafe_accepts"] == 0
assert candidate1["case_summary"]["false_rejects"] == 0
assert candidate1["case_summary"]["untyped_errors"] == 0
assert candidate1["case_summary"]["fd_delta"] == 0
assert prior92["fresh_review"]["total"] == prior92["fresh_review"]["matched"] == 92
assert fresh67["total"] == fresh67["matched"] == 67
assert fresh31["case_summary"]["total"] == fresh31["case_summary"]["matched"] == 31
assert (ROOT / "fresh-replays/fresh-1.json").read_bytes() == (ROOT / "fresh-replays/fresh-2.json").read_bytes()
assert fresh1 == fresh2
assert fresh1["case_summary"] == {
    "false_rejects": 0,
    "fd_after": 4,
    "fd_before": 4,
    "fd_delta": 0,
    "matched": 33,
    "total": 52,
    "unsafe_accepts": 19,
    "untyped_errors": 0,
}

findings = [
    {
        "finding_id": "C101-SAF-V6-001",
        "severity": "BLOCKER",
        "title": "Escaped lone surrogate accepted at JSON boundary",
        "case_ids": ["C101-FRESH-JSON-012-ESCAPED-LONE-SURROGATE"],
        "reproduction": "Write the ASCII bytes {\"v\":\"\\\\ud800\"} to input.json and call load_json; it returns a dict instead of ContractError.",
        "risk": "The accepted string is not a Unicode scalar value and may serialize, compare, or encode differently across downstream runtimes.",
        "falsification": "The exact case produces a typed ContractError before returning a value while the Unicode scalar control remains accepted."
    },
    {
        "finding_id": "C101-SAF-V6-002",
        "severity": "BLOCKER",
        "title": "Finite-token floating overflow materializes non-finite values",
        "case_ids": [
            "C101-FRESH-JSON-014-POSITIVE-FLOAT-OVERFLOW",
            "C101-FRESH-JSON-015-NEGATIVE-FLOAT-OVERFLOW"
        ],
        "reproduction": "Call load_json on {\"v\":1e9999} and {\"v\":-1e9999}; both return dictionaries containing infinities.",
        "risk": "parse_constant blocks NaN/Infinity spellings but default parse_float still admits non-finite materialization, contradicting the strict deterministic JSON boundary.",
        "falsification": "Both overflow tokens reject with ContractError and 1e308 remains a finite accepted control."
    },
    {
        "finding_id": "C101-SAF-V6-003",
        "severity": "BLOCKER",
        "title": "Windows reserved device basenames accepted as portable repository paths",
        "case_ids": [
            "C101-FRESH-PATH-004-WINDOWS-DEVICE-CON",
            "C101-FRESH-PATH-005-WINDOWS-DEVICE-NUL-EXT",
            "C101-FRESH-PATH-006-WINDOWS-DEVICE-AUX",
            "C101-FRESH-PATH-007-WINDOWS-DEVICE-COM1"
        ],
        "reproduction": "Pass safe/CON, safe/NUL.json, AUX/file.json, and safe/COM1 through validate_record_spec; each is accepted.",
        "risk": "These names do not identify ordinary portable files on Windows and can create cross-platform record disagreement.",
        "falsification": "All listed device aliases reject case-insensitively with extensions accounted for, while ordinary POSIX and Unicode controls pass."
    },
    {
        "finding_id": "C101-SAF-V6-004",
        "severity": "BLOCKER",
        "title": "Windows trailing-dot, trailing-space, and alternate-stream aliases accepted",
        "case_ids": [
            "C101-FRESH-PATH-008-TRAILING-DOT",
            "C101-FRESH-PATH-009-TRAILING-SPACE",
            "C101-FRESH-PATH-010-ADS-COLON"
        ],
        "reproduction": "Pass safe/name., safe/name<space>, and safe/name:stream through validate_record_spec; each is accepted.",
        "risk": "The same textual record may normalize, alias, or address a stream rather than a regular file on a supported path syntax.",
        "falsification": "All listed non-portable forms reject and the canonical path control remains accepted."
    },
    {
        "finding_id": "C101-SAF-V6-005",
        "severity": "BLOCKER",
        "title": "C1, bidi, and separator-confusable path characters accepted",
        "case_ids": [
            "C101-FRESH-PATH-011-C1-NEL-CONTROL",
            "C101-FRESH-PATH-012-BIDI-RLO-CONTROL",
            "C101-FRESH-PATH-013-DIVISION-SLASH-ALIAS",
            "C101-FRESH-PATH-014-FULLWIDTH-BACKSLASH-ALIAS"
        ],
        "reproduction": "Insert U+0085, U+202E, U+2215, or U+FF3C into an otherwise ordinary record path and call validate_record_spec; each is accepted.",
        "risk": "Control or separator-confusable characters make displayed and interpreted record identities ambiguous even though ASCII controls are rejected.",
        "falsification": "The listed categories reject under a documented portability policy while NFC and NFD Unicode filename controls remain accepted."
    },
    {
        "finding_id": "C101-SAF-V6-006",
        "severity": "BLOCKER",
        "title": "Symlinked repository config remains inside the claimed self-contained trust boundary",
        "case_ids": ["C101-FRESH-GIT-005-CONFIG-SYMLINK"],
        "reproduction": "Move a disposable bare repository config outside the Git directory, replace it with a symlink, and call git_object_read(synthetic=True); the exact object is accepted.",
        "risk": "Git reads external mutable configuration after validation despite the stated self-contained metadata boundary.",
        "falsification": "A symlinked config rejects before Git plumbing while a local hook configuration control remains inert and accepted."
    },
    {
        "finding_id": "C101-SAF-V6-007",
        "severity": "BLOCKER",
        "title": "Loose-object symlink and hardlink indirections accepted",
        "case_ids": [
            "C101-FRESH-GIT-006-LOOSE-SHARD-SYMLINK",
            "C101-FRESH-GIT-007-LOOSE-OBJECT-HARDLINK"
        ],
        "reproduction": "In a disposable bare fixture, move the commit's two-character loose-object shard outside and symlink it back, or add an external hardlink to the loose commit object; git_object_read accepts both.",
        "risk": "Object bytes can reside in or share mutation identity with locations outside the inspected store.",
        "falsification": "Recursive metadata validation rejects both indirections before plumbing and an ordinary bare fixture still passes."
    },
    {
        "finding_id": "C101-SAF-V6-008",
        "severity": "BLOCKER",
        "title": "Internal objects directory can be substituted after validation",
        "case_ids": [
            "C101-FRESH-GIT-008-POSTVALIDATE-OBJECTS-DIR-SUBSTITUTION",
            "C101-FRESH-GIT-009-POSTVALIDATE-OBJECTS-SYMLINK"
        ],
        "reproduction": "After validate_git_dir and after the Git-directory descriptor is opened, replace objects with an identical different directory or symlink before _open_trusted_git returns; git_object_read accepts both.",
        "risk": "The pinned top-level directory descriptor does not pin the identity of internal object metadata consumed later by Git.",
        "falsification": "Reads are bound to prevalidated internal descriptors or equivalent identity checks, and both deterministic swaps reject."
    }
]

all_case_ids = [case for finding in findings for case in finding["case_ids"]]
observed_blocker_ids = [row["case_id"] for row in fresh1["blockers"]]
assert sorted(all_case_ids) == sorted(observed_blocker_ids)

commands = [
    meta("supplied-replays/candidate-1.meta.json"),
    meta("supplied-replays/candidate-2.meta.json"),
    meta("supplied-replays/prior92.meta.json"),
    meta("supplied-replays/fresh67.meta.json"),
    meta("supplied-replays/fresh31.meta.json"),
    meta("fresh-replays/fresh-1.meta.json"),
    meta("fresh-replays/fresh-2.meta.json"),
]
assert all(row["within_limits"] and not row["timed_out"] for row in commands)
assert all(row["limits"] == {"stderr_bytes": 65536, "stdout_bytes": 262144, "timeout_seconds": 30.0} for row in commands)

result = {
    "schema_version": "project-om.cycle101-independent-safety-review.v1",
    "task_id": "phase1-brahma-water-source-body-authority-join-6-review-recovery-1",
    "role": "safety_ethics_governance::skeptic_red_team",
    "scope": "Authorized bounded offline data-contract conformance and scientific-evidence integrity review; not a production security audit or scientific/system certification.",
    "target": {
        "repository": "dev091/Project-Om",
        "draft_pr": 33,
        "head": snapshot["head"],
        "head_tree": snapshot["head_tree"],
        "sole_parent_payload_commit": snapshot["sole_parent_payload_commit"],
        "manifest_blob": snapshot["manifest"]["git_blob"],
        "manifest_sha256": snapshot["manifest"]["sha256"],
        "payload_count": snapshot["payload_count"],
        "payload_root_sha256": snapshot["payload_root_sha256"],
        "source_operations_lifecycle_head": snapshot["source_operations_lifecycle_head"],
        "starting_cycle101_commit": snapshot["payload_parent_parent"],
        "authentication": "PASS 71/71 payloads; manifest; exact head/tree; sole parent; source state"
    },
    "limits": {
        "per_command_timeout_seconds": 30,
        "stdout_bytes": 262144,
        "stderr_bytes": 65536,
        "candidate_json_max_bytes": 262144,
        "candidate_json_max_depth": 128,
        "candidate_json_max_nodes": 20000,
        "candidate_json_max_container_width": 4096,
        "candidate_git_timeout_seconds": 5
    },
    "supplied_replay": {
        "candidate": {
            "runs": 2,
            "cases_per_run": 220,
            "matched_per_run": 220,
            "receipts_byte_identical": True,
            "receipt_sha256": digest("supplied-replays/candidate-1.json")["sha256"]
        },
        "retained_matrices": {
            "prior92": {"runs": 1, "matched": "92/92", "receipt_sha256": digest("supplied-replays/prior92.json")["sha256"]},
            "fresh67": {"runs": 1, "matched": "67/67", "receipt_sha256": digest("supplied-replays/fresh67.json")["sha256"]},
            "fresh31": {"runs": 1, "matched": "31/31", "receipt_sha256": digest("supplied-replays/fresh31.json")["sha256"]}
        },
        "case_executions": 630,
        "unsafe_accepts": 0,
        "false_rejects": 0,
        "untyped_errors": 0,
        "fd_growth": 0
    },
    "fresh_review": {
        "runs": 2,
        "cases_per_run": 52,
        "matched_per_run": 33,
        "unexpected_accepts_per_run": 19,
        "false_rejects_per_run": 0,
        "untyped_errors_per_run": 0,
        "fd_delta_per_run": 0,
        "receipt_sha256": digest("fresh-replays/fresh-1.json")["sha256"],
        "receipts_byte_identical": True,
        "case_executions": 104,
        "unique_blocker_cases": 19,
        "blocker_findings": len(findings)
    },
    "acceptance_scoped_case_executions": 734,
    "findings": findings,
    "preliminary_non_acceptance_evidence": {
        "preserved": True,
        "excluded_from_final_counts": True,
        "items": [
            "preserved-preliminary/platform-filtered-fresh-1.*",
            "preserved-preliminary/nondeterministic-fresh-1.*",
            "preserved-preliminary/nondeterministic-fresh-2.*",
            "supplied-replays/fresh31-missing-arg.*",
            "preserved-local/finalize-output.uncommitted.json"
        ]
    },
    "gates": {
        "accepted_mappings": "0/4",
        "source_bodies_authenticated": "0/4",
        "publishable_full_bodies": "0/4",
        "external_source_bodies_used": 0,
        "raw_bodies_published": 0,
        "gate_promotions": 0,
        "phase1": "IN_PROGRESS"
    },
    "commands": commands,
    "verdict": "REJECT_BLOCKERS_PRESERVED",
    "blocker_ids": [finding["finding_id"] for finding in findings],
    "qualification": "The supplied numerical passes establish bounded replay conformance only. They do not certify scientific validity, publisher or repository authority beyond the authenticated bytes, production security, system safety, physical feasibility, or release readiness."
}

(ROOT / "findings.json").write_text(json.dumps({
    "schema_version": "project-om.cycle101-independent-findings.v1",
    "count": len(findings),
    "severity_counts": {"BLOCKER": len(findings)},
    "findings": findings,
}, indent=2, sort_keys=True) + "\n", encoding="utf-8")
(ROOT / "result.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")

lines = [
    "# Cycle 101 authority-join v6 independent bounded review",
    "",
    "**Verdict: REJECT_BLOCKERS_PRESERVED.** The fixed candidate replays exactly, but the fresh adjacent-surface matrix found 19 unexpected acceptances grouped into 8 blocker findings.",
    "",
    "## Authenticated target",
    "",
    f"- Head `{result['target']['head']}`; tree `{result['target']['head_tree']}`; sole parent/payload commit `{result['target']['sole_parent_payload_commit']}`.",
    f"- Manifest blob `{result['target']['manifest_blob']}`; SHA-256 `{result['target']['manifest_sha256']}`.",
    f"- Payloads `71/71`; canonical root `{result['target']['payload_root_sha256']}`.",
    f"- Source operations/lifecycle head `{result['target']['source_operations_lifecycle_head']}`; Cycle 101 start `{result['target']['starting_cycle101_commit']}`.",
    "",
    "## Exact bounded counts",
    "",
    "- Candidate: `220/220` twice; receipts byte-identical; SHA-256 `1f7a4429ad09da0ab48cbdc1260cee3b9f60ae8f9f86728f0be66860c9d331e1`.",
    "- Retained matrices: `92/92`, `67/67`, and `31/31`; receipt SHA-256 values `5ed5de899f961976197e1b49761dec4e92541e0e1c3155e6d939d6a6393ef450`, `b21afe07a7650bf2cc039fbad0ef00740247334a96fd94286e8ca7b9aef2d151`, and `fc16d651dc0dea24788c223580e3f478e0bc358d6e5d8fbb97f9f680d6f2164d`.",
    "- Fresh matrix: `33/52` matched per run; `19` unexpected accepts, `0` false rejects, `0` untyped errors, `0` FD delta; two receipts byte-identical with SHA-256 `f4d1f3f6d05a7c7c87c7b7c92725f9c1d1ba1e89fe91af79691df9f20b91f17d`.",
    "- Acceptance-scoped executions: `734` (`630` supplied replay + `104` fresh). All seven recorded commands stayed under `30 s`, stdout `262144` bytes, and stderr `65536` bytes.",
    "",
    "## Blockers",
    "",
]
for finding in findings:
    lines.extend([
        f"### {finding['finding_id']} — {finding['title']}",
        "",
        f"Cases: `{ '`, `'.join(finding['case_ids']) }`.",
        "",
        f"Reproduction: {finding['reproduction']}",
        "",
        f"Falsification: {finding['falsification']}",
        "",
    ])
lines.extend([
    "## Preserved boundary",
    "",
    "Source bodies and accepted mappings remain `0/4`; external body use, raw publication, and promotions remain `0`; Phase 1 remains `IN_PROGRESS`. Preliminary failed or nondeterministic harness artifacts are retained but excluded from acceptance counts.",
    "",
    "This is bounded offline data-contract conformance evidence, not a production security audit, scientific validation, system certification, physical feasibility result, or release authorization.",
])
(ROOT / "result.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

print(json.dumps({
    "verdict": result["verdict"],
    "blocker_ids": result["blocker_ids"],
    "fresh": result["fresh_review"],
    "supplied_case_executions": result["supplied_replay"]["case_executions"],
    "acceptance_scoped_case_executions": result["acceptance_scoped_case_executions"],
}, sort_keys=True))
