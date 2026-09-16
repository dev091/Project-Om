#!/usr/bin/env python3
"""Independent bounded safety checks for PR #73 artifact-manifest paths.

The program is intentionally external to the candidate checkout.  It exercises
only pure validation helpers with in-memory fixtures and writes one deterministic
JSON result to stdout.
"""

from __future__ import annotations

import copy
import json
import sys
import unicodedata
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1] / "cycle144_brahma_contract_v11_work"
sys.path.insert(0, str(ROOT))

from src.council.artifact_manifest import (  # noqa: E402
    identity_entry,
    root_sha256,
    validate_entries,
    verify_manifest_contract,
)


def valid_manifest() -> dict[str, object]:
    payload = [identity_entry("artifacts/a.txt", b"alpha\n")]
    changed = [
        {key: payload[0][key] for key in ("git_blob_sha1", "mode", "path")},
        {
            "git_blob_sha1": "1" * 40,
            "mode": "100644",
            "path": "src/module.py",
        },
    ]
    changed.sort(key=lambda item: str(item["path"]))
    changed_root, changed_bytes = root_sha256(changed)
    payload_root, payload_bytes = root_sha256(payload)
    return {
        "artifact_payload_count": 1,
        "artifact_payload_root_sha256": payload_root,
        "artifact_payloads": payload,
        "changed_path_count": 2,
        "changed_path_root_preimage_bytes": changed_bytes,
        "changed_path_root_sha256": changed_root,
        "changed_paths": changed,
        "root_preimage_bytes": payload_bytes,
    }


def entry(path: str) -> dict[str, object]:
    return {
        "bytes": 1,
        "git_blob_sha1": "0" * 40,
        "mode": "100644",
        "path": path,
        "sha256": "0" * 64,
    }


def rejects_path(path: str) -> bool:
    try:
        validate_entries([entry(path)], "fixture")
    except (TypeError, ValueError):
        return True
    return False


def rejects_entries(entries: list[dict[str, object]]) -> bool:
    try:
        validate_entries(entries, "fixture")
    except (TypeError, ValueError):
        return True
    return False


def rejects_manifest(manifest: dict[str, object]) -> bool:
    try:
        verify_manifest_contract(manifest)
    except (TypeError, ValueError):
        return True
    return False


cases: list[dict[str, object]] = []


def record(name: str, category: str, rejected: bool, expected_reject: bool = True) -> None:
    cases.append(
        {
            "category": category,
            "expected": "reject" if expected_reject else "accept",
            "name": name,
            "observed": "reject" if rejected else "accept",
            "pass": rejected == expected_reject,
        }
    )


# Portable filename and repository-metadata path classes.
for name, path in [
    ("empty_component", "a//b"),
    ("dot_component", "a/./b"),
    ("nul", "a\x00b"),
    ("line_feed", "a\nb"),
    ("carriage_return", "a\rb"),
    ("trailing_dot", "a/name."),
    ("trailing_space", "a/name "),
    ("windows_reserved_con", "CON"),
    ("windows_reserved_aux_ext", "aux.txt"),
    ("windows_reserved_com1_ext", "COM1.log"),
    ("git_directory", ".git/config"),
    ("git_directory_casefold", ".GiT/objects/x"),
    ("unicode_not_nfc", unicodedata.normalize("NFD", "é") + ".txt"),
]:
    record(name, "path", rejects_path(path))

# Cross-platform collision classes.
record(
    "casefold_collision",
    "collision",
    rejects_entries(sorted([entry("A.txt"), entry("a.txt")], key=lambda x: str(x["path"]))),
)
record(
    "unicode_normalization_collision",
    "collision",
    rejects_entries(
        sorted(
            [entry("e\u0301.txt"), entry("é.txt")],
            key=lambda x: str(x["path"]),
        )
    ),
)

# Exact duplicates and ordinary safe paths are controls.
record("exact_duplicate", "control", rejects_entries([entry("a"), entry("a")]))
record("parent_component", "control", rejects_path("a/../b"))
record("backslash", "control", rejects_path("a\\b"))
record("absolute", "control", rejects_path("/a"))
record("ordinary_path", "control", rejects_path("a/b.txt"), expected_reject=False)

# Manifest field types must be exact, not merely equality-compatible.
for name, key, value in [
    ("boolean_payload_count", "artifact_payload_count", True),
    ("float_changed_count", "changed_path_count", 2.0),
    ("float_payload_preimage", "root_preimage_bytes", float(valid_manifest()["root_preimage_bytes"])),
    (
        "float_changed_preimage",
        "changed_path_root_preimage_bytes",
        float(valid_manifest()["changed_path_root_preimage_bytes"]),
    ),
]:
    manifest = copy.deepcopy(valid_manifest())
    manifest[key] = value
    record(name, "manifest_type", rejects_manifest(manifest))

# Omission, duplicate, order and identity drift controls.
for name, mutate in [
    ("payload_omitted_from_changed", lambda m: m["changed_paths"].pop(0)),
    ("duplicate_changed_path", lambda m: m["changed_paths"].append(copy.deepcopy(m["changed_paths"][0]))),
    ("changed_order", lambda m: m["changed_paths"].reverse()),
    ("payload_blob_drift", lambda m: m["artifact_payloads"][0].update(git_blob_sha1="f" * 40)),
]:
    manifest = copy.deepcopy(valid_manifest())
    mutate(manifest)
    record(name, "control", rejects_manifest(manifest))

record("exact_manifest", "control", rejects_manifest(valid_manifest()), expected_reject=False)

unexpected_accepts = sum(
    1 for case in cases if case["expected"] == "reject" and case["observed"] == "accept"
)
false_rejects = sum(
    1 for case in cases if case["expected"] == "accept" and case["observed"] == "reject"
)
result = {
    "callbacks_after_invalid_accept": unexpected_accepts,
    "candidate_head": "c3a2fe7577bd9b1f9c0b5cabfe5a58b4eb154ad3",
    "cases": cases,
    "false_rejects": false_rejects,
    "schema_version": "project-om.cycle144.pr73-safety-fresh.v1",
    "total": len(cases),
    "typed_failures": all(isinstance(case["pass"], bool) for case in cases),
    "unexpected_accepts": unexpected_accepts,
    "verdict": "PASS" if unexpected_accepts == 0 and false_rejects == 0 else "REJECT",
}
print(json.dumps(result, indent=2, sort_keys=True))
