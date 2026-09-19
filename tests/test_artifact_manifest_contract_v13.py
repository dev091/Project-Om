"""Cycle146 portable-name, Unicode and canonical-JSON regressions."""

from __future__ import annotations

import copy
import json
import unittest
from unittest.mock import patch

from src.council.artifact_manifest import (
    identity_entry,
    parse_canonical_json,
    root_sha256,
    validate_entries,
    verify_manifest_contract,
)


class ArtifactManifestContractV13Tests(unittest.TestCase):
    @staticmethod
    def _entry(path: str) -> dict[str, object]:
        return {"bytes": 1, "git_blob_sha1": "0" * 40, "mode": "100644",
                "path": path, "sha256": "0" * 64}

    @staticmethod
    def _manifest() -> dict[str, object]:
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

    def test_cycle145_portable_names_reject(self) -> None:
        bad_paths = {
            "windows_colon": "a:name", "windows_star": "a*name",
            "windows_question": "a?name", "windows_quote": 'a"name',
            "windows_less": "a<name", "windows_greater": "a>name",
            "windows_pipe": "a|name", "windows_ads_reserved": "CON::$DATA",
        }
        for name, path in bad_paths.items():
            with self.subTest(name=name), self.assertRaises(ValueError):
                validate_entries([self._entry(path)], "fixture")

    def test_bidi_and_default_ignorable_unicode_reject(self) -> None:
        bad_paths = {
            "bidi_override": "safe\u202etxt", "isolate": "safe\u2066txt",
            "zero_width": "safe\u200btxt", "arabic_letter_mark": "safe\u061ctxt",
            "word_joiner": "safe\u2060txt", "variation_selector": "safe\ufe0ftxt",
        }
        for name, path in bad_paths.items():
            with self.subTest(name=name), self.assertRaises(ValueError):
                validate_entries([self._entry(path)], "fixture")

    def test_invalid_paths_reject_before_blob_hash(self) -> None:
        for path in ("a:name", "safe\u202etxt", "CON::$DATA"):
            with self.subTest(path=repr(path)):
                with patch("src.council.artifact_manifest.git_blob_sha1") as blob_hash:
                    with self.assertRaises(ValueError):
                        identity_entry(path, b"payload")
                    blob_hash.assert_not_called()

    def test_nonfinite_json_constants_reject(self) -> None:
        for token in (b"NaN", b"Infinity", b"-Infinity"):
            raw = b'{\n  "a": ' + token + b"\n}\n"
            with self.subTest(token=token), self.assertRaises(ValueError):
                parse_canonical_json(raw)

    def test_lone_surrogate_is_stable_typed_error(self) -> None:
        with self.assertRaises(ValueError) as raised:
            parse_canonical_json(b'{\n  "a": "\\ud800"\n}\n')
        self.assertNotIsInstance(raised.exception, UnicodeError)

    def test_canonical_control_accepts(self) -> None:
        raw = b'{\n  "a": 1\n}\n'
        self.assertEqual(parse_canonical_json(raw), {"a": 1})
        self.assertEqual(json.dumps({"a": 1}, sort_keys=True), '{"a": 1}')

    def test_exact_cycle145_27_case_matrix_and_zero_callbacks(self) -> None:
        invalid_paths = [
            "a:name", "a*name", "a?name", 'a"name', "a<name", "a>name",
            "a|name", "CON::$DATA", "safe\u202etxt", "safe\u2066txt", "safe\u200btxt",
        ]
        for path in invalid_paths:
            with self.subTest(path=repr(path)):
                with patch("src.council.artifact_manifest.git_blob_sha1") as blob_hash:
                    with self.assertRaises(ValueError):
                        identity_entry(path, b"payload")
                    blob_hash.assert_not_called()

        for path in ("a//b", "a/../b", ".GiT/config"):
            with self.subTest(control=path), self.assertRaises(ValueError):
                validate_entries([self._entry(path)], "fixture")
        self.assertEqual(
            validate_entries([self._entry("a/b.txt")], "fixture")[0]["path"],
            "a/b.txt",
        )

        for value in (True, 1.0, "1"):
            item = self._entry("a.txt")
            item["bytes"] = value
            with self.subTest(bytes_value=repr(value)), self.assertRaises(TypeError):
                validate_entries([item], "fixture")

        mutations = [
            lambda manifest: manifest["changed_paths"].pop(0),
            lambda manifest: manifest["changed_paths"].append(
                copy.deepcopy(manifest["changed_paths"][0])
            ),
            lambda manifest: manifest["changed_paths"].reverse(),
            lambda manifest: manifest["artifact_payloads"][0].update(
                git_blob_sha1="f" * 40
            ),
        ]
        for mutate in mutations:
            value = copy.deepcopy(self._manifest())
            mutate(value)
            with self.assertRaises(ValueError):
                verify_manifest_contract(value)

        self.assertEqual(parse_canonical_json(b'{\n  "a": 1\n}\n'), {"a": 1})
        for raw in (
            b'{\n  "a": 1,\n  "a": 2\n}\n',
            b'{\n  "a": NaN\n}\n',
            b'{\n  "a": "\\ud800"\n}\n',
        ):
            with self.assertRaises(ValueError):
                parse_canonical_json(raw)

        with patch("src.council.artifact_manifest.git_blob_sha1") as blob_hash:
            with self.assertRaises(ValueError):
                identity_entry("a//b", b"payload")
            blob_hash.assert_not_called()


if __name__ == "__main__":
    unittest.main(verbosity=2)
