"""Bounded regressions for the repository-owned device-name case policy.

These are local manifest-validation tests, not filesystem/OS behavior tests.
The seven fixtures come from the recorded Cycle155 Safety rejection.
"""

from __future__ import annotations

from hashlib import sha256
import json
import unittest

from src.council import artifact_manifest as am


REJECTED_ALIASES = (
    "\u0441on.txt", "\u0441om1.txt", "l\u0440\u04421.txt",
    "l\u03c1t1.txt", "\u03f2om1.txt", "c\u0585m1.txt", "\uab9eom1.txt",
)
VALID_PATHS = (
    "artifacts/measurement.json", "artifacts/COM10.txt", "artifacts/LPT10.txt",
    "artifacts/concept.txt", "artifacts/\u00e9chantillon.json",
    "artifacts/\u6e2c\u5b9a.json", "artifacts/\u0432\u043e\u0434\u0430.txt",
)


def raw_entry(path: str, content: bool = True) -> dict[str, object]:
    entry = {"git_blob_sha1": "1" * 40, "mode": "100644", "path": path}
    if content:
        entry.update({"bytes": 1, "sha256": "2" * 64})
    return entry


class DeviceCaseClosureTests(unittest.TestCase):
    def test_case_variants_rejected(self) -> None:
        for path in REJECTED_ALIASES:
            for variant in sorted({path, path.lower(), path.upper(), path.title(), path.casefold()}):
                with self.subTest(path=variant):
                    with self.assertRaises(ValueError):
                        am.identity_entry(variant, b"a")

    def test_nested_components_rejected(self) -> None:
        for alias in REJECTED_ALIASES:
            for path in ("artifacts/" + alias, alias + "/data.json"):
                with self.subTest(path=path):
                    with self.assertRaises(ValueError):
                        am.identity_entry(path, b"a")

    def test_payload_entry_boundary_rejected(self) -> None:
        for alias in REJECTED_ALIASES:
            with self.subTest(path=alias):
                with self.assertRaises(ValueError):
                    am.validate_entries([raw_entry(alias)], "payloads")

    def test_changed_entry_boundary_rejected(self) -> None:
        for alias in REJECTED_ALIASES:
            with self.subTest(path=alias):
                with self.assertRaises(ValueError):
                    am.validate_entries([raw_entry(alias, False)], "changed", content=False)

    def test_root_boundaries_rejected(self) -> None:
        for alias in REJECTED_ALIASES:
            for content in (True, False):
                for function in (am.root_preimage, am.root_sha256):
                    with self.subTest(path=alias, content=content, function=function.__name__):
                        with self.assertRaises(ValueError):
                            function([raw_entry(alias, content)])

    def test_closed_mapping_case_consistency(self) -> None:
        templates = {"C": "CON", "O": "CON", "M": "COM1", "P": "LPT1", "T": "LPT1"}
        for codepoint, replacement in am._DEVICE_CONFUSABLE_TRANSLATION.items():
            letter = replacement.upper()
            stem = templates[letter].replace(letter, chr(codepoint))
            for variant in sorted({stem, stem.upper(), stem.lower(), stem.title(), stem.casefold()}):
                with self.subTest(stem=variant):
                    self.assertEqual(am._reserved_device_stem(variant), templates[letter])
                    with self.assertRaises(ValueError):
                        am.identity_entry(variant + ".txt", b"a")

    def test_valid_unicode_identity_preserved(self) -> None:
        for path in VALID_PATHS:
            with self.subTest(path=path):
                entry = am.identity_entry(path, b"safe-data\n")
                self.assertEqual(entry["path"], path)
                self.assertEqual(entry["sha256"], sha256(b"safe-data\n").hexdigest())

    def test_valid_root_bytes_and_hash_preserved(self) -> None:
        entries = [raw_entry(path) for path in sorted(VALID_PATHS)]
        expected = b"".join(
            (json.dumps(entry, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
            for entry in entries
        )
        self.assertEqual(am.root_preimage(entries), expected)
        self.assertEqual(am.root_sha256(entries), (sha256(expected).hexdigest(), len(expected)))
        self.assertTrue(expected.endswith(b"\n"))


def alias_test(path: str):
    def test(self: DeviceCaseClosureTests) -> None:
        with self.assertRaises(ValueError):
            am.identity_entry(path, b"a")
    return test


for index, alias in enumerate(REJECTED_ALIASES, start=1):
    setattr(DeviceCaseClosureTests, f"test_cycle155_alias_{index:02d}", alias_test(alias))


if __name__ == "__main__":
    unittest.main(verbosity=2)
