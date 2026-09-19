from __future__ import annotations

import hashlib
import importlib.util
import json
import pathlib
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
TARGET = ROOT / "research/operations/cycles/20260915T141011Z-cycle127-artifacts/source_mapping_v14/evidence_root.py"
SPEC = importlib.util.spec_from_file_location("cycle127_evidence_root", TARGET)
assert SPEC is not None and SPEC.loader is not None
root = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(root)


class StrSubclass(str):
    pass


class IntSubclass(int):
    pass


class HostileEqualHashKey:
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


class EvidenceRootV14Tests(unittest.TestCase):
    def setUp(self):
        # Make byte-count lexical order oppose exact UTF-8 path order.
        self.alpha = root.entry_for("z/alpha.txt", b"a")
        self.beta = root.entry_for("a/beta.txt", b"beta-long")

    def test_positive_root_is_path_sorted_and_lf_framed(self):
        preimage = root.canonical_preimage([self.alpha, self.beta])
        lines = preimage.splitlines(keepends=True)
        self.assertEqual(2, len(lines))
        self.assertTrue(all(line.endswith(b"\n") for line in lines))
        self.assertEqual("a/beta.txt", json.loads(lines[0])["path"])
        self.assertEqual(hashlib.sha256(preimage).hexdigest(),
                         root.root_sha256([self.alpha, self.beta]))

    def test_whole_line_sort_cannot_satisfy_declared_path_sort(self):
        # Lexical JSON starts with byte count; these entries intentionally make
        # whole-line order the reverse of exact UTF-8 path order.
        by_path = root.canonical_preimage([self.alpha, self.beta])
        by_line = b"".join(sorted((root.canonical_line(self.alpha),
                                   root.canonical_line(self.beta))))
        self.assertNotEqual(by_path, by_line)
        self.assertNotEqual(hashlib.sha256(by_path).digest(),
                            hashlib.sha256(by_line).digest())

    def test_entry_binds_bytes_sha256_and_git_blob(self):
        entry = root.entry_for("evidence/item.bin", b"payload")
        self.assertEqual(7, entry["bytes"])
        self.assertEqual(hashlib.sha256(b"payload").hexdigest(), entry["sha256"])
        self.assertEqual(hashlib.sha1(b"blob 7\0payload").hexdigest(),
                         entry["git_blob_sha1"])
        self.assertEqual(entry, root.verify_entry(entry, b"payload"))
        with self.assertRaisesRegex(root.EvidenceRootError,
                                    "^PAYLOAD_IDENTITY_MISMATCH"):
            root.verify_entry(entry, b"changed")

    def test_wrong_container_and_entry_types_fail_typed(self):
        for value, error in ((tuple(), "ENTRIES_LIST_REQUIRED"),
                             ({}, "ENTRIES_LIST_REQUIRED")):
            with self.subTest(value=type(value).__name__):
                with self.assertRaisesRegex(root.EvidenceRootError, f"^{error}"):
                    root.canonical_preimage(value)
        with self.assertRaisesRegex(root.EvidenceRootError,
                                    "^ENTRY_DICT_REQUIRED"):
            root.canonical_preimage([[]])

    def test_duplicate_paths_reject_before_hashing(self):
        with self.assertRaisesRegex(root.EvidenceRootError, "^DUPLICATE_PATH"):
            root.canonical_preimage([self.alpha, dict(self.alpha)])

    def test_non_string_and_invalid_paths_reject_typed(self):
        values = (b"a", StrSubclass("a"), "", "/a", "a\\b", "a//b",
                  "a/../b", "a/./b", "a/", "a\x00b", "e\u0301.txt", "\ud800")
        for value in values:
            with self.subTest(value=repr(value)):
                candidate = dict(self.alpha)
                candidate["path"] = value
                with self.assertRaises(root.EvidenceRootError):
                    root.canonical_preimage([candidate])

    def test_byte_count_type_and_bounds_precede_hashing(self):
        for value in (True, 5.0, IntSubclass(5), -1, 16 * 1024 * 1024 + 1,
                      1 << 4096):
            with self.subTest(value=type(value).__name__):
                candidate = dict(self.alpha)
                candidate["bytes"] = value
                with self.assertRaises(root.EvidenceRootError):
                    root.canonical_preimage([candidate])

    def test_hash_types_and_forms_reject_typed(self):
        for name, values in (
            ("sha256", (b"0" * 64, StrSubclass("0" * 64), "A" * 64,
                        "0" * 63, "g" * 64)),
            ("git_blob_sha1", (b"0" * 40, StrSubclass("0" * 40), "A" * 40,
                               "0" * 39, "g" * 40)),
        ):
            for value in values:
                with self.subTest(name=name, value=repr(value)):
                    candidate = dict(self.alpha)
                    candidate[name] = value
                    with self.assertRaises(root.EvidenceRootError):
                        root.canonical_preimage([candidate])

    def test_extra_or_missing_entry_keys_reject(self):
        for candidate in (dict(self.alpha, extra=0),
                          {k: v for k, v in self.alpha.items() if k != "sha256"}):
            with self.assertRaisesRegex(root.EvidenceRootError,
                                        "^ENTRY_KEYS_MISMATCH"):
                root.canonical_preimage([candidate])

    def test_all_four_str_subclass_keys_reject_before_key_matching(self):
        for replaced in ("bytes", "git_blob_sha1", "path", "sha256"):
            with self.subTest(replaced=replaced):
                candidate = {}
                candidate[StrSubclass(replaced)] = self.alpha[replaced]
                for key, value in self.alpha.items():
                    if key != replaced:
                        candidate[key] = value
                with self.assertRaisesRegex(root.EvidenceRootError,
                                            "^ENTRY_KEY_STRING_REQUIRED"):
                    root.canonical_preimage([candidate])

    def test_hostile_equal_hash_keys_reject_without_hash_or_equality(self):
        for replaced in ("bytes", "git_blob_sha1", "path", "sha256"):
            with self.subTest(replaced=replaced):
                candidate = {}
                # Insert the hostile key first. Building the fixture does not
                # compare it with the omitted exact key. The target must only
                # iterate and inspect its exact type before any other key work.
                hostile = HostileEqualHashKey(replaced)
                candidate[hostile] = self.alpha[replaced]
                for key, value in self.alpha.items():
                    if key != replaced:
                        candidate[key] = value
                # Ignore the unavoidable hash used to construct the caller's
                # dict; measure only the validation boundary below.
                hostile.hash_calls = 0
                hostile.eq_calls = 0
                with self.assertRaisesRegex(root.EvidenceRootError,
                                            "^ENTRY_KEY_STRING_REQUIRED"):
                    root.canonical_preimage([candidate])
                self.assertEqual(0, hostile.hash_calls)
                self.assertEqual(0, hostile.eq_calls)

    def test_payload_requires_exact_bounded_bytes(self):
        for value in (bytearray(b"x"), memoryview(b"x"), "x"):
            with self.subTest(value=type(value).__name__):
                with self.assertRaisesRegex(root.EvidenceRootError,
                                            "^PAYLOAD_BYTES_REQUIRED"):
                    root.entry_for("a", value)

    def test_cycle126_twenty_unsafe_paths_now_reject_typed(self):
        paths = (
            "C:/host/path", "C:drive-relative", "z:/lower/drive", "a:b",
            "CON/file", "con/file", "PRN/file", "AUX/file", "NUL/file",
            "COM1/file", "COM9/file", "LPT1/file", "LPT9/file",
            "segment./file", "segment /file", "file.", "file ",
            "bad\x7f/file", "bad\u0085/file", "bad\u202e/file",
        )
        for value in paths:
            with self.subTest(value=repr(value)):
                with self.assertRaises(root.EvidenceRootError):
                    root.entry_for(value, b"portable")

    def test_windows_reserved_extensions_and_aliases_reject(self):
        paths = (
            "dir/Con.txt", "dir/prn.any.ext", "AUX.json", "nul.dat",
            "COM1.txt", "com9.log", "LPT1.txt", "lpt9.cfg",
            "CLOCK$.txt", "conin$.txt", "CONOUT$.json",
            "COM¹.txt", "com².bin", "COM³", "LPT¹.txt", "lpt²", "LPT³.log",
        )
        for value in paths:
            with self.subTest(value=repr(value)):
                with self.assertRaisesRegex(root.EvidenceRootError,
                                            "^PATH_WINDOWS_DEVICE_NAME_FORBIDDEN$"):
                    root.entry_for(value, b"portable")

    def test_controls_bidi_colons_and_segment_suffixes_reject(self):
        values = (
            "dir/a:b", "dir/name./file", "dir/name /file",
            "bad\x01/file", "bad\x7f/file", "bad\u0080/file", "bad\u009f/file",
            "bad\u061c/file", "bad\u200e/file", "bad\u200f/file",
            "bad\u202a/file", "bad\u202b/file", "bad\u202c/file",
            "bad\u202d/file", "bad\u202e/file", "bad\u2066/file",
            "bad\u2067/file", "bad\u2068/file", "bad\u2069/file",
        )
        for value in values:
            with self.subTest(value=repr(value)):
                with self.assertRaises(root.EvidenceRootError):
                    root.entry_for(value, b"portable")

    def test_valid_nfc_unicode_repository_paths_remain_accepted(self):
        for value in (
            "research/数据/δοκιμή.json",
            "evidence/café/Δelta.txt",
            "artifacts/U0001f52c/result.bin",
            "docs/com10/lpt10.txt",
            "docs/context/auxiliary.txt",
        ):
            with self.subTest(value=value):
                entry = root.entry_for(value, b"valid")
                self.assertEqual(value, entry["path"])
                self.assertEqual(entry, root.verify_entry(entry, b"valid"))

    def test_portable_path_policy_precedes_pure_path_canonicalization(self):
        original = root.pathlib.PurePosixPath
        calls = []

        def tracked(value):
            calls.append(value)
            return original(value)

        root.pathlib.PurePosixPath = tracked
        try:
            for value in ("C:/x", "CON.txt", "name.", "bad\u202e/file"):
                with self.subTest(value=repr(value)):
                    calls.clear()
                    with self.assertRaises(root.EvidenceRootError):
                        root.entry_for(value, b"x")
                    self.assertEqual([], calls)
        finally:
            root.pathlib.PurePosixPath = original


if __name__ == "__main__":
    unittest.main()
