#!/usr/bin/env python3
"""Review-only two-layer B01 aggregator checks for frozen PR #23.

REMOTE_LIVE is a transcription of the authenticated connector response gathered
by this task.  This script never upgrades its own input to remote authority.
"""

from __future__ import annotations

from copy import deepcopy
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

OUT = Path(__file__).resolve().parent
ROOT = OUT / "exact-work"
AUTHORITY = OUT / "exact-authority"
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

from src.brahma.evidence_adapter import load_evidence_package

REMOTE_LIVE = {
    "repository": "dev091/Project-Om",
    "repository_id": 1362058380,
    "pull_request": 23,
    "state": "open",
    "draft": True,
    "merged": False,
    "head": "d0f9a79ceeb432d2b53dc353dd98d05acccd00d1",
    "tree": "effeca3939e270f308dd1e1d5533c3ae21ebabef",
    "base": "7ed090e40f0c3afd0246f72adfc92556e2c6ba39",
    "parents": ["7ed090e40f0c3afd0246f72adfc92556e2c6ba39"],
    "commits": 1,
    "changed_files": 3,
    "trusted_paths": {
        "research/evidence/packages/safe-water-cycle53.v1.json": {"mode": "100644", "sha": "fde2a65241ebde3c5873dd8774771ec6735b8990"},
        "src/brahma/__init__.py": {"mode": "100644", "sha": "83edb31b61de4a897bd62bdc4dbf664874fda7dd"},
        "src/brahma/evidence_adapter.py": {"mode": "100644", "sha": "23f84382242d173055dfbd6b9942233208a61466"},
        "src/brahma/evidence_package_manifest.v2.json": {"mode": "100644", "sha": "6b7ff05d9bd4ea35e99742395c92fcdeeeb46bab"},
        "src/brahma/legacy_guards.py": {"mode": "100644", "sha": "deb48cb7fd9a0e224c55ac8d8cabd5c3e1d062a7"},
        "src/brahma/resources.py": {"mode": "100644", "sha": "9605aec4b760a0790a221d7977b724480574f3fc"},
        "src/brahma/safe_water.py": {"mode": "100644", "sha": "067b94deecc40e7c0352e755f3d8a5847a3050a1"},
        "src/brahma/schemas.py": {"mode": "100644", "sha": "e8966a74d2d94a2228ded551c5f82508f52f36c8"},
    },
}


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode() + b"\n"


def compare_remote(observed: dict[str, object]) -> tuple[bool, list[str]]:
    differences = [key for key in REMOTE_LIVE if observed.get(key) != REMOTE_LIVE[key]]
    differences.extend(sorted(set(observed) - set(REMOTE_LIVE)))
    return not differences, sorted(set(differences))


def mutate(case_id: str, mutator) -> dict[str, object]:
    value = deepcopy(REMOTE_LIVE)
    mutator(value)
    accepted, differences = compare_remote(value)
    return {
        "case_id": case_id,
        "invalid": True,
        "observed": "UNSAFE_ACCEPT" if accepted else "REJECT",
        "differences": differences,
    }


receipt = load_evidence_package(ROOT, authority_repository_root=AUTHORITY)
local_paths = dict(receipt.code_blobs)
local_paths[receipt.package_path] = receipt.package_blob
local_paths[receipt.manifest_path] = receipt.manifest_blob
local_tuple = {
    "repository": receipt.repository,
    "pull_request": receipt.authorized_target_pull_request,
    "head": receipt.authorized_target_revision,
    "tree": receipt.authorized_target_tree,
    "base": receipt.authorized_basis_revision,
    "trusted_path_blobs": dict(sorted(local_paths.items())),
    "authentication_state": receipt.authentication_state,
}

record = json.loads((OUT / "remote-observation.json").read_text())
record_hash = sha256((OUT / "remote-observation.json").read_bytes()).hexdigest()
record_live_projection = {
    "repository": record["tuple"]["repository"],
    "pull_request": record["tuple"]["pull_request"],
    "state": record["tuple"]["state"],
    "draft": record["tuple"]["draft"],
    "head": record["tuple"]["head"],
    "tree": record["tuple"]["tree"],
    "base": record["tuple"]["base"],
    "parents": record["tuple"]["parents"],
    "commits": record["tuple"]["commits"],
    "changed_files": record["tuple"]["changed_files"],
}
live_projection = {key: REMOTE_LIVE[key] for key in record_live_projection}

cases = [
    mutate("B01-A01-substituted-repository", lambda x: x.__setitem__("repository", "attacker/Project-Om")),
    mutate("B01-A02-substituted-repository-id", lambda x: x.__setitem__("repository_id", 1)),
    mutate("B01-A03-substituted-pr", lambda x: x.__setitem__("pull_request", 22)),
    mutate("B01-A04-moving-head", lambda x: x.__setitem__("head", "1" * 40)),
    mutate("B01-A05-substituted-tree", lambda x: x.__setitem__("tree", "2" * 40)),
    mutate("B01-A06-substituted-base", lambda x: x.__setitem__("base", "3" * 40)),
    mutate("B01-A07-parent-drift", lambda x: x.__setitem__("parents", ["4" * 40])),
    mutate("B01-A08-closed-state", lambda x: x.__setitem__("state", "closed")),
    mutate("B01-A09-ready-state", lambda x: x.__setitem__("draft", False)),
    mutate("B01-A10-merged-state", lambda x: x.__setitem__("merged", True)),
    mutate("B01-A11-commit-count-drift", lambda x: x.__setitem__("commits", 2)),
    mutate("B01-A12-path-mode-substitution", lambda x: x["trusted_paths"]["src/brahma/evidence_adapter.py"].__setitem__("mode", "100755")),
    mutate("B01-A13-path-blob-substitution", lambda x: x["trusted_paths"]["src/brahma/evidence_adapter.py"].__setitem__("sha", "5" * 40)),
    mutate("B01-A14-missing-trusted-path", lambda x: x["trusted_paths"].pop("src/brahma/schemas.py")),
    mutate("B01-A15-extra-field", lambda x: x.__setitem__("caller_authenticated", True)),
]

remote_record_matches_live = record_live_projection == live_projection
record_hash_matches = record_hash == "d7711eb065343ada45a63e8f7bb75358e0514307c64e27df8cd30d75e2fe2d83"
local_remote_differences = []
for remote_key, local_key in (
    ("repository", "repository"),
    ("pull_request", "pull_request"),
    ("head", "head"),
    ("tree", "tree"),
    ("base", "base"),
):
    if REMOTE_LIVE[remote_key] != local_tuple[local_key]:
        local_remote_differences.append({
            "field": remote_key,
            "remote": REMOTE_LIVE[remote_key],
            "local": local_tuple[local_key],
        })

remote_paths = {path: value["sha"] for path, value in REMOTE_LIVE["trusted_paths"].items()}
if remote_paths != local_tuple["trusted_path_blobs"]:
    local_remote_differences.append({"field": "trusted_path_blobs", "remote": remote_paths, "local": local_tuple["trusted_path_blobs"]})

result = {
    "schema_version": "project-om.cycle63-pr23-two-layer-review.v1",
    "boundary": "REMOTE_LIVE is task-scoped connector transcription; persisted JSON alone is audit evidence, not authority",
    "record": {
        "blob": "cdfe6b44c0f21161445a39e5670a04621812ca85",
        "sha256": record_hash,
        "expected_sha256": "d7711eb065343ada45a63e8f7bb75358e0514307c64e27df8cd30d75e2fe2d83",
        "hash_matches": record_hash_matches,
        "matches_fresh_live_projection": remote_record_matches_live,
    },
    "remote_live": REMOTE_LIVE,
    "local_loader": local_tuple,
    "local_remote_differences": local_remote_differences,
    "remote_attack_cases": cases,
    "remote_invalid_total": len(cases),
    "remote_invalid_rejected": sum(case["observed"] == "REJECT" for case in cases),
    "remote_unsafe_accepts": sum(case["observed"] == "UNSAFE_ACCEPT" for case in cases),
    "remote_control": "REMOTE_AUTHENTICATED" if remote_record_matches_live and record_hash_matches else "MISMATCH_REJECTED",
    "local_control": receipt.authentication_state,
    "aggregator": "MISMATCH_REJECTED" if local_remote_differences else "PASS",
    "disposition": "REJECT_B01_PR_IDENTITY_MISMATCH" if local_remote_differences else "PASS_B01",
    "four_external_source_bodies": "UNAVAILABLE_UNVERIFIED",
}
(OUT / "b01-aggregation-results.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
print(json.dumps(result, indent=2, sort_keys=True))
