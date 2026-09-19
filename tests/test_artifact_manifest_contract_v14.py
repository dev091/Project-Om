"""Cycle147 exact-type, surrogate, noncharacter and device-name regressions."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.council.artifact_manifest import (
    git_blob_sha1,
    identity_entry,
    parse_canonical_json,
    validate_entries,
)


class _CallbackBytes(bytes):
    callbacks = 0

    def __len__(self) -> int:
        type(self).callbacks += 1
        return super().__len__()


class _CallbackStr(str):
    callbacks = 0

    def __len__(self) -> int:
        type(self).callbacks += 1
        return super().__len__()


class ArtifactManifestContractV14Tests(unittest.TestCase):
    @staticmethod
    def _entry(path: object = "a.txt") -> dict[str, object]:
        return {
            "bytes": 1,
            "git_blob_sha1": "0" * 40,
            "mode": "100644",
            "path": path,
            "sha256": "0" * 64,
        }

    def test_superscript_windows_device_aliases_reject(self) -> None:
        for alias in ("COM\u00b9", "COM\u00b2", "COM\u00b3", "LPT\u00b9", "LPT\u00b2", "LPT\u00b3"):
            with self.subTest(alias=alias), self.assertRaises(ValueError):
                validate_entries([self._entry(f"{alias}.txt")], "fixture")

    def test_unicode_noncharacters_reject(self) -> None:
        for codepoint in (0xFDD0, 0xFDEF, 0xFFFE, 0xFFFF, 0x1FFFE, 0x1FFFF):
            with self.subTest(codepoint=f"U+{codepoint:04X}"), self.assertRaises(ValueError):
                validate_entries(
                    [self._entry(f"safe{chr(codepoint)}.txt")],
                    "fixture",
                )

    def test_direct_surrogates_reject_before_blob_hash(self) -> None:
        for codepoint in (0xD800, 0xDFFF):
            with self.subTest(codepoint=f"U+{codepoint:04X}"):
                with patch("src.council.artifact_manifest.git_blob_sha1") as blob_hash:
                    with self.assertRaises(ValueError):
                        identity_entry(f"safe{chr(codepoint)}.txt", b"payload")
                    blob_hash.assert_not_called()

    def test_exact_path_and_blob_types_reject_without_callbacks(self) -> None:
        _CallbackBytes.callbacks = 0
        with self.assertRaises(TypeError):
            identity_entry("a.txt", _CallbackBytes(b"a"))
        self.assertEqual(_CallbackBytes.callbacks, 0)

        _CallbackBytes.callbacks = 0
        with self.assertRaises(TypeError):
            git_blob_sha1(_CallbackBytes(b"a"))
        self.assertEqual(_CallbackBytes.callbacks, 0)

        _CallbackStr.callbacks = 0
        with self.assertRaises(TypeError):
            identity_entry(_CallbackStr("a.txt"), b"a")
        self.assertEqual(_CallbackStr.callbacks, 0)

        _CallbackBytes.callbacks = 0
        with self.assertRaises(TypeError):
            parse_canonical_json(_CallbackBytes(b'{\n  "a": 1\n}\n'))
        self.assertEqual(_CallbackBytes.callbacks, 0)

    def test_canonical_and_nonfinite_publication_cases(self) -> None:
        self.assertEqual(parse_canonical_json(b'{\n  "a": 1\n}\n'), {"a": 1})
        for raw in (
            b'{\n  "a": NaN\n}\n',
            b'{\n  "a": Infinity\n}\n',
            b'{\n  "a": -Infinity\n}\n',
            b'{\n  "a": "\\ud800"\n}\n',
        ):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                parse_canonical_json(raw)

    def test_ordinary_portable_path_control_accepts(self) -> None:
        validated = validate_entries(
            [self._entry("docs/safe-file_1.txt")],
            "fixture",
        )
        self.assertEqual(validated[0]["path"], "docs/safe-file_1.txt")


if __name__ == "__main__":
    unittest.main(verbosity=2)
