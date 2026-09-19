"""Cycle154 regressions for the contract-v17 nested-container boundary."""

from __future__ import annotations

from hashlib import sha256
import json
import unittest

from src.council.artifact_manifest import (
    identity_entry,
    root_preimage,
    root_sha256,
    validate_entries,
)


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
        return iter(
            [
                ("bytes", 1),
                ("git_blob_sha1", "1" * 40),
                ("mode", "100644"),
                ("path", "artifacts/a.txt"),
                ("sha256", "2" * 64),
            ]
        )


class CallbackDict(dict):
    callbacks = 0

    def __iter__(self):
        type(self).callbacks += 1
        return super().__iter__()

    def keys(self):
        type(self).callbacks += 1
        return super().keys()


class CallbackList(list):
    callbacks = 0

    def __iter__(self):
        type(self).callbacks += 1
        return super().__iter__()

    def __bool__(self):
        type(self).callbacks += 1
        return super().__bool__()


PAYLOAD = {
    "bytes": 1,
    "git_blob_sha1": "1" * 40,
    "mode": "100644",
    "path": "artifacts/a.txt",
    "sha256": "2" * 64,
}


class ContractV17Tests(unittest.TestCase):
    def assert_rejects_before_callbacks(self, function, argument, expected_error) -> None:
        tracked = argument[0] if type(argument) is list and argument else argument
        if hasattr(type(tracked), "callbacks"):
            type(tracked).callbacks = 0
        with self.assertRaises(expected_error):
            function(argument)
        if hasattr(type(tracked), "callbacks"):
            self.assertEqual(type(tracked).callbacks, 0)

    def test_cycle152_mapping_attacks_reject_before_callbacks(self) -> None:
        for function in (root_preimage, root_sha256):
            with self.subTest(function=function.__name__):
                self.assert_rejects_before_callbacks(
                    function, [CallbackMapping()], TypeError
                )

    def test_cycle152_pairs_attacks_reject_before_callbacks(self) -> None:
        for function in (root_preimage, root_sha256):
            with self.subTest(function=function.__name__):
                self.assert_rejects_before_callbacks(
                    function, [CallbackPairs()], TypeError
                )

    def test_validate_entries_controls_reject_without_callbacks(self) -> None:
        function = lambda value: validate_entries(value, "entries")
        for entry in (CallbackMapping(), CallbackPairs()):
            with self.subTest(entry=type(entry).__name__):
                self.assert_rejects_before_callbacks(function, [entry], TypeError)

    def test_nested_dict_subclass_rejects_before_callbacks(self) -> None:
        self.assert_rejects_before_callbacks(
            root_preimage, [CallbackDict(PAYLOAD)], TypeError
        )

    def test_outer_list_subclass_rejects_before_callbacks(self) -> None:
        self.assert_rejects_before_callbacks(
            root_preimage, CallbackList([PAYLOAD]), ValueError
        )

    def test_empty_list_rejects(self) -> None:
        with self.assertRaises(ValueError):
            root_preimage([])

    def test_valid_payload_canonicalization_is_stable(self) -> None:
        entries = [
            identity_entry("artifacts/a.txt", b"a"),
            identity_entry("artifacts/b.txt", b"bb"),
        ]
        expected = b"".join(
            (json.dumps(entry, sort_keys=True, separators=(",", ":")) + "\n").encode()
            for entry in entries
        )
        root, size = root_sha256(entries)
        self.assertEqual(root_preimage(entries), expected)
        self.assertEqual((root, size), (sha256(expected).hexdigest(), len(expected)))

    def test_valid_changed_path_canonicalization_is_stable(self) -> None:
        entries = [
            {
                "git_blob_sha1": "3" * 40,
                "mode": "100644",
                "path": "artifacts/a.txt",
            }
        ]
        expected = (
            json.dumps(entries[0], sort_keys=True, separators=(",", ":")) + "\n"
        ).encode()
        root, size = root_sha256(entries)
        self.assertEqual(root_preimage(entries), expected)
        self.assertEqual((root, size), (sha256(expected).hexdigest(), len(expected)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
