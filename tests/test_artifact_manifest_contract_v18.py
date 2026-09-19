"""Cycle155 regressions for contract-v18 exact schema-key boundaries."""

from __future__ import annotations

import unittest

from src.council.artifact_manifest import (
    contract_v16_identity_fields,
    identity_entry,
    root_preimage,
    root_sha256,
    verify_manifest_contract,
)


class CallbackStr(str):
    callbacks = 0

    def _mark(self) -> None:
        type(self).callbacks += 1

    def __hash__(self):
        self._mark()
        return super().__hash__()

    def __eq__(self, other):
        self._mark()
        return super().__eq__(other)

    def __str__(self):
        self._mark()
        return super().__str__()

    def encode(self, *args, **kwargs):
        self._mark()
        return super().encode(*args, **kwargs)


PAYLOAD = {
    "bytes": 1,
    "git_blob_sha1": "1" * 40,
    "mode": "100644",
    "path": "artifacts/a.txt",
    "sha256": "2" * 64,
}


def with_subclass_key(record: dict[str, object], field: str) -> dict[str, object]:
    value = record.pop(field)
    record[CallbackStr(field)] = value
    CallbackStr.callbacks = 0
    return record


def all_subclass_keys(record: dict[str, object]) -> dict[str, object]:
    result = dict(zip((CallbackStr(key) for key in record), record.values()))
    CallbackStr.callbacks = 0
    return result


def valid_manifest() -> dict[str, object]:
    payloads = [identity_entry("artifacts/a.txt", b"a")]
    changed = [
        {key: payloads[0][key] for key in ("git_blob_sha1", "mode", "path")},
        {"git_blob_sha1": "1" * 40, "mode": "100644", "path": "src/a.py"},
    ]
    changed.sort(key=lambda entry: entry["path"])
    payload_root, payload_bytes = root_sha256(payloads)
    changed_root, changed_bytes = root_sha256(changed)
    return {
        "artifact_payload_count": 1,
        "artifact_payload_root_sha256": payload_root,
        "artifact_payloads": payloads,
        "changed_path_count": 2,
        "changed_path_root_preimage_bytes": changed_bytes,
        "changed_path_root_sha256": changed_root,
        "changed_paths": changed,
        "root_preimage_bytes": payload_bytes,
        **contract_v16_identity_fields("2" * 40, "3" * 40),
    }


class ContractV18Tests(unittest.TestCase):
    def assert_key_rejects_without_callbacks(self, function, argument) -> None:
        CallbackStr.callbacks = 0
        with self.assertRaises(TypeError):
            function(argument)
        self.assertEqual(CallbackStr.callbacks, 0)

    def test_safety_single_key_attack_rejects_in_both_root_helpers(self) -> None:
        for function in (root_preimage, root_sha256):
            with self.subTest(function=function.__name__):
                self.assert_key_rejects_without_callbacks(
                    function, [with_subclass_key(dict(PAYLOAD), "path")]
                )

    def test_metrology_all_key_attack_rejects_in_both_root_helpers(self) -> None:
        for function in (root_preimage, root_sha256):
            with self.subTest(function=function.__name__):
                self.assert_key_rejects_without_callbacks(
                    function, [all_subclass_keys(dict(PAYLOAD))]
                )

    def test_all_entries_are_key_preflighted_before_schema_inspection(self) -> None:
        entries = [dict(PAYLOAD), with_subclass_key(dict(PAYLOAD), "path")]
        entries[1]["path"] = "artifacts/b.txt"
        self.assert_key_rejects_without_callbacks(root_preimage, entries)

    def test_manifest_top_key_attack_rejects_before_callbacks(self) -> None:
        self.assert_key_rejects_without_callbacks(
            verify_manifest_contract,
            with_subclass_key(valid_manifest(), "schema_version"),
        )

    def test_manifest_payload_key_attack_rejects_before_callbacks(self) -> None:
        manifest = valid_manifest()
        with_subclass_key(manifest["artifact_payloads"][0], "path")
        self.assert_key_rejects_without_callbacks(verify_manifest_contract, manifest)

    def test_manifest_changed_key_attack_rejects_before_callbacks(self) -> None:
        manifest = valid_manifest()
        with_subclass_key(manifest["changed_paths"][0], "path")
        self.assert_key_rejects_without_callbacks(verify_manifest_contract, manifest)

    def test_valid_manifest_and_roots_remain_accepted(self) -> None:
        manifest = valid_manifest()
        result = verify_manifest_contract(manifest)
        self.assertEqual(result["artifact_payload_count"], 1)
        self.assertEqual(result["changed_path_count"], 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
