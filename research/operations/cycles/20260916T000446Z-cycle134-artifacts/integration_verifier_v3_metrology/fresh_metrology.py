from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


ROOT = pathlib.Path(os.environ["REVIEW_ROOT"])
V3 = ROOT / "research/operations/cycles/20260916T000446Z-cycle134-artifacts/integration_verifier_v3"
SOURCE_MAP = ROOT / "research/operations/cycles/20260915T220753Z-cycle132-artifacts/integration_candidate/source-map.json"
AUTHORITY = V3 / "source-map-authority.json"
MANIFEST = V3 / "artifact-manifest.json"


def load_verifier():
    spec = importlib.util.spec_from_file_location("cycle134_v3_fresh", V3 / "verify_source_map_v3.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


V = load_verifier()


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


class FreshMetrology(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.map_raw = SOURCE_MAP.read_bytes()
        cls.authority_raw = AUTHORITY.read_bytes()
        cls.document = json.loads(cls.map_raw)
        cls.authority = json.loads(cls.authority_raw)

    def mutated(self, fn) -> bytes:
        value = copy.deepcopy(self.document)
        fn(value)
        return json.dumps(value, ensure_ascii=False, indent=2).encode("utf-8") + b"\n"

    def reject_before_git(self, raw: bytes, code: str) -> None:
        with mock.patch.object(V, "_select_git") as select_git:
            with self.assertRaisesRegex(V.VerificationError, code):
                V.verify(raw, self.authority_raw, ROOT)
        select_git.assert_not_called()

    def test_01_exact_git_executable_identity(self):
        raw = pathlib.Path("/usr/bin/git").read_bytes()
        self.assertEqual(len(raw), 4_066_232)
        self.assertEqual(hashlib.sha256(raw).hexdigest(), "2a8c18fbf43da9f692d75474c72bea9dfd796c260b0f3dfe456376abc3bbd668")
        self.assertEqual(V._select_git(V.validate_authority(self.authority_raw)), pathlib.Path("/usr/bin/git"))

    def test_02_path_is_independent_of_path_environment(self):
        with tempfile.TemporaryDirectory() as temp:
            fake = pathlib.Path(temp) / "git"
            fake.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            fake.chmod(0o755)
            with mock.patch.dict(os.environ, {"PATH": temp}):
                self.assertEqual(V._select_git(V.validate_authority(self.authority_raw)), pathlib.Path("/usr/bin/git"))

    def test_03_executable_identity_mutations_reject(self):
        for key, value in (("sha256", "0" * 64), ("bytes", 1)):
            authority = copy.deepcopy(self.authority)
            authority["git_executable"][key] = value
            with self.subTest(key=key), self.assertRaisesRegex(V.VerificationError, "GIT_EXECUTABLE_IDENTITY"):
                V._select_git(authority)

    def test_04_fixed_complete_unique_ordered_source_map(self):
        entries = self.document["entries"]
        paths = [entry["path"] for entry in entries]
        self.assertEqual(len(entries), 233)
        self.assertEqual(len(set(paths)), 233)
        self.assertEqual(paths, sorted(paths, key=lambda value: value.encode("utf-8")))
        counts = {name: 0 for name in ("pr3", "pr48", "pr60")}
        for entry in entries:
            counts[entry["selected_source"]] += 1
        self.assertEqual(counts, {"pr3": 101, "pr48": 24, "pr60": 108})

    def test_05_independent_git_and_local_identity_replay(self):
        checked = 0
        for entry in self.document["entries"]:
            tree = subprocess.run(
                ["/usr/bin/git", "-C", os.fspath(ROOT), "rev-parse", entry["selected_commit"] + "^{tree}"],
                check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10,
            ).stdout.decode("ascii").strip()
            self.assertEqual(tree, entry["selected_tree"])
            record = subprocess.run(
                ["/usr/bin/git", "-C", os.fspath(ROOT), "ls-tree", "-z", entry["selected_commit"], "--", entry["path"]],
                check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10,
            ).stdout
            header, observed_path = record[:-1].split(b"\t", 1)
            mode, kind, blob = header.decode("ascii").split(" ")
            body = subprocess.run(
                ["/usr/bin/git", "-C", os.fspath(ROOT), "cat-file", "blob", blob],
                check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10,
            ).stdout
            self.assertEqual(kind, "blob")
            self.assertEqual(observed_path.decode("utf-8"), entry["path"])
            self.assertEqual(mode, entry["mode"])
            self.assertEqual(blob, entry["git_blob_sha1"])
            self.assertEqual(len(body), entry["bytes"])
            self.assertEqual(hashlib.sha256(body).hexdigest(), entry["sha256"])
            self.assertEqual((ROOT / entry["path"]).read_bytes(), body)
            checked += 1
        self.assertEqual(checked, 233)

    def test_06_ordering_and_duplicate_mutations_reject_before_git(self):
        def swap(value):
            value["entries"][0], value["entries"][1] = value["entries"][1], value["entries"][0]
        self.reject_before_git(self.mutated(swap), "ENTRY_ORDER_OR_DUPLICATE")
        def duplicate(value):
            value["entries"][1] = copy.deepcopy(value["entries"][0])
        self.reject_before_git(self.mutated(duplicate), "ENTRY_ORDER_OR_DUPLICATE")

    def test_07_framing_and_type_mutations_reject_before_git(self):
        cases = (
            (lambda v: v.__setitem__("file_count", True), "SOURCE_MAP_FILE_COUNT_TYPE"),
            (lambda v: v.__setitem__("entries", {}), "SOURCE_MAP_ENTRIES_TYPE"),
            (lambda v: v["entries"][0].__setitem__("bytes", True), "ENTRY_0_BYTES_TYPE"),
            (lambda v: v["entries"][0].__setitem__("identical_in", "pr3"), "ENTRY_0_IDENTICAL_TYPE"),
            (lambda v: v["entries"][0].__setitem__("extra", 1), "ENTRY_0_SCHEMA"),
        )
        for mutate, code in cases:
            with self.subTest(code=code):
                self.reject_before_git(self.mutated(mutate), code)

    def test_08_unsafe_path_mutations_reject_before_git(self):
        for value, code in (
            ("/tmp/x", "ABSOLUTE_OR_SEPARATOR"),
            ("a\\b", "ABSOLUTE_OR_SEPARATOR"),
            ("a/../b", "SEGMENT"),
            ("a/./b", "SEGMENT"),
            ("a\u2060b", "FORMAT_CONTROL"),
            (7, "TYPE"),
        ):
            with self.subTest(value=repr(value)):
                self.reject_before_git(
                    self.mutated(lambda v, value=value: v["entries"][0].__setitem__("path", value)),
                    "ENTRY_0_PATH_" + code,
                )

    def test_09_missing_source_object_fails_closed(self):
        reader = V.GitReader(ROOT, pathlib.Path("/usr/bin/git"))
        # git rev-parse echoes an unresolved expression on this host; the
        # verifier still fails closed at its 41-byte framing limit.
        with self.assertRaisesRegex(V.VerificationError, "GIT_STDOUT_LIMIT|GIT_COMMAND_FAILED"):
            reader.tree("0" * 40)

    def make_emitter(self, stdout_bytes: int, stderr_bytes: int, sleep: float = 0.0) -> pathlib.Path:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        script = pathlib.Path(temp.name) / "git"
        script.write_text(
            "#!/usr/bin/env python3\n"
            "import os,time\n"
            f"os.write(1,b'o'*{stdout_bytes})\n"
            f"os.write(2,b'e'*{stderr_bytes})\n"
            f"time.sleep({sleep})\n",
            encoding="utf-8",
        )
        script.chmod(0o755)
        return script

    def test_10_simultaneous_output_caps(self):
        reader = V.GitReader(ROOT, self.make_emitter(200_000, 200_000))
        with self.assertRaisesRegex(V.VerificationError, "GIT_STDOUT_LIMIT|GIT_STDERR_LIMIT"):
            reader._run(["status"], 16_384)
        reader = V.GitReader(ROOT, self.make_emitter(16_384, 16_384))
        self.assertEqual(len(reader._run(["status"], 16_384)), 16_384)

    def test_11_timeout_is_typed(self):
        reader = V.GitReader(ROOT, self.make_emitter(1, 1, 1.0))
        with mock.patch.object(V, "GIT_TIMEOUT_SECONDS", 0.05):
            with self.assertRaisesRegex(V.VerificationError, "GIT_TIMEOUT"):
                reader._run(["status"], 16)

    def test_12_environment_matrix_replay(self):
        for env in (
            {"PATH": "/tmp/does-not-exist", "TZ": "UTC", "LANG": "C", "PYTHONHASHSEED": "1"},
            {"PATH": "/usr/local/sbin", "TZ": "Pacific/Honolulu", "LANG": "C.UTF-8", "PYTHONHASHSEED": "999"},
        ):
            with self.subTest(env=env), mock.patch.dict(os.environ, env, clear=False):
                self.assertEqual(V.verify(self.map_raw, self.authority_raw, ROOT), {"entries": 233, "sources": 3})

    def test_13_published_manifest_is_invalid_and_misbinding(self):
        # apply_patch added one terminal LF locally; the exact GitHub blob is the prefix.
        local_raw = MANIFEST.read_bytes()
        exact_raw = local_raw[:-1]
        self.assertEqual(len(exact_raw), 9_642)
        self.assertEqual(git_blob(exact_raw), "c5eb84c2fc5dc1fc746d72b699e39968fbab3a09")
        with self.assertRaises(json.JSONDecodeError):
            json.loads(exact_raw)
        self.assertTrue(exact_raw.endswith(b"}\\n"))
        manifest = json.loads(exact_raw[:-2])
        self.assertEqual(len(manifest["payloads"]), 26)
        actual_blob_matches = 0
        byte_matches = 0
        sha256_matches = 0
        lf_preimage = bytearray()
        slash_n_preimage = bytearray()
        for entry in manifest["payloads"]:
            body = (ROOT / entry["path"]).read_bytes()
            byte_matches += len(body) == entry["bytes"]
            sha256_matches += hashlib.sha256(body).hexdigest() == entry["sha256"]
            actual_blob_matches += git_blob(body) == entry["git_blob_sha1"]
            item = {key: entry[key] for key in ("path", "bytes", "git_blob_sha1", "sha256")}
            compact = json.dumps(item, sort_keys=True, separators=(",", ":")).encode("utf-8")
            lf_preimage.extend(compact + b"\n")
            slash_n_preimage.extend(compact + b"\\n")
        self.assertEqual(byte_matches, 26)
        self.assertEqual(sha256_matches, 26)
        self.assertEqual(actual_blob_matches, 0)
        self.assertEqual(len(lf_preimage), 6_869)
        self.assertEqual(hashlib.sha256(lf_preimage).hexdigest(), "cbaa935af3512255320b52888ef46fd3f8aa0677308a696a6d48faf860a1536b")
        self.assertNotEqual(len(lf_preimage), manifest["payload_preimage_bytes"])
        self.assertNotEqual(hashlib.sha256(lf_preimage).hexdigest(), manifest["payload_root_sha256"])
        self.assertEqual(len(slash_n_preimage), manifest["payload_preimage_bytes"])
        self.assertEqual(hashlib.sha256(slash_n_preimage).hexdigest(), manifest["payload_root_sha256"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
