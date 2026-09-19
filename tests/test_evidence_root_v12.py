from __future__ import annotations

import hashlib
import importlib.util
import json
import pathlib
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
TARGET = ROOT / "research/operations/cycles/20260915T130328Z-cycle125-artifacts/source_mapping_v12/evidence_root.py"
SPEC = importlib.util.spec_from_file_location("cycle125_evidence_root", TARGET)
assert SPEC is not None and SPEC.loader is not None
root = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(root)


class StrSubclass(str):
    pass


class IntSubclass(int):
    pass


class EvidenceRootV12Tests(unittest.TestCase):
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

    def test_payload_requires_exact_bounded_bytes(self):
        for value in (bytearray(b"x"), memoryview(b"x"), "x"):
            with self.subTest(value=type(value).__name__):
                with self.assertRaisesRegex(root.EvidenceRootError,
                                            "^PAYLOAD_BYTES_REQUIRED"):
                    root.entry_for("a", value)


if __name__ == "__main__":
    unittest.main()
