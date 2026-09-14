#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent


def identity(name: str) -> dict[str, Any]:
    data = (ROOT / name).read_bytes()
    return {
        "path": name, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
        "git_blob": hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest(),
    }


run1 = json.loads((ROOT / "run-1.json").read_text("utf-8"))
run2 = json.loads((ROOT / "run-2.json").read_text("utf-8"))
meta1 = json.loads((ROOT / "run-1.meta.json").read_text("utf-8"))
meta2 = json.loads((ROOT / "run-2.meta.json").read_text("utf-8"))
if run1 != run2:
    raise SystemExit("receipt drift")
expected = {
    "legacy_trace": "482/486", "authorized_policy_deltas": "4/4",
    "replacement_regressions": "4/4", "resolver_tests": "10/10",
    "new_legacy_drift": 0, "unsafe_accepts": 0, "untyped_errors": 0,
    "fd_delta": 0, "policy_adjusted_matched": 500, "total": 500,
}
if any(run1["summary"].get(key) != value for key, value in expected.items()):
    raise SystemExit("acceptance summary mismatch")
if run1["verdict"] != "PASS_BOUNDED_CANDIDATE_PENDING_FRESH_EXACT_HEAD_INDEPENDENT_SAFETY":
    raise SystemExit("candidate verdict mismatch")
if any(meta["exit_code"] != 0 or meta["timed_out"] for meta in (meta1, meta2)):
    raise SystemExit("bounded run failed")
if meta1["stdout"]["sha256"] != meta2["stdout"]["sha256"]:
    raise SystemExit("stdout receipt hash drift")

provenance = {
    "schema_version": "project-om.cycle105-path-policy-v2-provenance.v1",
    "task_id": "phase1-authority-join-path-policy-v2-implementation-1",
    "team": "scientific_computing", "role": "computational_scientist",
    "runtime_id": "/root/cycle105_path_policy_v2_impl",
    "local_execution_started_at": "2026-09-14T16:07:41.254829Z",
    "execution_source_head": "434c114f6e28768302d0ca6e0844f9242b7e69c7",
    "implementation_source_commit": "b43a1a07e20558de613d6e0bbea15983bd7f7f68",
    "source_operations_head": "548ae94458e7b8c61beeef6e792fa2af567aceb8",
    "reviewed_policy_head": "cfba07523f4f2efd919858eb71001da12ead9a66",
    "reviewed_policy_blob": "8a6d6a84bd77aae63ff899a7e862df23e8f1714d",
    "source_v6_candidate_head": "a05ac6dc769885ff91b111b51978efa2e7f43377",
    "commands": [meta1, meta2],
    "network_during_execution": False,
    "independent_safety_review": "NOT_STARTED_BY_THIS_ROLE",
}
(ROOT / "provenance.json").write_text(json.dumps(provenance, indent=2, sort_keys=True) + "\n", "utf-8")

result = {
    "schema_version": "project-om.cycle105-path-policy-v2-result.v1",
    "candidate_id": "C105-AUTHORITY-PATH-POLICY-V2",
    "verdict": run1["verdict"],
    "branch": "phase1/source-body-authority-path-v2-cycle105",
    "implementation_source_commit": "b43a1a07e20558de613d6e0bbea15983bd7f7f68",
    "execution_source_head": "434c114f6e28768302d0ca6e0844f9242b7e69c7",
    "summary": run1["summary"],
    "matrix": {"cases_per_run": 500, "runs": 2, "executions": 1000},
    "receipt_sha256": meta1["stdout"]["sha256"],
    "receipt_byte_identical": True,
    "predecessor_matrix_blobs": [
        "daf968ff8d725c94827ee531412b91887c48fb6b",
        "0aa5601ac7642006c45158361e37cf0c063d237e",
    ],
    "policy": {
        "policy_id": "project-om.portable-authority-path.v2", "epoch": 2,
        "reviewed_policy_blob": "8a6d6a84bd77aae63ff899a7e862df23e8f1714d",
        "selection_blob_local": identity("policy-selection.v2.json")["git_blob"],
        "length_bounds": "REVIEW_PENDING_NOT_ACTIVATED",
    },
    "gates": {
        "candidate_created": True, "independent_safety_acceptance": False,
        "metrology_acceptance": False, "source_bodies_authenticated": "0/4",
        "raw_bodies_published": 0, "gate_promotions": 0, "phase1": "IN_PROGRESS",
    },
    "limitations": [
        "No native Windows or macOS execution was performed.",
        "The 128-byte component and 240-byte total bounds remain inactive pending complete inventory and native review.",
        "Disclosed contradictions are regression cases and are not fresh independent validation.",
    ],
    "next_required": "fresh exact-head independent Safety challenge before any Metrology review",
}
(ROOT / "result.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", "utf-8")

result_md = f"""# Cycle 105 authority path-policy v2 candidate

## Verdict

`{run1['verdict']}`. This is a bounded implementation candidate, not Safety or
Metrology acceptance and not a gate promotion.

## Exact execution

- implementation source commit: `b43a1a07e20558de613d6e0bbea15983bd7f7f68`
- execution source head: `434c114f6e28768302d0ca6e0844f9242b7e69c7`
- reviewed policy: commit `cfba07523f4f2efd919858eb71001da12ead9a66`, blob `8a6d6a84bd77aae63ff899a7e862df23e8f1714d`
- command: `PYTHONDONTWRITEBYTECODE=1 timeout 30s python3 validate_authority_join_policy_v2.py`
- run 1: {meta1['started_at']} to {meta1['ended_at']}, {meta1['duration_ms']} ms, exit 0
- run 2: {meta2['started_at']} to {meta2['ended_at']}, {meta2['duration_ms']} ms, exit 0
- exact matrix: 500 cases/run x 2 = 1,000 executions
- receipt SHA-256: `{meta1['stdout']['sha256']}` for both runs; byte-identical

## Acceptance evidence

- immutable legacy replay: **482/486**, with exactly the four reviewed historical mismatches
- separately reported authorized policy deltas: **4/4**
- append-only replacement typed rejects: **4/4**
- resolver/downgrade/identity cases: **10/10**
- policy-adjusted conformance: **500/500** per run
- new legacy drift / unsafe accepts / untyped errors / FD delta: **0 / 0 / 0 / 0**
- stdout/stderr remained within 262,144/65,536 bytes and both commands completed within 30 seconds

The two predecessor matrix blobs remain exact and were not rewritten. The fixed
selection binds the implementation source commit, policy id/epoch/blob, and the
reviewed Cycle 104 decision. Caller-selected versions, mutable refs, downgrade,
unknown higher versions, missing identity, and broken decision chains fail closed.

## Boundaries

Source bodies remain **0/4 authenticated**; raw publication and promotions remain
zero; Phase 1 remains `IN_PROGRESS`. Native Windows/macOS execution was not done.
Length bounds remain review-pending and inactive. Fresh independent exact-head
Safety review is the next dependency; Metrology remains blocked until it passes.
"""
(ROOT / "result.md").write_text(result_md, "utf-8")

source_names = [
    "acceptance-matrix.policy-v2.json", "acceptance-matrix.v7.json",
    "authority-join.v7.json", "cases.v7.json", "cycle101-fresh-cases.json",
    "path_policy_v2_cases.py", "policy-selection.v2.json",
    "portable-authority-path-policy.v2.json", "portable_authority_path_v2.py",
    "predecessor-retained-fresh31-v6.py", "predecessor-retained-fresh67-v6.py",
    "repository-authority-index.v7.json", "retained_cycle101_fresh52_v7.py",
    "retained_fresh31_v6.py", "retained_fresh67_v6.py", "retained_prior92_v6.py",
    "rights-matrix.v7.json", "v7_regressions.py",
    "validate_authority_join_policy_v2.py", "validate_authority_join_v7_core.py",
]
run_names = [
    "run-1.json", "run-1.meta.json", "run-1.stderr",
    "run-2.json", "run-2.meta.json", "run-2.stderr",
]
base_payloads = source_names + run_names + ["finalize_candidate.py", "provenance.json", "result.json", "result.md"]
identities = {
    "schema_version": "project-om.cycle105-path-policy-v2-identities.v1",
    "payload_count_excluding_this_index": len(base_payloads),
    "payloads": [identity(name) for name in base_payloads],
}
(ROOT / "artifact-identities.json").write_text(json.dumps(identities, indent=2, sort_keys=True) + "\n", "utf-8")

payload_names = base_payloads + ["artifact-identities.json"]
payloads = [identity(name) for name in payload_names]
root_rows = [{"bytes": p["bytes"], "git_blob": p["git_blob"], "path": p["path"], "sha256": p["sha256"]} for p in payloads]
payload_root = hashlib.sha256(json.dumps(sorted(root_rows, key=lambda p: p["path"]), separators=(",", ":"), sort_keys=True).encode("utf-8")).hexdigest()
manifest = {
    "schema_version": "project-om.cycle105-path-policy-v2-artifact-manifest.v1",
    "candidate_id": "C105-AUTHORITY-PATH-POLICY-V2",
    "verdict": run1["verdict"],
    "source_v6_candidate_head": "a05ac6dc769885ff91b111b51978efa2e7f43377",
    "implementation_source_commit": "b43a1a07e20558de613d6e0bbea15983bd7f7f68",
    "execution_source_head": "434c114f6e28768302d0ca6e0844f9242b7e69c7",
    "reviewed_policy_head": "cfba07523f4f2efd919858eb71001da12ead9a66",
    "reviewed_policy_blob": "8a6d6a84bd77aae63ff899a7e862df23e8f1714d",
    "payload_count": len(payloads),
    "payload_root_algorithm": "sha256(canonical-json(sorted payload identity objects; keys sorted; compact separators))",
    "payload_root_sha256": payload_root,
    "payloads": payloads,
    "publication_rule": "PAYLOADS_FIRST_MANIFEST_LAST_DRAFT_PR_NO_GATE_PROMOTION",
}
(ROOT / "artifact-manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", "utf-8")
print(json.dumps({"payload_count": len(payloads), "payload_root_sha256": payload_root, "receipt_sha256": meta1["stdout"]["sha256"]}, sort_keys=True))
