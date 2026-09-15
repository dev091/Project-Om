from __future__ import annotations

import hashlib
import importlib.util
import json
import pathlib
import unicodedata
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
TARGET = ROOT / "research/operations/cycles/20260915T155556Z-cycle128-artifacts/source_mapping_v15/evidence_root.py"
SPEC = importlib.util.spec_from_file_location("cycle128_evidence_root", TARGET)
assert SPEC is not None and SPEC.loader is not None
root = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(root)


class StrSubclass(str):
    pass


class HostileKey:
    def __init__(self, equal_to: str):
        self.equal_to = equal_to
        self.hash_calls = 0
        self.eq_calls = 0

    def __hash__(self):
        self.hash_calls += 1
        return hash(self.equal_to)

    def __eq__(self, other):
        self.eq_calls += 1
        raise RuntimeError("hostile equality invoked")


class EvidenceRootV15Tests(unittest.TestCase):
    def setUp(self):
        self.alpha = root.entry_for("z/alpha.txt", b"a")
        self.beta = root.entry_for("a/beta.txt", b"beta-long")

    def test_root_is_exact_utf8_path_sorted_and_lf_framed(self):
        preimage = root.canonical_preimage([self.alpha, self.beta])
        lines = preimage.splitlines(keepends=True)
        self.assertEqual(2, len(lines))
        self.assertTrue(all(line.endswith(b"\n") for line in lines))
        self.assertEqual("a/beta.txt", json.loads(lines[0])["path"])
        self.assertEqual(hashlib.sha256(preimage).hexdigest(),
                         root.root_sha256([self.alpha, self.beta]))

    def test_cycle127_28_format_controls_reject_before_callbacks(self):
        codepoints = (
            0x00AD, 0x0600, 0x0601, 0x0602, 0x0603, 0x0604, 0x0605, 0x06DD,
            0x070F, 0x180E, 0x200B, 0x200C, 0x200D, 0x2060, 0x2061, 0x2062,
            0x2063, 0x2064, 0x206A, 0x206B, 0x206C, 0x206D, 0x206E, 0x206F,
            0xFEFF, 0xFFF9, 0xFFFA, 0xFFFB,
        )
        original_normalize = root.unicodedata.normalize
        original_path = root.pathlib.PurePosixPath
        callbacks = []
        root.unicodedata.normalize = lambda *args: callbacks.append("normalize")
        root.pathlib.PurePosixPath = lambda *args: callbacks.append("pathlib")
        try:
            for codepoint in codepoints:
                self.assertEqual("Cf", unicodedata.category(chr(codepoint)))
                callbacks.clear()
                with self.subTest(codepoint=f"U+{codepoint:04X}"):
                    with self.assertRaisesRegex(
                        root.EvidenceRootError, "^PATH_FORMAT_CONTROL_FORBIDDEN$"
                    ):
                        root.entry_for(f"bad{chr(codepoint)}/file", b"x")
                    self.assertEqual([], callbacks)
        finally:
            root.unicodedata.normalize = original_normalize
            root.pathlib.PurePosixPath = original_path

    def test_all_raw_relative_separator_forms_reject_before_callbacks(self):
        values = (
            "", "/absolute", "dir\\file", "dir\\..\\file", "dir//file",
            "dir/./file", "dir/../file", "dir/", "./file", "../file",
            "dir///file", "dir/sub/../../file", "a\x00b",
        )
        original_normalize = root.unicodedata.normalize
        original_path = root.pathlib.PurePosixPath
        callbacks = []
        root.unicodedata.normalize = lambda *args: callbacks.append("normalize")
        root.pathlib.PurePosixPath = lambda *args: callbacks.append("pathlib")
        try:
            for value in values:
                callbacks.clear()
                with self.subTest(value=repr(value)):
                    with self.assertRaisesRegex(
                        root.EvidenceRootError, "^REPOSITORY_RELATIVE_PATH_REQUIRED$"
                    ):
                        root.entry_for(value, b"x")
                    self.assertEqual([], callbacks)
        finally:
            root.unicodedata.normalize = original_normalize
            root.pathlib.PurePosixPath = original_path

    def test_existing_v14_portable_controls_and_devices_remain_rejected(self):
        values = (
            "C:/host/path", "dir/a:b", "CON/file", "con.txt", "LPT9.log",
            "CLOCK$.txt", "COM¹.txt", "segment./file", "segment /file",
            "bad\x01/file", "bad\x7f/file", "bad\u0085/file", "bad\u202e/file",
        )
        for value in values:
            with self.subTest(value=repr(value)):
                with self.assertRaises(root.EvidenceRootError):
                    root.entry_for(value, b"x")

    def test_valid_nfc_unicode_paths_remain_accepted(self):
        values = (
            "research/数据/δοκιμή.json", "evidence/café/Δelta.txt",
            "artifacts/😀/résultat.bin", "हिंदी/फ़ाइल.txt",
            "docs/com10/lpt10.txt", "docs/context/auxiliary.txt",
        )
        for value in values:
            with self.subTest(value=value):
                self.assertEqual(value, unicodedata.normalize("NFC", value))
                entry = root.entry_for(value, b"valid")
                self.assertEqual(entry, root.verify_entry(entry, b"valid"))

    def test_nonnfc_and_surrogates_reject_typed(self):
        for value, error in (("e\u0301.txt", "PATH_NFC_REQUIRED"),
                             ("\ud800", "PATH_UTF8_REQUIRED")):
            with self.subTest(value=repr(value)):
                with self.assertRaisesRegex(root.EvidenceRootError, f"^{error}$"):
                    root.entry_for(value, b"x")

    def test_v13_exact_raw_key_type_precedes_hash_and_equality(self):
        base = root.entry_for("dir/file", b"payload")
        for replaced in ("bytes", "git_blob_sha1", "path", "sha256"):
            hostile = HostileKey(replaced)
            candidate = {hostile: base[replaced]}
            candidate.update({k: v for k, v in base.items() if k != replaced})
            hostile.hash_calls = hostile.eq_calls = 0
            with self.subTest(replaced=replaced):
                with self.assertRaisesRegex(
                    root.EvidenceRootError, "^ENTRY_KEY_STRING_REQUIRED$"
                ):
                    root.canonical_preimage([candidate])
                self.assertEqual(0, hostile.hash_calls)
                self.assertEqual(0, hostile.eq_calls)
        for replaced in ("bytes", "git_blob_sha1", "path", "sha256"):
            candidate = {StrSubclass(replaced): base[replaced]}
            candidate.update({k: v for k, v in base.items() if k != replaced})
            with self.assertRaisesRegex(
                root.EvidenceRootError, "^ENTRY_KEY_STRING_REQUIRED$"
            ):
                root.canonical_preimage([candidate])

    def test_exact_types_and_payload_identity_remain_fail_closed(self):
        for path in (b"a", StrSubclass("a"), None, False):
            with self.subTest(path_type=type(path).__name__):
                with self.assertRaisesRegex(root.EvidenceRootError,
                                            "^PATH_STRING_REQUIRED$"):
                    root.entry_for(path, b"x")
        for raw in (bytearray(b"x"), memoryview(b"x"), "x"):
            with self.subTest(raw_type=type(raw).__name__):
                with self.assertRaisesRegex(root.EvidenceRootError,
                                            "^PAYLOAD_BYTES_REQUIRED$"):
                    root.entry_for("a", raw)


if __name__ == "__main__":
    unittest.main()

