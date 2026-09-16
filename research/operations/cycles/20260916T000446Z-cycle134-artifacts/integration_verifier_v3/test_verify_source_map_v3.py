from __future__ import annotations

import copy
import importlib.util
import json
import os
import pathlib
import sys
import tempfile
import unittest
from unittest import mock


HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[4]
SOURCE_MAP = ROOT / (
    "research/operations/cycles/20260915T220753Z-cycle132-artifacts/"
    "integration_candidate/source-map.json"
)


def load_module():
    spec = importlib.util.spec_from_file_location(
        "integration_source_map_v3", HERE / "verify_source_map_v3.py"
    )
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


V = load_module()


class SourceMapVerifierV3Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.map_raw = SOURCE_MAP.read_bytes()
        cls.authority_raw = (HERE / "source-map-authority.json").read_bytes()
        cls.document = json.loads(cls.map_raw)
        cls.authority = V.validate_authority(cls.authority_raw)

    def mutated_raw(self, mutator) -> bytes:
        value = copy.deepcopy(self.document)
        mutator(value)
        return json.dumps(value, ensure_ascii=False, indent=2).encode("utf-8") + b"\n"

    def assert_typed_prevalidation(self, raw, prefix):
        with mock.patch.object(V, "_select_git") as select_git:
            with self.assertRaises(V.VerificationError) as raised:
                V.verify(raw, self.authority_raw, ROOT)
        self.assertTrue(str(raised.exception).startswith(prefix), str(raised.exception))
        select_git.assert_not_called()

    def test_exact_builtin_source_map_bytes_required(self):
        for value in (bytearray(self.map_raw), memoryview(self.map_raw), None):
            with self.subTest(type=type(value).__name__):
                with self.assertRaisesRegex(V.VerificationError, "SOURCE_MAP_BYTES_TYPE"):
                    V.verify(value, self.authority_raw, ROOT)

    def test_exact_builtin_authority_bytes_required(self):
        for value in (bytearray(self.authority_raw), memoryview(self.authority_raw), None):
            with self.subTest(type=type(value).__name__):
                with self.assertRaisesRegex(V.VerificationError, "AUTHORITY_BYTES_TYPE"):
                    V.verify(self.map_raw, value, ROOT)

    def test_bytes_subclasses_rejected(self):
        class Derived(bytes):
            pass
        with self.assertRaisesRegex(V.VerificationError, "SOURCE_MAP_BYTES_TYPE"):
            V.verify(Derived(self.map_raw), self.authority_raw, ROOT)
        with self.assertRaisesRegex(V.VerificationError, "AUTHORITY_BYTES_TYPE"):
            V.verify(self.map_raw, Derived(self.authority_raw), ROOT)

    def test_root_malformed_types_are_typed_before_git(self):
        for value in (".", b".", None, 7):
            with self.subTest(value=repr(value)):
                with mock.patch.object(V, "_select_git") as select_git:
                    with self.assertRaisesRegex(V.VerificationError, "ROOT_TYPE"):
                        V.verify(self.map_raw, self.authority_raw, value)
                select_git.assert_not_called()

    def test_public_verify_has_no_reader_authority(self):
        with self.assertRaises(TypeError):
            V.verify(self.map_raw, self.authority_raw, ROOT, object())

    def test_cycle132_omitted_entry_rejected_before_git(self):
        def mutate(value):
            value["entries"] = value["entries"][:-1]
            value["file_count"] = len(value["entries"])
        self.assert_typed_prevalidation(self.mutated_raw(mutate), "SOURCE_MAP_FILE_COUNT_VALUE")

    def test_cycle132_duplicate_entry_rejected_before_git(self):
        def mutate(value):
            value["entries"].append(copy.deepcopy(value["entries"][0]))
            value["file_count"] = len(value["entries"])
        self.assert_typed_prevalidation(self.mutated_raw(mutate), "SOURCE_MAP_FILE_COUNT_VALUE")

    def test_forged_source_commit_rejected_before_git(self):
        self.assert_typed_prevalidation(
            self.mutated_raw(lambda v: v["entries"][0].__setitem__("selected_commit", "0" * 40)),
            "ENTRY_0_COMMIT_VALUE",
        )

    def test_forged_source_tree_rejected_before_git(self):
        self.assert_typed_prevalidation(
            self.mutated_raw(lambda v: v["entries"][0].__setitem__("selected_tree", "f" * 40)),
            "ENTRY_0_TREE_VALUE",
        )

    def test_bool_bytes_rejected_before_git(self):
        self.assert_typed_prevalidation(
            self.mutated_raw(lambda v: v["entries"][0].__setitem__("bytes", True)),
            "ENTRY_0_BYTES_TYPE",
        )

    def test_unknown_entry_key_rejected_before_git(self):
        self.assert_typed_prevalidation(
            self.mutated_raw(lambda v: v["entries"][0].__setitem__("authenticated", True)),
            "ENTRY_0_SCHEMA",
        )

    def test_unsafe_paths_rejected_before_git(self):
        cases = (
            ("/tmp/outside", "ABSOLUTE_OR_SEPARATOR"),
            ("a\\b", "ABSOLUTE_OR_SEPARATOR"),
            ("a/../b", "SEGMENT"),
            ("a\u200db", "FORMAT_CONTROL"),
            (7, "TYPE"),
        )
        for value, suffix in cases:
            with self.subTest(value=repr(value)):
                self.assert_typed_prevalidation(
                    self.mutated_raw(lambda v, value=value: v["entries"][0].__setitem__("path", value)),
                    "ENTRY_0_PATH_" + suffix,
                )

    def test_symlink_root_rejected_before_git(self):
        with tempfile.TemporaryDirectory() as temp:
            target = pathlib.Path(temp) / "target"
            target.mkdir()
            link = pathlib.Path(temp) / "link"
            link.symlink_to(target, target_is_directory=True)
            with mock.patch.object(V, "_select_git") as select_git:
                with self.assertRaisesRegex(V.VerificationError, "ROOT_SYMLINK_OR_TYPE"):
                    V.verify(self.map_raw, self.authority_raw, link)
            select_git.assert_not_called()

    def test_entry_symlink_rejected_before_git(self):
        entry = self.document["entries"][0]
        with tempfile.TemporaryDirectory() as temp:
            root = pathlib.Path(temp)
            target = root / "target"
            target.write_bytes(b"x" * entry["bytes"])
            local = root.joinpath(*pathlib.PurePosixPath(entry["path"]).parts)
            local.parent.mkdir(parents=True)
            local.symlink_to(target)
            document = {"entries": [entry]}
            with mock.patch.object(V, "_select_git") as select_git:
                with self.assertRaisesRegex(V.VerificationError, "LOCAL_PATH_SYMLINK"):
                    V._prevalidate_root_and_paths(root, document)
            select_git.assert_not_called()

    def test_path_substitution_does_not_select_untrusted_git(self):
        with tempfile.TemporaryDirectory() as temp:
            fake = pathlib.Path(temp) / "git"
            fake.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            fake.chmod(0o755)
            with mock.patch.dict(os.environ, {"PATH": temp}):
                selected = V._select_git(self.authority)
        self.assertEqual(selected, pathlib.Path("/usr/bin/git"))

    def test_tampered_executable_identity_is_rejected(self):
        authority = copy.deepcopy(self.authority)
        authority["git_executable"]["sha256"] = "0" * 64
        with mock.patch.object(V, "GIT_CANDIDATES", ()):
            with mock.patch.object(V.shutil, "which", return_value="/usr/bin/git"):
                with self.assertRaisesRegex(V.VerificationError, "GIT_EXECUTABLE_IDENTITY"):
                    V._select_git(authority)

    def test_stdout_and_stderr_are_drained_concurrently_and_bounded(self):
        with tempfile.TemporaryDirectory() as temp:
            script = pathlib.Path(temp) / "git"
            script.write_text(
                "#!/usr/bin/env python3\nimport os\nos.write(2,b'e'*200000)\nos.write(1,b'ok')\n",
                encoding="utf-8",
            )
            script.chmod(0o755)
            reader = V.GitReader(ROOT, script)
            with self.assertRaisesRegex(V.VerificationError, "GIT_STDERR_LIMIT"):
                reader._run(["status"], 16)

    def test_subprocess_timeout_kills_process_group(self):
        with tempfile.TemporaryDirectory() as temp:
            script = pathlib.Path(temp) / "git"
            script.write_text("#!/usr/bin/env python3\nimport time\ntime.sleep(10)\n", encoding="utf-8")
            script.chmod(0o755)
            reader = V.GitReader(ROOT, script)
            with mock.patch.object(V, "GIT_TIMEOUT_SECONDS", 0.1):
                with self.assertRaisesRegex(V.VerificationError, "GIT_TIMEOUT"):
                    reader._run(["status"], 16)

    def test_real_git_executable_identity(self):
        selected = V._select_git(self.authority)
        self.assertEqual(selected, pathlib.Path("/usr/bin/git"))


if __name__ == "__main__":
    unittest.main()
