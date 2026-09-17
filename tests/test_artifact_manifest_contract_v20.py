"""Contract-v20 regressions for the pinned Unicode security profile.

These tests exercise repository identity validation only.  They do not claim
filesystem equivalence, scientific acceptance, or Unicode spoofing protection
outside the reserved-device-name boundary.
"""

from __future__ import annotations

from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from src.council import artifact_manifest as am


CYCLE156_ALIASES = (
    "CO\u039d.txt", "PR\u039d.txt", "\u0391UX.txt", "\u0410UX.txt",
    "AU\u03a7.txt", "AU\u0425.txt", "N\u054dL.txt", "CLOC\u039a$.txt",
    "\u0399PT1.txt", "\u0406PT1.txt",
)
BENIGN_UNICODE = (
    "artifacts/\u00e9chantillon.json",
    "artifacts/\u6e2c\u5b9a.json",
    "artifacts/\u0432\u043e\u0434\u0430.txt",
    "artifacts/\u00c5ngstr\u00f6m.txt",
    "artifacts/\u03b1-analysis.txt",
)


def raw_entry(path: str, *, content: bool = True) -> dict[str, object]:
    result: dict[str, object] = {
        "git_blob_sha1": "1" * 40,
        "mode": "100644",
        "path": path,
    }
    if content:
        result.update({"bytes": 1, "sha256": "2" * 64})
    return result


class ContractV20UnicodeProfileTests(unittest.TestCase):
    def test_exact_cycle156_aliases_reject_at_identity_boundary(self) -> None:
        for alias in CYCLE156_ALIASES:
            with self.subTest(alias=alias), self.assertRaises(ValueError):
                am.identity_entry(alias, b"a")

    def test_exact_cycle156_aliases_reject_in_nested_components(self) -> None:
        for alias in CYCLE156_ALIASES:
            for path in ("artifacts/" + alias, alias + "/result.json"):
                with self.subTest(path=path), self.assertRaises(ValueError):
                    am.identity_entry(path, b"a")

    def test_exact_cycle156_aliases_reject_at_payload_and_changed_boundaries(self) -> None:
        for alias in CYCLE156_ALIASES:
            with self.subTest(alias=alias, boundary="payload"):
                with self.assertRaises(ValueError):
                    am.validate_entries([raw_entry(alias)], "payloads")
            with self.subTest(alias=alias, boundary="changed"):
                with self.assertRaises(ValueError):
                    am.validate_entries(
                        [raw_entry(alias, content=False)], "changed", content=False
                    )

    def test_exact_cycle156_aliases_reject_in_both_root_helpers(self) -> None:
        for alias in CYCLE156_ALIASES:
            for content in (True, False):
                for function in (am.root_preimage, am.root_sha256):
                    with self.subTest(
                        alias=alias, content=content, function=function.__name__
                    ), self.assertRaises(ValueError):
                        function([raw_entry(alias, content=content)])

    def test_profile_metadata_hash_count_and_immutability_are_pinned(self) -> None:
        raw = am._CONFUSABLE_PROFILE_PATH.read_bytes()
        self.assertEqual(sha256(raw).hexdigest(), am._CONFUSABLE_PROFILE_SHA256)
        self.assertEqual(len(am._ASCII_CONFUSABLE_PROFILE), 2269)
        self.assertEqual(am._ASCII_CONFUSABLE_PROFILE[0x039D], "N")
        with self.assertRaises(TypeError):
            am._ASCII_CONFUSABLE_PROFILE[0x039D] = "X"
        license_bytes = Path("docs/unicode-license-v3.txt").read_bytes()
        self.assertEqual(len(license_bytes), 1995)
        self.assertEqual(
            sha256(license_bytes).hexdigest(),
            "e7a93b009565cfce55919a381437ac4db883e9da2126fa28b91d12732bc53d96",
        )

    def test_candidate_and_reference_use_the_same_transformation(self) -> None:
        for candidate, reference in (
            ("CO\u039d", "CON"), ("\u0391UX", "AUX"), ("\u0399PT1", "LPT1")
        ):
            with self.subTest(candidate=candidate):
                self.assertTrue(
                    set(am._reserved_device_confusable_skeleton(candidate))
                    & set(am._reserved_device_confusable_skeleton(reference))
                )

    def test_profile_missing_and_unsupported_runtime_fail_explicitly(self) -> None:
        with self.assertRaises(am.UnicodeProfileError):
            am._load_ascii_confusable_profile(Path("/definitely/missing/profile"))
        with patch.object(am.unicodedata, "unidata_version", "99.0.0"):
            with self.assertRaises(am.UnicodeProfileError):
                am._load_ascii_confusable_profile(am._CONFUSABLE_PROFILE_PATH)

    def test_profile_reproducer_rejects_unpinned_source(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "profile.txt"
            result = subprocess.run(
                [sys.executable, "tools/build_unicode_confusable_profile.py",
                 str(am._CONFUSABLE_PROFILE_PATH), str(output)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(output.exists())

    def test_tampered_or_caller_owned_profile_bytes_fail_closed(self) -> None:
        raw = am._CONFUSABLE_PROFILE_PATH.read_bytes()
        with self.assertRaises(RuntimeError):
            am._parse_ascii_confusable_profile(raw.replace(b"0039D;004E", b"0039D;0058"))
        with self.assertRaises(TypeError):
            am._parse_ascii_confusable_profile(type("Raw", (bytes,), {})(raw))

    def test_runtime_implementation_has_no_network_source(self) -> None:
        source = Path(am.__file__).read_text(encoding="utf-8")
        for token in ("urlopen", "requests", "http://", "https://"):
            with self.subTest(token=token):
                self.assertNotIn(token, source)

    def test_benign_unicode_paths_preserve_original_identity(self) -> None:
        for path in BENIGN_UNICODE:
            with self.subTest(path=path):
                entry = am.identity_entry(path, b"safe-data\n")
                self.assertEqual(entry["path"], path)
                self.assertEqual(
                    entry["sha256"], sha256(b"safe-data\n").hexdigest()
                )

    def test_ascii_and_existing_case_closure_controls_are_preserved(self) -> None:
        for path in ("artifacts/COM10.txt", "artifacts/LPT10.txt", "concept.txt"):
            with self.subTest(path=path):
                self.assertEqual(am.identity_entry(path, b"a")["path"], path)
        for path in ("CON.txt", "com1.json", "lpt9/result.txt", "CLOCK$.txt"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                am.identity_entry(path, b"a")


if __name__ == "__main__":
    unittest.main(verbosity=2)
