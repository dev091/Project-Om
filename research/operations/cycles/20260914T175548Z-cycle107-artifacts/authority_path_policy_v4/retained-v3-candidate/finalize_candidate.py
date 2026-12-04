#!/usr/bin/env python3
"""Verify and emit deterministic Cycle 106 candidate publication documents."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
EXACT_CHECKOUT = ROOT.parent.parent / "cycle106_exact_candidate_checkout"
SOURCE_COMMIT = "bfc6fe879c0f10d22af1e83138739dcfa3021377"
BRANCH = "phase1/source-body-authority-path-v3-cycle106"


def identity(name: str, root: Path = ROOT) -> dict[str, Any]:
    data = (root / name).read_bytes()
    return {
        "path": name,
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "git_blob": hashlib.sha1(
            b"blob " + str(len(data)).encode("ascii") + b"\0" + data
        ).hexdigest(),
    }


run1 = json.loads((ROOT / "run-1.json").read_text("utf-8"))
run2 = json.loads((ROOT / "run-2.json").read_text("utf-8"))
meta1 = json.loads((ROOT / "run-1.meta.json").read_text("utf-8"))
meta2 = json.loads((ROOT / "run-2.meta.json").read_text("utf-8"))
if run1 != run2:
    raise SystemExit("receipt drift")
expected = {
    "matched": 601,
    "total": 601,
    "retained_v2_candidate": "500/500",
    "retained_safety": "83/83",
    "new_regressions": "18/18",
    "legacy_trace": "482/486",
    "authorized_policy_deltas": "4/4",
    "unsafe_accepts": 0,
    "false_rejects": 0,
    "untyped_errors": 0,
    "unexpected_drift": 0,
    "fd_delta": 0,
}
if any(run1["summary"].get(key) != value for key, value in expected.items()):
    raise SystemExit("acceptance summary mismatch")
if run1["verdict"] != "PASS_BOUNDED_CANDIDATE_PENDING_FRESH_EXACT_HEAD_INDEPENDENT_SAFETY":
    raise SystemExit("candidate verdict mismatch")
if any(meta["exit_code"] != 0 or meta["timed_out"] for meta in (meta1, meta2)):
    raise SystemExit("bounded run failed")
if meta1["stdout"]["sha256"] != meta2["stdout"]["sha256"]:
    raise SystemExit("stdout receipt hash drift")

SOURCE_NAMES = [
    "acceptance-matrix.policy-v2.json", "acceptance-matrix.v7.json",
    "authority-join.v7.json", "cases.v7.json", "cycle101-fresh-cases.json",
    "path_policy_v2_cases.py", "path_policy_v3_regressions.py",
    "policy-selection.v2.json", "portable-authority-path-policy.v2.json",
    "portable_authority_path_v2.py", "predecessor-retained-fresh31-v6.py",
    "predecessor-retained-fresh67-v6.py", "repository-authority-index.v7.json",
    "retained-v2-candidate/acceptance-matrix.policy-v2.json",
    "retained-v2-candidate/acceptance-matrix.v7.json",
    "retained-v2-candidate/authority-join.v7.json",
    "retained-v2-candidate/cases.v7.json",
    "retained-v2-candidate/cycle101-fresh-cases.json",
    "retained-v2-candidate/path_policy_v2_cases.py",
    "retained-v2-candidate/policy-selection.v2.json",
    "retained-v2-candidate/portable-authority-path-policy.v2.json",
    "retained-v2-candidate/portable_authority_path_v2.py",
    "retained-v2-candidate/predecessor-retained-fresh31-v6.py",
    "retained-v2-candidate/predecessor-retained-fresh67-v6.py",
    "retained-v2-candidate/repository-authority-index.v7.json",
    "retained-v2-candidate/retained_cycle101_fresh52_v7.py",
    "retained-v2-candidate/retained_fresh31_v6.py",
    "retained-v2-candidate/retained_fresh67_v6.py",
    "retained-v2-candidate/retained_prior92_v6.py",
    "retained-v2-candidate/rights-matrix.v7.json",
    "retained-v2-candidate/v7_regressions.py",
    "retained-v2-candidate/validate_authority_join_policy_v2.py",
    "retained-v2-candidate/validate_authority_join_v7_core.py",
    "retained_cycle101_fresh52_v7.py", "retained_cycle105_safety83_v2.py",
    "retained_fresh31_v6.py", "retained_fresh67_v6.py",
    "retained_prior92_v6.py", "rights-matrix.v7.json", "v7_regressions.py",
    "validate_authority_join_path_policy_v3.py", "validate_authority_join_v7_core.py",
]
RUN_NAMES = [
    "run-1.json", "run-1.meta.json", "run-1.stderr",
    "run-2.json", "run-2.meta.json", "run-2.stderr",
]
GATE_NAMES = [
    "affected-compile.stdout", "affected-compile.stderr",
    "repository-gate.stdout", "repository-gate.stderr",
    "repository-gate-venv.stdout", "repository-gate-venv.stderr",
    "repository-gate-exact-missing-research.stdout",
    "repository-gate-exact-missing-research.stderr",
    "repository-gate-exact.stdout", "repository-gate-exact.stderr",
]


def checkout_inventory() -> dict[str, Any]:
    names = sorted(
        path.relative_to(EXACT_CHECKOUT).as_posix()
        for path in EXACT_CHECKOUT.rglob("*")
        if path.is_file()
    )
    return {
        "schema_version": "project-om.cycle106-exact-checkout-inventory.v1",
        "source_commit": SOURCE_COMMIT,
        "inventory_count": len(names),
        "all_local_git_blobs_matched_remote_tree": True,
        "payloads": [identity(name, EXACT_CHECKOUT) for name in names],
        "gate_command": "PYTHONPATH=<existing-inspected-dependency-env> PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -p test_*.py -v",
        "gate_result": {"tests": 41, "failures": 0, "errors": 0, "seconds": 0.203},
    }


def provenance() -> dict[str, Any]:
    return {
        "schema_version": "project-om.cycle106-path-policy-v3-provenance.v1",
        "task_id": "phase1-authority-join-path-policy-v3-remediation-1",
        "team": "scientific_computing",
        "role": "computational_scientist",
        "runtime_id": "/root/cycle106_authority_path_v3_impl",
        "source_operations_head": "975e20a3a2a3875b2a18b4d7e16ff14f67f3ded6",
        "rejected_v2_head": "ffcbdadbcf2c3659877f8271d08a025295a4d5bd",
        "rejected_v2_manifest_blob": "984dc11c56fcc525ca0ef8c645d01657644db0d0",
        "rejected_v2_payload_root": "e970e3f45ec1ac6644cbbeb7817c63454dc0ac37077fd02eecd220114075ccdb",
        "safety_evidence_head": "e11bb3350e4fd8f643f4ee76050b1e01ce307d47",
        "safety_manifest_blob": "b204f0ee0f98bfd7922fac64f6d56c9a07e4d417",
        "safety_result_blob": "59f423031674eae139b62b9c3e212b7c05111c16",
        "source_publication_commit": SOURCE_COMMIT,
        "branch": BRANCH,
        "commands": [meta1, meta2],
        "repository_gate": {
            "required_command": "PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -p test_*.py -v",
            "default_environment_attempt": {
                "result": "FAILED_MISSING_FASTAPI", "tests_observed": 223,
                "log": "repository-gate.stderr",
            },
            "dependency_environment_recovery": {
                "result": "PASS", "tests": 225,
                "log": "repository-gate-venv.stderr",
            },
            "exact_source_checkout_initial_attempt": {
                "result": "FAILED_INCOMPLETE_RECONSTRUCTION", "errors": 13,
                "log_retained": False,
                "disposition": "observed error count retained; log overwritten during reconstruction repair",
            },
            "exact_source_checkout_missing_research_attempt": {
                "result": "FAILED_MISSING_RESEARCH_PROTOCOL",
                "tests_observed": 39, "errors": 1,
                "log": "repository-gate-exact-missing-research.stderr",
            },
            "exact_source_checkout_final": {
                "result": "PASS", "tests": 41, "failures": 0, "errors": 0,
                "seconds": 0.203, "log": "repository-gate-exact.stderr",
                "inventory": "repository-gate-exact-checkout.json",
            },
        },
        "network_during_bounded_execution": False,
        "independent_safety_review": "NOT_STARTED_BY_THIS_ROLE",
        "metrology_review": "BLOCKED_PENDING_SAFETY",
    }


def result() -> dict[str, Any]:
    return {
        "schema_version": "project-om.cycle106-path-policy-v3-result.v1",
        "candidate_id": "C106-AUTHORITY-PATH-POLICY-V3",
        "verdict": run1["verdict"],
        "branch": BRANCH,
        "source_publication_commit": SOURCE_COMMIT,
        "summary": run1["summary"],
        "matrix": {"cases_per_run": 601, "runs": 2, "executions": 1202},
        "receipt_sha256": meta1["stdout"]["sha256"],
        "receipt_byte_identical": True,
        "closed_findings_locally": [f"C105-SAF-{number:03d}" for number in range(1, 7)],
        "implementation": {
            "candidate_commit_binding": "exact reviewed 40-lower-hex value; substitutions rejected",
            "selection_binding": "exact bytes, size, SHA-256, regular file, one link, descriptor identity before/after",
            "numeric_parser": "bounded typed JSON integer parsing; nonfinite values rejected",
            "path_boundary": "reviewed Windows-reserved characters and U+061C/U+200E/U+200F enforced at record and Git-read boundary",
        },
        "repository_gate": {"exact_checkout": "41/41 PASS", "affected_compile": "PASS"},
        "gates": {
            "candidate_created": True, "independent_safety_acceptance": False,
            "metrology_acceptance": False, "source_bodies_authenticated": "0/4",
            "raw_bodies_published": 0, "gate_promotions": 0,
            "phase1": "IN_PROGRESS",
        },
        "limitations": [
            "This is local bounded conformance, not independent Safety or Metrology acceptance.",
            "No native Windows or macOS execution was performed.",
            "The selection authority anchor remains the immutable v2 implementation commit; the v3 package is separately bound to its exact source publication commit and manifest.",
            "One incomplete-checkout diagnostic log was overwritten during repair; its observed error count and disposition are disclosed in provenance.",
        ],
        "next_required": "fresh independent exact-head Safety challenge; Metrology only after Safety pass",
    }


def result_md() -> str:
    return f"""# Cycle 106 authority path-policy v3 candidate

## Verdict

{run1['verdict']}. This is a bounded implementation candidate, not Safety or
Metrology acceptance and not a gate promotion.

## Exact execution

- source publication commit: {SOURCE_COMMIT}
- branch: {BRANCH}
- command: {meta1['command']}
- run 1: {meta1['started_at']} to {meta1['ended_at']}, {meta1['duration_ms']} ms, exit 0
- run 2: {meta2['started_at']} to {meta2['ended_at']}, {meta2['duration_ms']} ms, exit 0
- exact matrix: 601 cases/run x 2 = 1,202 executions
- receipt SHA-256: {meta1['stdout']['sha256']} for both runs; byte-identical

## Acceptance evidence

- retained v2 candidate: 500/500 per run
- retained independent Safety matrix: 83/83 per run
- new stable v3 cases: 18/18 per run
- historical trace: 482/486 with reviewed deltas 4/4
- unsafe accepts / false rejects / untyped errors / FD delta / unexpected drift:
  0 / 0 / 0 / 0 / 0
- stdout 216,068 bytes, stderr 0 bytes; both commands completed under the
  30-second and 262,144/65,536-byte bounds
- exact source-checkout repository gate: 41/41 PASS in 0.203 seconds

All six Cycle 105 findings are locally closed through exact immutable commit
binding, exact selection bytes/size/hash and descriptor identity, typed bounded
numeric parsing, and complete Windows-reserved plus U+061C/U+200E/U+200F checks
at the operational record/Git-read boundary. Historical matrices were copied
unchanged and replayed; no prior rejection was relabeled.

## Boundaries

Source bodies remain 0/4 authenticated; raw publication and promotions remain
zero; Phase 1 remains IN_PROGRESS. Fresh independent exact-head Safety review is
the next dependency. Metrology remains blocked until Safety passes.
"""


def base_payload_names() -> list[str]:
    return SOURCE_NAMES + RUN_NAMES + GATE_NAMES + [
        "finalize_candidate.py", "repository-gate-exact-checkout.json",
        "provenance.json", "result.json", "result.md",
    ]


def identities() -> dict[str, Any]:
    names = base_payload_names()
    return {
        "schema_version": "project-om.cycle106-path-policy-v3-identities.v1",
        "payload_count_excluding_this_index": len(names),
        "payloads": [identity(name) for name in names],
    }


def manifest() -> dict[str, Any]:
    names = base_payload_names() + ["artifact-identities.json"]
    payloads = [identity(name) for name in names]
    rows = [
        {"bytes": row["bytes"], "git_blob": row["git_blob"],
         "path": row["path"], "sha256": row["sha256"]}
        for row in payloads
    ]
    payload_root = hashlib.sha256(
        json.dumps(sorted(rows, key=lambda row: row["path"]),
                   separators=(",", ":"), sort_keys=True).encode("utf-8")
    ).hexdigest()
    return {
        "schema_version": "project-om.cycle106-path-policy-v3-artifact-manifest.v1",
        "candidate_id": "C106-AUTHORITY-PATH-POLICY-V3",
        "verdict": run1["verdict"],
        "source_publication_commit": SOURCE_COMMIT,
        "rejected_v2_head": "ffcbdadbcf2c3659877f8271d08a025295a4d5bd",
        "safety_evidence_head": "e11bb3350e4fd8f643f4ee76050b1e01ce307d47",
        "payload_count": len(payloads),
        "payload_root_algorithm": "sha256(canonical-json(sorted payload identity objects; keys sorted; compact separators))",
        "payload_root_sha256": payload_root,
        "payloads": payloads,
        "publication_rule": "PAYLOADS_FIRST_MANIFEST_LAST_DRAFT_PR_NO_GATE_PROMOTION",
    }


def emit(value: Any) -> None:
    if isinstance(value, str):
        sys.stdout.write(value)
    else:
        sys.stdout.write(json.dumps(value, indent=2, sort_keys=True) + "\n")


OUTPUTS = {
    "repository-gate-exact-checkout.json": checkout_inventory,
    "provenance.json": provenance,
    "result.json": result,
    "result.md": result_md,
    "artifact-identities.json": identities,
    "artifact-manifest.json": manifest,
}
if len(sys.argv) != 2 or sys.argv[1] not in OUTPUTS:
    raise SystemExit("usage: finalize_candidate.py <output-name>")
emit(OUTPUTS[sys.argv[1]]())
