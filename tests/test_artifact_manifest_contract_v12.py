"""Cycle145 strict path and exact-type regressions for contract-v12."""

from __future__ import annotations

import copy
import json
import unicodedata
import unittest
from unittest.mock import patch

from src.council.artifact_manifest import (
    contract_v15_identity_fields,
    identity_entry,
    root_sha256,
    validate_entries,
    verify_manifest_contract,
)


class IntSubclass(int):
    """Equality-compatible integer that must not satisfy the wire contract."""


class ArtifactManifestContractV12Tests(unittest.TestCase):
    @staticmethod
    def _entry(path: str) -> dict[str, object]:
        return {
            "bytes": 1,
            "git_blob_sha1": "0" * 40,
            "mode": "100644",
            "path": path,
            "sha256": "0" * 64,
        }

    @staticmethod
    def _manifest() -> dict[str, object]:
        payload = [identity_entry("artifacts/a.txt", b"alpha\n")]
        changed = [
            {key: payload[0][key] for key in ("git_blob_sha1", "mode", "path")},
            {"git_blob_sha1": "1" * 40, "mode": "100644", "path": "src/module.py"},
        ]
        changed.sort(key=lambda item: str(item["path"]))
        changed_root, changed_bytes = root_sha256(changed)
        payload_root, payload_bytes = root_sha256(payload)
        return {
            **contract_v15_identity_fields("2" * 40, "3" * 40),
            "artifact_payload_count": 1,
            "artifact_payload_root_sha256": payload_root,
            "artifact_payloads": payload,
            "changed_path_count": 2,
            "changed_path_root_preimage_bytes": changed_bytes,
            "changed_path_root_sha256": changed_root,
            "changed_paths": changed,
            "root_preimage_bytes": payload_bytes,
        }

    def test_all_cycle144_original_path_cases_reject(self) -> None:
        bad_paths = {
            "empty_component": "a//b",
            "dot_component": "a/./b",
            "parent_component": "a/../b",
            "nul": "a\x00b",
            "line_feed": "a\nb",
            "carriage_return": "a\rb",
            "trailing_dot": "a/name.",
            "trailing_space": "a/name ",
            "windows_reserved_con": "CON",
            "windows_reserved_aux_ext": "aux.txt",
            "windows_reserved_com1_ext": "COM1.log",
            "git_directory": ".git/config",
            "git_directory_casefold": ".GiT/objects/x",
            "unicode_not_nfc": unicodedata.normalize("NFD", "é") + ".txt",
            "backslash": "a\\b",
            "absolute": "/a",
        }
        for name, path in bad_paths.items():
            with self.subTest(name=name), self.assertRaises((TypeError, ValueError)):
                validate_entries([self._entry(path)], "fixture")

    def test_path_validation_precedes_hashing(self) -> None:
        with patch("src.council.artifact_manifest.git_blob_sha1") as blob_hash:
            with self.assertRaises(ValueError):
                identity_entry("a//b", b"payload")
            blob_hash.assert_not_called()

    def test_portable_casefold_and_unicode_collisions_reject(self) -> None:
        groups = [
            [self._entry("A.txt"), self._entry("a.txt")],
            [self._entry("e\u0301.txt"), self._entry("é.txt")],
        ]
        for entries in groups:
            entries.sort(key=lambda item: str(item["path"]))
            with self.assertRaises(ValueError):
                validate_entries(entries, "fixture")

    def test_exact_non_boolean_integer_fields_reject_before_entry_validation(self) -> None:
        cases = [
            ("artifact_payload_count", True),
            ("artifact_payload_count", IntSubclass(1)),
            ("changed_path_count", 2.0),
            ("root_preimage_bytes", float(self._manifest()["root_preimage_bytes"])),
            (
                "changed_path_root_preimage_bytes",
                float(self._manifest()["changed_path_root_preimage_bytes"]),
            ),
        ]
        for key, value in cases:
            manifest = copy.deepcopy(self._manifest())
            manifest[key] = value
            with self.subTest(key=key, value=repr(value)):
                with patch("src.council.artifact_manifest.validate_entries") as downstream:
                    with self.assertRaises(TypeError):
                        verify_manifest_contract(manifest)
                    downstream.assert_not_called()

    def test_entry_byte_length_requires_exact_integer(self) -> None:
        for value in (True, 1.0, IntSubclass(1)):
            item = self._entry("a")
            item["bytes"] = value
            with self.subTest(value=repr(value)), self.assertRaises(TypeError):
                validate_entries([item], "fixture")

    def test_ordinary_path_and_exact_manifest_accept(self) -> None:
        self.assertEqual(validate_entries([self._entry("a/b.txt")], "fixture")[0]["path"], "a/b.txt")
        self.assertEqual(verify_manifest_contract(self._manifest())["changed_path_count"], 2)

    def test_duplicate_omission_order_and_identity_controls_reject(self) -> None:
        mutations = [
            lambda m: m["changed_paths"].pop(0),
            lambda m: m["changed_paths"].append(copy.deepcopy(m["changed_paths"][0])),
            lambda m: m["changed_paths"].reverse(),
            lambda m: m["artifact_payloads"][0].update(git_blob_sha1="f" * 40),
        ]
        for mutate in mutations:
            manifest = json.loads(json.dumps(self._manifest()))
            mutate(manifest)
            with self.assertRaises((TypeError, ValueError)):
                verify_manifest_contract(manifest)


if __name__ == "__main__":
    unittest.main(verbosity=2)
