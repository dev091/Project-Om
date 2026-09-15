from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
import pathlib
import subprocess
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("root_contract_v4", HERE / "root_contract_v4.py")
assert SPEC and SPEC.loader
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)
RAW = (HERE / "cycle110-implementer-artifact-manifest.json").read_bytes()
DOC = M.load_bound_manifest_bytes(RAW)


class StrSubclass(str):
    def encode(self, *args, **kwargs):
        return b"safe"
    def startswith(self, *args, **kwargs):
        return False
    def split(self, *args, **kwargs):
        return [str(self)]


class DictSubclass(dict):
    pass


class ListSubclass(list):
    pass


class RootContractV4Tests(unittest.TestCase):
    def payloads(self):
        return copy.deepcopy(DOC["payloads"])

    def assert_typed(self, fn):
        with self.assertRaises(M.PayloadRootError):
            fn()

    def test_01_historical_root_unchanged(self):
        self.assertEqual(M.payload_root(self.payloads()), (M.BOUND_PAYLOAD_ROOT, 1277))

    def test_02_bound_manifest_exact_bytes(self):
        self.assertEqual((len(RAW), hashlib.sha256(RAW).hexdigest(), M._git_blob_sha1(RAW)),
                         (2106, M.BOUND_MANIFEST_SHA256, M.BOUND_MANIFEST_GIT_BLOB))
        self.assertEqual(M.load_bound_manifest_bytes(RAW)["repository"], M.BOUND_REPOSITORY)

    def test_03_order_stability_without_normalization(self):
        self.assertEqual(M.payload_root(list(reversed(self.payloads())))[0], M.BOUND_PAYLOAD_ROOT)
        left = [{**self.payloads()[0], "path": "caf\u00e9/x"}]
        self.assertNotEqual(M.payload_root(left)[0], M.BOUND_PAYLOAD_ROOT)
        self.assert_typed(lambda: M.payload_root([{**self.payloads()[0], "path": "cafe\u0301/x"}]))

    def test_04_exact_public_runtime_types(self):
        cases = [
            lambda: M.parse_json_document(bytearray(RAW)),
            lambda: M.parse_json_document(memoryview(RAW)),
            lambda: M.parse_json_document(RAW.decode()),
            lambda: M.payload_root(tuple(self.payloads())),
            lambda: M.payload_root(ListSubclass(self.payloads())),
            lambda: M.payload_root([DictSubclass(self.payloads()[0])]),
            lambda: M.payload_root([{**self.payloads()[0], "path": StrSubclass("safe/x")}]),
            lambda: M.payload_root([{**self.payloads()[0], "sha256": StrSubclass("0" * 64)}]),
            lambda: M.payload_root([{**self.payloads()[0], "git_blob_sha": StrSubclass("0" * 40)}]),
        ]
        for index, fn in enumerate(cases):
            with self.subTest(index=index): self.assert_typed(fn)

    def test_05_strict_utf8_duplicate_and_nonfinite_rejections(self):
        cases = [b"\xff", b'{"x":1,"x":2}', b'{"x":{"y":1,"y":2}}',
                 b'{"x":NaN}', b'{"x":Infinity}', b'{"x":-Infinity}', b'{"x":1e9999}']
        for raw in cases:
            with self.subTest(raw=raw[:30]): self.assert_typed(lambda raw=raw: M.parse_json_document(raw))

    def test_06_huge_integer_is_rejected_before_conversion(self):
        for digits in (20, 5000, 100000):
            raw = b'{"x":' + b"9" * digits + b"}"
            with self.subTest(digits=digits): self.assert_typed(lambda raw=raw: M.parse_json_document(raw))

    def test_07_raw_document_limit(self):
        self.assert_typed(lambda: M.parse_json_document(b" " * (M.MAX_DOCUMENT_BYTES + 1)))
        self.assert_typed(lambda: M.load_bound_manifest_bytes(RAW + b" " * M.MAX_DOCUMENT_BYTES))

    def test_08_depth_rejected_before_json_recursion(self):
        for depth in (65, 1200, 10000):
            raw = b'{"x":' + b"[" * depth + b"0" + b"]" * depth + b"}"
            with self.subTest(depth=depth): self.assert_typed(lambda raw=raw: M.parse_json_document(raw))

    def test_09_width_and_token_limits(self):
        wide = ("{" + ",".join(f'\"k{i}\":{i}' for i in range(300)) + "}").encode()
        huge = ("{" + ",".join(f'\"k{i}\":{i}' for i in range(5000)) + "}").encode()
        self.assert_typed(lambda: M.parse_json_document(wide))
        self.assert_typed(lambda: M.parse_json_document(huge))

    def test_10_string_length_and_surrogates(self):
        long_string = json.dumps({"x": "a" * (M.MAX_STRING_CODEPOINTS + 1)}).encode()
        for raw in (long_string, b'{"x":"\\ud800"}', b'{"\\udfff":1}'):
            with self.subTest(raw=raw[:30]): self.assert_typed(lambda raw=raw: M.parse_json_document(raw))

    def test_11_incomplete_and_unbalanced_documents_are_typed(self):
        for raw in (b'{"x":', b'}', b'{"x":"unterminated}', b'[1,2'):
            with self.subTest(raw=raw): self.assert_typed(lambda raw=raw: M.parse_json_document(raw))

    def test_12_portable_path_policy(self):
        paths = ["", "/a", "a\\b", "a/./b", "a/../b", "a//b", "a\x00b", "a\x7fb",
                 "a\x85b", "bad\u202e/x", "bad\u2066/x", "C:alias", "C:/alias", "CON/file",
                 "prn.txt/file", "COM1/file", "COM¹/file", "LPT³/file", "alias./file",
                 "alias /file", "has:colon/file", "cafe\u0301/file", "bad\ud800/x"]
        for path in paths:
            item = {**self.payloads()[0], "path": path}
            with self.subTest(path=repr(path)): self.assert_typed(lambda item=item: M.payload_root([item]))

    def test_13_valid_portable_unicode_path(self):
        item = {**self.payloads()[0], "path": "café/δ.json"}
        self.assertEqual(len(M.payload_root([item])[0]), 64)

    def test_14_entry_schema_identity_and_size_types(self):
        cases = [("sha256", None), ("sha256", 1), ("sha256", "A" * 64),
                 ("git_blob_sha", None), ("git_blob_sha", 1), ("git_blob_sha", "A" * 40),
                 ("size_bytes", True), ("size_bytes", 1.0), ("size_bytes", "1"),
                 ("size_bytes", -1), ("size_bytes", 2**63)]
        for key, value in cases:
            item = {**self.payloads()[0], key: value}
            with self.subTest(key=key, value=value): self.assert_typed(lambda item=item: M.payload_root([item]))

    def test_15_duplicate_unknown_missing_payload_entries(self):
        item = self.payloads()[0]
        self.assert_typed(lambda: M.payload_root([item, copy.deepcopy(item)]))
        self.assert_typed(lambda: M.payload_root([{**item, "unknown": 1}]))
        self.assert_typed(lambda: M.payload_root([{k: v for k, v in item.items() if k != "sha256"}]))

    def test_16_payload_array_and_entry_types(self):
        for value in (None, b"[]", {}, [None], [[]], ["x"]):
            with self.subTest(value=repr(value)): self.assert_typed(lambda value=value: M.payload_root(value))

    def test_17_bound_root_and_eligible_set_are_exact(self):
        mutations = []
        for key, value in (("repository", "other/repo"), ("repository", 1), ("cycle_id", "other"),
                           ("payload_root_sha256", "0" * 64), ("manifest_published_last", 1),
                           ("manifest_published_last", False), ("verdict", "PASS")):
            d = copy.deepcopy(DOC); d[key] = value; mutations.append(d)
        d = copy.deepcopy(DOC); d["unknown"] = 1; mutations.append(d)
        d = copy.deepcopy(DOC); d.pop("role"); mutations.append(d)
        d = copy.deepcopy(DOC); d["payloads"].pop(); mutations.append(d)
        d = copy.deepcopy(DOC); d["payloads"].append({**d["payloads"][0], "path": "extra/file"}); mutations.append(d)
        for index, d in enumerate(mutations):
            raw = json.dumps(d, ensure_ascii=False, indent=2).encode() + b"\n"
            with self.subTest(index=index): self.assert_typed(lambda raw=raw: M.load_bound_manifest_bytes(raw))

    def test_18_framing_is_digest_significant(self):
        preimage = M.canonical_preimage(self.payloads())
        variants = [preimage[:-1], preimage[:-1] + b"\r\n", b"project-om\0" + preimage,
                    b"\xef\xbb\xbf" + preimage, preimage[:-1] + b" \n"]
        self.assertTrue(all(hashlib.sha256(v).hexdigest() != M.BOUND_PAYLOAD_ROOT for v in variants))

    def test_19_git_object_reader_binds_commit_path_blob_hash_and_size(self):
        with tempfile.TemporaryDirectory() as td:
            repo = pathlib.Path(td).resolve()
            subprocess.run([M.GIT_EXECUTABLE, "init", "-q", str(repo)], check=True)
            subprocess.run([M.GIT_EXECUTABLE, "-C", str(repo), "config", "user.email", "test@example.invalid"], check=True)
            subprocess.run([M.GIT_EXECUTABLE, "-C", str(repo), "config", "user.name", "test"], check=True)
            path = "evidence/manifest.json"; target = repo / path; target.parent.mkdir(); target.write_bytes(RAW)
            subprocess.run([M.GIT_EXECUTABLE, "-C", str(repo), "add", path], check=True)
            subprocess.run([M.GIT_EXECUTABLE, "-C", str(repo), "commit", "-qm", "fixture"], check=True)
            rev = subprocess.check_output([M.GIT_EXECUTABLE, "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
            body = M.read_exact_git_blob(str(repo), rev, path, M.BOUND_MANIFEST_GIT_BLOB,
                                         M.BOUND_MANIFEST_SHA256, len(RAW))
            self.assertEqual(body, RAW)
            for args in (("0" * 40, path, M.BOUND_MANIFEST_GIT_BLOB, M.BOUND_MANIFEST_SHA256, len(RAW)),
                         (rev, "other/path", M.BOUND_MANIFEST_GIT_BLOB, M.BOUND_MANIFEST_SHA256, len(RAW)),
                         (rev, path, "0" * 40, M.BOUND_MANIFEST_SHA256, len(RAW)),
                         (rev, path, M.BOUND_MANIFEST_GIT_BLOB, "0" * 64, len(RAW)),
                         (rev, path, M.BOUND_MANIFEST_GIT_BLOB, M.BOUND_MANIFEST_SHA256, len(RAW) + 1)):
                with self.subTest(args=args[:2]): self.assert_typed(lambda args=args: M.read_exact_git_blob(str(repo), *args))

    def test_20_git_reader_rejects_repository_aliases_and_types(self):
        with tempfile.TemporaryDirectory() as td:
            base = pathlib.Path(td).resolve(); repo = base / "repo"; repo.mkdir(); alias = base / "alias"; alias.symlink_to(repo)
            args = ("0" * 40, "evidence/x", "0" * 40, "0" * 64, 0)
            for value in (str(alias), str(repo / ".." / "repo"), pathlib.Path(repo), StrSubclass(str(repo))):
                with self.subTest(value=repr(value)): self.assert_typed(lambda value=value: M.read_exact_git_blob(value, *args))

    def test_21_git_replace_refs_are_ignored(self):
        with tempfile.TemporaryDirectory() as td:
            repo = pathlib.Path(td).resolve()
            subprocess.run([M.GIT_EXECUTABLE, "init", "-q", str(repo)], check=True)
            subprocess.run([M.GIT_EXECUTABLE, "-C", str(repo), "config", "user.email", "test@example.invalid"], check=True)
            subprocess.run([M.GIT_EXECUTABLE, "-C", str(repo), "config", "user.name", "test"], check=True)
            p = repo / "x"; p.write_bytes(b"original")
            subprocess.run([M.GIT_EXECUTABLE, "-C", str(repo), "add", "x"], check=True)
            subprocess.run([M.GIT_EXECUTABLE, "-C", str(repo), "commit", "-qm", "one"], check=True)
            one = subprocess.check_output([M.GIT_EXECUTABLE, "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
            p.write_bytes(b"replacement")
            subprocess.run([M.GIT_EXECUTABLE, "-C", str(repo), "commit", "-qam", "two"], check=True)
            two = subprocess.check_output([M.GIT_EXECUTABLE, "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
            subprocess.run([M.GIT_EXECUTABLE, "-C", str(repo), "replace", one, two], check=True)
            raw = b"original"; blob = M._git_blob_sha1(raw); sha = hashlib.sha256(raw).hexdigest()
            self.assertEqual(M.read_exact_git_blob(str(repo), one, "x", blob, sha, len(raw)), raw)

    def test_22_filesystem_manifest_loader_is_fail_closed(self):
        self.assert_typed(lambda: M.load_bound_manifest(str(HERE / "cycle110-implementer-artifact-manifest.json")))
        self.assert_typed(lambda: M.load_bound_manifest(pathlib.Path("x")))

    def test_23_repeated_typed_rejections_do_not_grow_fd_count(self):
        if not pathlib.Path("/proc/self/fd").is_dir(): self.skipTest("no /proc fd view")
        before = len(os.listdir("/proc/self/fd"))
        for _ in range(200): self.assert_typed(lambda: M.parse_json_document(b'{"x":1e9999}'))
        self.assertEqual(len(os.listdir("/proc/self/fd")), before)

    def test_24_embedded_nul_repository_path_is_typed_pre_host_call(self):
        args = ("0" * 40, "evidence/x", "0" * 40, "0" * 64, 0)
        for value in ("/tmp/repo\0suffix", "\0/tmp/repo"):
            with self.subTest(value=repr(value)):
                self.assert_typed(lambda value=value: M.read_exact_git_blob(value, *args))

    def test_25_git_stdout_is_rejected_during_bounded_capture(self):
        with tempfile.TemporaryDirectory() as td:
            repo = pathlib.Path(td).resolve()
            subprocess.run([M.GIT_EXECUTABLE, "init", "-q", str(repo)], check=True)
            subprocess.run([M.GIT_EXECUTABLE, "-C", str(repo), "config", "user.email", "test@example.invalid"], check=True)
            subprocess.run([M.GIT_EXECUTABLE, "-C", str(repo), "config", "user.name", "test"], check=True)
            body = b"x" * (2 * 1024 * 1024)
            (repo / "large.bin").write_bytes(body)
            subprocess.run([M.GIT_EXECUTABLE, "-C", str(repo), "add", "large.bin"], check=True)
            subprocess.run([M.GIT_EXECUTABLE, "-C", str(repo), "commit", "-qm", "large"], check=True)
            rev = subprocess.check_output([M.GIT_EXECUTABLE, "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
            self.assert_typed(
                lambda: M.read_exact_git_blob(
                    str(repo), rev, "large.bin", M._git_blob_sha1(b""),
                    hashlib.sha256(b"").hexdigest(), 0
                )
            )
            # Includes the small rev-parse read plus at most stdout limit+1 and
            # bounded stderr; it must remain far below the 2 MiB producer body.
            self.assertTrue(M.LAST_GIT_CAPTURE_STATS["overflow_rejected"])
            self.assertLessEqual(M.LAST_GIT_CAPTURE_STATS["largest_requested_read"], M.GIT_READ_CHUNK_BYTES)
            self.assertLessEqual(M.LAST_GIT_CAPTURE_STATS["stdout_bytes_retained"], M.MAX_GIT_STDOUT_BYTES)

    def test_26_repeated_git_overflow_rejections_cleanup_processes_and_fds(self):
        if not pathlib.Path("/proc/self/fd").is_dir(): self.skipTest("no /proc fd view")
        env = {"PATH": "/usr/bin:/bin", "LC_ALL": "C", "LANG": "C"}
        command = [os.sys.executable, "-c", "import sys; sys.stdout.buffer.write(b'x'*2000000)"]
        before = len(os.listdir("/proc/self/fd"))
        for _ in range(20):
            self.assert_typed(lambda: M._bounded_git_capture(command, env))
        self.assertEqual(len(os.listdir("/proc/self/fd")), before)


if __name__ == "__main__":
    unittest.main()
