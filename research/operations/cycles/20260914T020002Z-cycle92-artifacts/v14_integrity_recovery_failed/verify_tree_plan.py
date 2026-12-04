#!/usr/bin/env python3
"""Offline structural verifier for the Cycle92 direct-blob tree plan.

This intentionally does not fetch or decode any binary object. Object existence is
frozen in object-evidence.json and is a separate mandatory publication predicate.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load(name: str) -> dict:
    with (ROOT / name).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def keyed(entries: list[dict]) -> dict[str, dict]:
    assert len(entries) == len({row["path"] for row in entries}), "duplicate path"
    return {row["path"]: row for row in entries}


manifest = load("manifest-declared.json")
old = load("old-v14-tree.json")
plan = load("tree-plan.json")
objects = load("object-evidence.json")

expected = keyed(manifest["entries"])
observed_old = keyed(old["entries"])
assert len(expected) == 16
assert set(expected) == set(observed_old)

old_mismatches = []
for path in sorted(expected):
    exp, obs = expected[path], observed_old[path]
    fields = [field for field in ("mode", "type", "sha", "bytes") if exp[field] != obs[field]]
    if fields:
        old_mismatches.append({"path": path, "fields": fields})

assert old_mismatches == [
    {"path": "source-safety.tar.gz", "fields": ["sha", "bytes"]},
    {"path": "source-v13.tar.gz", "fields": ["sha", "bytes"]},
]

prefix = plan["target_prefix"] + "/"
payload_rows = [row for row in plan["tree_elements"] if row["path"] != plan["manifest_entry"]["path"]]
assert len(payload_rows) == 16
proposed = keyed([
    {"path": row["path"].removeprefix(prefix), "mode": row["mode"], "type": row["type"], "sha": row["sha"]}
    for row in payload_rows
])
assert set(proposed) == set(expected)
for path in expected:
    for field in ("mode", "type", "sha"):
        assert proposed[path][field] == expected[path][field]

assert plan["manifest_entry"]["sha"] == manifest["source_manifest_blob"]
assert len(plan["tree_elements"]) == 17
assert objects["reachable_and_size_correlated_via_frozen_v14_tree"] == 14
assert objects["missing_git_blob_api_404"] == 2
assert not plan["preconditions"]["all_referenced_objects_exist"]
assert not plan["executable"]
assert plan["decision"] == "FAIL_CLOSED_DO_NOT_CALL_CREATE_TREE"

print(json.dumps({
    "schema_version": "project-om.tree-plan-verification.v1",
    "old_tree_identity_matches": 14,
    "old_tree_identity_total": 16,
    "old_tree_mismatches": old_mismatches,
    "proposed_structural_matches": 16,
    "proposed_structural_total": 16,
    "manifest_binding": "1/1",
    "git_objects_confirmed": 14,
    "git_objects_required": 16,
    "publication_permitted": False,
    "decision": "FAIL_CLOSED_MISSING_REQUIRED_GIT_OBJECTS",
}, sort_keys=True, separators=(",", ":")))
