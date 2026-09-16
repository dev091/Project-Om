#!/usr/bin/env python3
"""Independent Cycle145 PR74 manifest-safety review with local fixtures."""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1] / "cycle144_brahma_contract_v11_work"
sys.path.insert(0, str(ROOT))

from src.council.artifact_manifest import (  # noqa: E402
    identity_entry,
    parse_canonical_json,
    root_sha256,
    validate_entries,
    verify_manifest_contract,
)


def entry(path: object = "a.txt") -> dict[str, object]:
    return {
        "bytes": 1,
        "git_blob_sha1": "0" * 40,
        "mode": "100644",
        "path": path,
        "sha256": "0" * 64,
    }


def manifest() -> dict[str, object]:
    payload = [identity_entry("artifacts/a.txt", b"a")]
    changed = [
        {key: payload[0][key] for key in ("git_blob_sha1", "mode", "path")},
        {"git_blob_sha1": "1" * 40, "mode": "100644", "path": "src/a.py"},
    ]
    changed.sort(key=lambda item: str(item["path"]))
    payload_root, payload_bytes = root_sha256(payload)
    changed_root, changed_bytes = root_sha256(changed)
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


rows: list[dict[str, object]] = []


def record(name: str, category: str, expected: str, operation) -> None:
    callback_count = 0
    try:
        operation()
    except (TypeError, ValueError, UnicodeError, KeyError) as exc:
        observed = "reject"
        typed = type(exc) in (TypeError, ValueError)
        exception = type(exc).__name__
    except Exception as exc:  # record, never erase unexpected exception classes
        observed = "error"
        typed = False
        exception = type(exc).__name__
    else:
        observed = "accept"
        typed = True
        exception = None
    rows.append({
        "category": category,
        "exception": exception,
        "expected": expected,
        "name": name,
        "observed": observed,
        "pass": observed == expected and typed,
        "prevalidation_callbacks": callback_count,
        "typed": typed,
    })


# Cross-platform names and Unicode display controls must fail closed.
for name, path in [
    ("windows_colon", "a:name"),
    ("windows_star", "a*name"),
    ("windows_question", "a?name"),
    ("windows_quote", 'a"name'),
    ("windows_less", "a<name"),
    ("windows_greater", "a>name"),
    ("windows_pipe", "a|name"),
    ("windows_ads_reserved", "CON::$DATA"),
    ("unicode_bidi_override", "safe\u202etxt"),
    ("unicode_isolate", "safe\u2066txt"),
    ("unicode_zero_width", "safe\u200btxt"),
]:
    record(name, "path", "reject", lambda p=path: validate_entries([entry(p)], "fixture"))

# Standard historical path/type controls should remain closed and typed.
for name, path in [
    ("empty_component", "a//b"),
    ("parent_component", "a/../b"),
    ("git_metadata", ".GiT/config"),
    ("ordinary_path", "a/b.txt"),
]:
    record(name, "control", "accept" if name == "ordinary_path" else "reject",
           lambda p=path: validate_entries([entry(p)], "fixture"))

for name, value in [("bytes_bool", True), ("bytes_float", 1.0), ("bytes_string", "1")]:
    item = entry()
    item["bytes"] = value
    record(name, "type", "reject", lambda i=item: validate_entries([i], "fixture"))

# Duplicate, omission, ordering and identity drift.
for name, mutate in [
    ("omission", lambda m: m["changed_paths"].pop(0)),
    ("duplicate", lambda m: m["changed_paths"].append(copy.deepcopy(m["changed_paths"][0]))),
    ("ordering", lambda m: m["changed_paths"].reverse()),
    ("identity", lambda m: m["artifact_payloads"][0].update(git_blob_sha1="f" * 40)),
]:
    value = copy.deepcopy(manifest())
    mutate(value)
    record(name, "manifest", "reject", lambda v=value: verify_manifest_contract(v))

# Canonical publication grammar: duplicate keys, non-finite values and lone surrogates.
record("canonical_control", "publication", "accept",
       lambda: parse_canonical_json(b'{\n  "a": 1\n}\n'))
record("duplicate_json_key", "publication", "reject",
       lambda: parse_canonical_json(b'{\n  "a": 1,\n  "a": 2\n}\n'))
record("nonfinite_nan", "publication", "reject",
       lambda: parse_canonical_json(b'{\n  "a": NaN\n}\n'))
record("lone_surrogate", "publication", "reject",
       lambda: parse_canonical_json(b'{\n  "a": "\\ud800"\n}\n'))

# Explicitly prove invalid original path rejection happens before blob hashing.
with patch("src.council.artifact_manifest.git_blob_sha1") as blob_hash:
    try:
        identity_entry("a//b", b"payload")
    except (TypeError, ValueError):
        observed = "reject"
        typed = True
    except Exception:
        observed = "error"
        typed = False
    else:
        observed = "accept"
        typed = True
    rows.append({
        "category": "prevalidation",
        "exception": None,
        "expected": "reject",
        "name": "invalid_path_before_hash",
        "observed": observed,
        "pass": observed == "reject" and typed and blob_hash.call_count == 0,
        "prevalidation_callbacks": blob_hash.call_count,
        "typed": typed,
    })

unexpected_accepts = sum(r["expected"] == "reject" and r["observed"] == "accept" for r in rows)
false_rejects = sum(r["expected"] == "accept" and r["observed"] == "reject" for r in rows)
untyped_errors = sum(not r["typed"] or r["observed"] == "error" for r in rows)
prevalidation_work = sum(int(r["prevalidation_callbacks"]) for r in rows)
result = {
    "candidate_head": "57b4dd43bd43a09cf2a8d469b7427aabbb264210",
    "false_rejects": false_rejects,
    "prevalidation_work": prevalidation_work,
    "rows": rows,
    "schema_version": "project-om.cycle145.pr74-safety-fresh.v1",
    "total": len(rows),
    "unexpected_accepts": unexpected_accepts,
    "untyped_errors": untyped_errors,
    "verdict": "PASS" if not (unexpected_accepts or false_rejects or untyped_errors or prevalidation_work) else "REJECT",
}
print(json.dumps(result, indent=2, sort_keys=True))
