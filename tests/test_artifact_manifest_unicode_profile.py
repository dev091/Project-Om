"""Regressions for the contract-v20 Unicode reserved-device profile."""

from __future__ import annotations

from hashlib import sha256
import inspect
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from src.council import artifact_manifest as manifest


class UnicodeDeviceProfileTests(unittest.TestCase):
    attacks = (
        "CO\u039d.txt",       # Greek Nu -> N
        "PR\u039d.txt",       # Greek Nu -> N
        "\u0391UX.txt",       # Greek Alpha -> A
        "\u0410UX.txt",       # Cyrillic A -> A
        "AU\u03a7.txt",       # Greek Chi -> X
        "AU\u0425.txt",       # Cyrillic Ha -> X
        "N\u054dL.txt",       # Armenian Seh -> U
        "CLOC\u039a$.txt",    # Greek Kappa -> K
        "\u0399PT1.txt",      # Greek Iota -> l
        "\u0406PT1.txt",      # Cyrillic Byelorussian-Ukrainian I -> l
    )
    case_and_mixed_script_variants = (
        "co\u039d.TxT",
        "Pr\u039d",
        "\u0391ux.bin",
        "\u0430UX.txt",
        "au\u03a7.txt",
        "Au\u0425.txt",
        "n\u054dl.txt",
        "cloc\u039a$.log",
        "\u0399pt1.txt",
        "\u0406Pt1.txt",
    )

    def assert_reserved(self, path: str) -> None:
        with self.assertRaisesRegex(ValueError, "portable reserved name"):
            manifest.identity_entry(path, b"x")

    def test_cycle156_attacks_reject(self) -> None:
        for path in self.attacks:
            with self.subTest(path=path):
                self.assert_reserved(path)

    def test_case_mixed_script_and_nested_variants_reject(self) -> None:
        for path in self.case_and_mixed_script_variants:
            with self.subTest(path=path):
                self.assert_reserved(path)
                self.assert_reserved(f"safe/{path}")

    def test_root_helpers_reject_before_canonicalization(self) -> None:
        for path in self.attacks:
            entry = {
                "bytes": 1,
                "git_blob_sha1": "1" * 40,
                "mode": "100644",
                "path": path,
                "sha256": "2" * 64,
            }
            with self.subTest(path=path):
                with self.assertRaisesRegex(ValueError, "portable reserved name"):
                    manifest.root_preimage([entry])
                with self.assertRaisesRegex(ValueError, "portable reserved name"):
                    manifest.root_sha256([entry])

    def test_benign_unicode_and_narrow_ascii_controls_remain_valid(self) -> None:
        paths = (
            "artifacts/caf\u00e9.txt",
            "artifacts/\u0394elta.txt",
            "artifacts/\u6771\u4eac.txt",
            "artifacts/corn1.txt",
            "artifacts/auxiliary.txt",
        )
        entries = [manifest.identity_entry(path, b"x") for path in paths]
        self.assertEqual([entry["path"] for entry in entries], list(paths))

    def test_valid_unicode_root_identity_is_stable(self) -> None:
        entries = [
            manifest.identity_entry("artifacts/caf\u00e9.txt", b"one"),
            manifest.identity_entry("artifacts/\u0394elta.txt", b"two"),
        ]
        first = manifest.root_sha256(entries)
        second = manifest.root_sha256(entries)
        self.assertEqual(first, second)
        self.assertEqual(len(first[0]), 64)
        self.assertGreater(first[1], 0)

    def test_repository_profile_identity_and_required_mappings(self) -> None:
        raw = manifest._DEVICE_PROFILE_PATH.read_bytes()
        self.assertEqual(len(raw), 30_724)
        self.assertEqual(
            sha256(raw).hexdigest(),
            "722d2d268509b77425a95da411696b0a276821a77810bcd8f7a34fc8ff7781ab",
        )
        self.assertEqual(len(manifest._DEVICE_PROFILE_TRANSLATION), 2_269)
        expected = {
            0x039D: "N", 0x0391: "A", 0x0410: "A", 0x03A7: "X",
            0x0425: "X", 0x054D: "U", 0x039A: "K", 0x0399: "l",
            0x0406: "l",
        }
        self.assertEqual(
            {key: manifest._DEVICE_PROFILE_TRANSLATION[key] for key in expected},
            expected,
        )

    def test_profile_drift_fails_closed_without_caller_mapping(self) -> None:
        self.assertEqual(
            tuple(inspect.signature(
                manifest._load_device_confusable_translation
            ).parameters),
            (),
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "profile.txt"
            raw = manifest._DEVICE_PROFILE_PATH.read_bytes()
            path.write_bytes(raw[:-1] + b"X")
            with patch.object(manifest, "_DEVICE_PROFILE_PATH", path):
                with self.assertRaisesRegex(RuntimeError, "SHA-256 mismatch"):
                    manifest._load_device_confusable_translation()


if __name__ == "__main__":
    unittest.main()
