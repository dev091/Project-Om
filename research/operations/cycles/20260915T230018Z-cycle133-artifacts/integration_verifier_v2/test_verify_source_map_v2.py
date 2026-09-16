from __future__ import annotations

import copy
import importlib.util
import json
import pathlib
import sys
import unittest


HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[4]
SOURCE_MAP = ROOT / (
    "research/operations/cycles/20260915T220753Z-cycle132-artifacts/"
    "integration_candidate/source-map.json"
)


def load_module():
    spec = importlib.util.spec_from_file_location("integration_source_map_v2", HERE / "verify_source_map_v2.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


V = load_module()


class FakeRepository:
    def __init__(self, root: pathlib.Path, document: dict[str, object]):
        self.root = root
        self.calls: list[tuple[str, str]] = []
        self.trees = {
            entry["selected_commit"]: entry["selected_tree"]
            for entry in document["entries"]
        }

    def tree(self, commit: str) -> str:
        self.calls.append(("tree", commit))
        return self.trees[commit]

    def entry(self, commit: str, path: str, expected_size: int):
        self.calls.append(("entry", path))
        raw = (self.root / pathlib.PurePosixPath(path)).read_bytes()
        return (
            V.VerifiedEntry(
                path=path,
                mode="100644",
                blob=V._git_blob(raw),
                size=len(raw),
            ),
            raw,
        )


class SourceMapVerifierV2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.map_raw = SOURCE_MAP.read_bytes()
        cls.authority_raw = (HERE / "source-map-authority.json").read_bytes()
        cls.document = json.loads(cls.map_raw)

    def mutated_raw(self, mutator) -> bytes:
        value = copy.deepcopy(self.document)
        mutator(value)
        return json.dumps(value, ensure_ascii=False, indent=2).encode("utf-8") + b"\n"

    def assert_prevalidation_rejects(self, mutator, expected_prefix: str | None = None):
        fake = FakeRepository(ROOT, self.document)
        with self.assertRaises(V.VerificationError) as raised:
            V.verify(self.mutated_raw(mutator), self.authority_raw, ROOT, fake)
        if expected_prefix is not None:
            self.assertTrue(str(raised.exception).startswith(expected_prefix), str(raised.exception))
        self.assertEqual(fake.calls, [])

    def test_exact_repository_backed_positive_control(self):
        fake = FakeRepository(ROOT, self.document)
        result = V.verify(self.map_raw, self.authority_raw, ROOT, fake)
        self.assertEqual(result, {"entries": 233, "sources": 3})
        self.assertEqual(len(fake.calls), 236)

    def test_cycle132_omitted_entry_rejected_before_repository(self):
        def mutate(value):
            value["entries"] = value["entries"][:-1]
            value["file_count"] = len(value["entries"])
        self.assert_prevalidation_rejects(mutate, "SOURCE_MAP_FILE_COUNT_VALUE")

    def test_cycle132_duplicate_entry_rejected_before_repository(self):
        def mutate(value):
            value["entries"].append(copy.deepcopy(value["entries"][0]))
            value["file_count"] = len(value["entries"])
        self.assert_prevalidation_rejects(mutate, "SOURCE_MAP_FILE_COUNT_VALUE")

    def test_cycle132_forged_provenance_rejected_before_repository(self):
        def mutate(value):
            for entry in value["entries"]:
                entry["selected_source"] = "attacker"
                entry["selected_commit"] = "0" * 40
                entry["selected_tree"] = "f" * 40
            value["selected_counts"] = {"attacker": len(value["entries"])}
        self.assert_prevalidation_rejects(mutate, "SOURCE_MAP_COUNTS_SCHEMA")

    def test_cycle132_absolute_external_bool_and_extra_rejected_before_repository(self):
        def mutate(value):
            value["entries"] = [{
                "path": "/tmp/outside",
                "mode": "100644",
                "bytes": True,
                "git_blob_sha1": "0" * 40,
                "sha256": "0" * 64,
                "selected_source": "pr3",
                "selected_commit": value["base"]["pr3_commit"],
                "selected_tree": value["base"]["pr3_tree"],
                "identical_in": ["pr3"],
                "extra_unvalidated": {"promotion": True},
            }]
            value["file_count"] = True
        self.assert_prevalidation_rejects(mutate, "SOURCE_MAP_FILE_COUNT_TYPE")

    def test_cycle132_malformed_path_is_typed_before_repository(self):
        def mutate(value):
            value["entries"][0]["path"] = 7
        self.assert_prevalidation_rejects(mutate, "ENTRY_0_PATH_TYPE")

    def test_bool_bytes_is_not_integer(self):
        self.assert_prevalidation_rejects(
            lambda value: value["entries"][0].__setitem__("bytes", True),
            "ENTRY_0_BYTES_TYPE",
        )

    def test_unknown_entry_key_rejected(self):
        self.assert_prevalidation_rejects(
            lambda value: value["entries"][0].__setitem__("authenticated", True),
            "ENTRY_0_SCHEMA",
        )

    def test_path_traversal_rejected(self):
        self.assert_prevalidation_rejects(
            lambda value: value["entries"][0].__setitem__("path", "a/../b"),
            "ENTRY_0_PATH_SEGMENT",
        )

    def test_backslash_path_rejected(self):
        self.assert_prevalidation_rejects(
            lambda value: value["entries"][0].__setitem__("path", "a\\b"),
            "ENTRY_0_PATH_ABSOLUTE_OR_SEPARATOR",
        )

    def test_unicode_format_control_path_rejected(self):
        self.assert_prevalidation_rejects(
            lambda value: value["entries"][0].__setitem__("path", "a\u200db"),
            "ENTRY_0_PATH_FORMAT_CONTROL",
        )

    def test_forged_commit_rejected(self):
        self.assert_prevalidation_rejects(
            lambda value: value["entries"][0].__setitem__("selected_commit", "0" * 40),
            "ENTRY_0_COMMIT_VALUE",
        )

    def test_forged_tree_rejected(self):
        self.assert_prevalidation_rejects(
            lambda value: value["entries"][0].__setitem__("selected_tree", "f" * 40),
            "ENTRY_0_TREE_VALUE",
        )

    def test_forged_count_rejected(self):
        self.assert_prevalidation_rejects(
            lambda value: value["selected_counts"].__setitem__("pr3", 100),
            "SOURCE_MAP_COUNTS_VALUE",
        )

    def test_authority_tamper_rejected(self):
        raw = bytearray(self.authority_raw)
        raw[-2] = ord(" ")
        fake = FakeRepository(ROOT, self.document)
        with self.assertRaisesRegex(V.VerificationError, "AUTHORITY_IDENTITY"):
            V.verify(self.map_raw, bytes(raw), ROOT, fake)
        self.assertEqual(fake.calls, [])

    def test_source_tree_mismatch_rejected(self):
        fake = FakeRepository(ROOT, self.document)
        fake.trees[self.document["base"]["pr3_commit"]] = "0" * 40
        with self.assertRaisesRegex(V.VerificationError, "SOURCE_TREE_MISMATCH_pr3"):
            V.verify(self.map_raw, self.authority_raw, ROOT, fake)


if __name__ == "__main__":
    unittest.main()
