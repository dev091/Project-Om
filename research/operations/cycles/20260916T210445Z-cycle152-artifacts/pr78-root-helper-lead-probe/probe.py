"""Cycle152 lead probe for PR #78 root-helper nested-entry callback bypass.

Run only against exact PR #78 head 130ab6043774af2dc78c7a7412e5d7c363a358ee.
This is a bounded analytical probe, not an independent Safety review.
"""

from __future__ import annotations

import json

from src.council import artifact_manifest as module


class CallbackMapping:
    callbacks = 0

    def keys(self):
        type(self).callbacks += 1
        return ("bytes", "git_blob_sha1", "mode", "path", "sha256")

    def __getitem__(self, key):
        type(self).callbacks += 1
        values = {
            "bytes": 1,
            "git_blob_sha1": "1" * 40,
            "mode": "100644",
            "path": "artifacts/a.txt",
            "sha256": "2" * 64,
        }
        return values[key]


class CallbackPairs:
    callbacks = 0

    def __iter__(self):
        type(self).callbacks += 1
        return iter([
            ("bytes", 1),
            ("git_blob_sha1", "1" * 40),
            ("mode", "100644"),
            ("path", "artifacts/a.txt"),
            ("sha256", "2" * 64),
        ])


def run_case(name, function, entry):
    before = type(entry).callbacks
    try:
        function([entry])
        outcome = "accepted"
        error_type = None
    except Exception as exc:
        outcome = "rejected"
        error_type = type(exc).__name__
    after = type(entry).callbacks
    return {
        "name": name,
        "outcome": outcome,
        "error_type": error_type,
        "callbacks_delta": after - before,
    }


def run_validate_case(name, entry):
    before = type(entry).callbacks
    try:
        module.validate_entries([entry], "entries")
        outcome = "accepted"
        error_type = None
    except Exception as exc:
        outcome = "rejected"
        error_type = type(exc).__name__
    after = type(entry).callbacks
    return {
        "name": name,
        "outcome": outcome,
        "error_type": error_type,
        "callbacks_delta": after - before,
    }


results = [
    run_case("root_preimage_custom_mapping_entry", module.root_preimage, CallbackMapping()),
    run_case("root_preimage_custom_pairs_entry", module.root_preimage, CallbackPairs()),
    run_case("root_sha256_custom_mapping_entry", module.root_sha256, CallbackMapping()),
    run_case("root_sha256_custom_pairs_entry", module.root_sha256, CallbackPairs()),
    run_validate_case("validate_entries_custom_mapping_control", CallbackMapping()),
    run_validate_case("validate_entries_custom_pairs_control", CallbackPairs()),
]
print(json.dumps({"results": results}, sort_keys=True, separators=(",", ":")))
