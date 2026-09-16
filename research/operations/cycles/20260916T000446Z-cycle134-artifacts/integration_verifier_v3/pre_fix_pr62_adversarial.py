from __future__ import annotations

import contextlib
import copy
import hashlib
import importlib.util
import io
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[5]
CANDIDATE = ROOT / "research/operations/cycles/20260915T230018Z-cycle133-artifacts/integration_verifier_v2"
SOURCE_MAP = ROOT / "research/operations/cycles/20260915T220753Z-cycle132-artifacts/integration_candidate/source-map.json"


def load_verifier():
    spec = importlib.util.spec_from_file_location("cycle133_safety_verifier", CANDIDATE / "verify_source_map_v2.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


V = load_verifier()
MAP_RAW = SOURCE_MAP.read_bytes()
AUTH_RAW = (CANDIDATE / "source-map-authority.json").read_bytes()
DOCUMENT = json.loads(MAP_RAW)


class LocalByteReader:
    """Deliberately non-Git reader proving the public bypass is accepted."""

    def __init__(self, root: pathlib.Path):
        self.root = root
        self.calls: list[tuple[str, str]] = []
        self.trees = {entry["selected_commit"]: entry["selected_tree"] for entry in DOCUMENT["entries"]}

    def tree(self, commit: str) -> str:
        self.calls.append(("tree", commit))
        return self.trees[commit]

    def entry(self, commit: str, path: str, expected_size: int):
        self.calls.append(("entry", path))
        raw = (self.root / pathlib.PurePosixPath(path)).read_bytes()
        return V.VerifiedEntry(path, "100755" if os.access(self.root / path, os.X_OK) else "100644",
                               V._git_blob(raw), len(raw)), raw


class ExactReader(LocalByteReader):
    def entry(self, commit: str, path: str, expected_size: int):
        self.calls.append(("entry", path))
        raw = (self.root / pathlib.PurePosixPath(path)).read_bytes()
        item = next(entry for entry in DOCUMENT["entries"] if entry["path"] == path)
        return V.VerifiedEntry(path, item["mode"], item["git_blob_sha1"], len(raw)), raw


class EvilBytes(bytes):
    pass


class AdversarialTests(unittest.TestCase):
    def assert_untyped(self, function, expected: type[BaseException]):
        with self.assertRaises(expected) as caught:
            function()
        self.assertNotIsInstance(caught.exception, V.VerificationError)

    def test_01_caller_reader_bypasses_git_object_authority(self):
        reader = ExactReader(ROOT)
        self.assertEqual(V.verify(MAP_RAW, AUTH_RAW, ROOT, reader), {"entries": 233, "sources": 3})
        self.assertEqual(len(reader.calls), 236)

    def test_02_bytes_subclasses_are_accepted(self):
        reader = ExactReader(ROOT)
        self.assertEqual(V.verify(EvilBytes(MAP_RAW), EvilBytes(AUTH_RAW), ROOT, reader)["entries"], 233)

    def test_03_authority_bytearray_is_accepted(self):
        self.assertEqual(V.verify(MAP_RAW, bytearray(AUTH_RAW), ROOT, ExactReader(ROOT))["entries"], 233)

    def test_04_source_map_bytearray_is_accepted(self):
        self.assertEqual(V.verify(bytearray(MAP_RAW), AUTH_RAW, ROOT, ExactReader(ROOT))["entries"], 233)

    def test_05_authority_none_raises_untyped_typeerror(self):
        self.assert_untyped(lambda: V.verify(MAP_RAW, None, ROOT, ExactReader(ROOT)), TypeError)

    def test_06_source_map_none_raises_untyped_attributeerror(self):
        self.assert_untyped(lambda: V.verify(None, AUTH_RAW, ROOT, ExactReader(ROOT)), AttributeError)

    def test_07_malformed_reader_raises_untyped_attributeerror(self):
        self.assert_untyped(lambda: V.verify(MAP_RAW, AUTH_RAW, ROOT, object()), AttributeError)

    def test_08_malformed_reader_tuple_raises_untyped_valueerror(self):
        reader = ExactReader(ROOT)
        reader.entry = lambda *args: (V.VerifiedEntry("x", "100644", "0" * 40, 0),)  # type: ignore[method-assign]
        self.assert_untyped(lambda: V.verify(MAP_RAW, AUTH_RAW, ROOT, reader), ValueError)

    def test_09_root_string_raises_untyped_after_repository_calls(self):
        reader = ExactReader(ROOT)
        self.assert_untyped(lambda: V.verify(MAP_RAW, AUTH_RAW, "not-a-path", reader), AttributeError)
        self.assertGreaterEqual(len(reader.calls), 3)

    def test_10_symlink_escape_is_checked_after_git_and_hash_callbacks(self):
        first = DOCUMENT["entries"][0]
        reader = ExactReader(ROOT)
        with tempfile.TemporaryDirectory() as td:
            fake_root = pathlib.Path(td) / "repo"
            fake_root.mkdir()
            outside = pathlib.Path(td) / "outside"
            outside.write_bytes((ROOT / first["path"]).read_bytes())
            local = fake_root / first["path"]
            local.parent.mkdir(parents=True)
            local.symlink_to(outside)
            with self.assertRaisesRegex(V.VerificationError, "LOCAL_PATH_ESCAPE_OR_TYPE"):
                V.verify(MAP_RAW, AUTH_RAW, fake_root, reader)
        self.assertEqual(reader.calls[:3], [
            ("tree", DOCUMENT["entries"][0]["selected_commit"]),
            ("tree", next(e for e in DOCUMENT["entries"] if e["selected_source"] == "pr48")["selected_commit"]),
            ("tree", next(e for e in DOCUMENT["entries"] if e["selected_source"] == "pr60")["selected_commit"]),
        ])
        self.assertEqual(reader.calls[3][0], "entry")

    def test_11_path_substitution_fake_git_gets_repository_backed_pass(self):
        with tempfile.TemporaryDirectory() as td:
            script = pathlib.Path(td) / "git"
            script.write_text(textwrap.dedent(f"""\
                #!{sys.executable}
                import json, pathlib, os, sys
                args = sys.argv[1:]
                root = pathlib.Path(args[args.index('-C') + 1])
                doc = json.loads((root / {str(SOURCE_MAP.relative_to(ROOT))!r}).read_text())
                command = args[args.index('-C') + 2]
                if command == 'rev-parse':
                    commit = args[-1].split('^')[0]
                    print(next(e['selected_tree'] for e in doc['entries'] if e['selected_commit'] == commit))
                elif command == 'ls-tree':
                    commit, path = args[args.index('ls-tree') + 2], args[-1]
                    e = next(e for e in doc['entries'] if e['selected_commit'] == commit and e['path'] == path)
                    os.write(1, (e['mode'] + ' blob ' + e['git_blob_sha1'] + '\\t' + path).encode() + b'\\0')
                elif command == 'cat-file':
                    blob = args[-1]
                    e = next(e for e in doc['entries'] if e['git_blob_sha1'] == blob)
                    os.write(1, (root / e['path']).read_bytes())
                else:
                    raise SystemExit(2)
                """), encoding="utf-8")
            script.chmod(0o755)
            old = os.environ.get("PATH", "")
            os.environ["PATH"] = td + os.pathsep + old
            try:
                self.assertEqual(V.verify(MAP_RAW, AUTH_RAW, ROOT), {"entries": 233, "sources": 3})
            finally:
                os.environ["PATH"] = old

    def test_12_git_stderr_backpressure_can_deadlock_before_timeout(self):
        with tempfile.TemporaryDirectory() as td:
            fake = pathlib.Path(td) / "git"
            fake.write_text("#!/bin/sh\npython -c 'import sys; sys.stderr.write(\"x\"*1048576); sys.stderr.flush()'\n", encoding="utf-8")
            fake.chmod(0o755)
            probe = pathlib.Path(td) / "probe.py"
            probe.write_text(textwrap.dedent(f"""\
                import importlib.util, os, pathlib, sys
                p = pathlib.Path({str(CANDIDATE / 'verify_source_map_v2.py')!r})
                s = importlib.util.spec_from_file_location('v', p); m = importlib.util.module_from_spec(s); sys.modules['v']=m; s.loader.exec_module(m)
                os.environ['PATH'] = {td!r} + os.pathsep + os.environ.get('PATH','')
                m.GitReader(pathlib.Path('.')).tree('0'*40)
                """), encoding="utf-8")
            with self.assertRaises(subprocess.TimeoutExpired):
                subprocess.run([sys.executable, os.fspath(probe)], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               timeout=2, check=False)

    def test_13_manifest_payload_root_and_all_blob_identities(self):
        manifest = json.loads((CANDIDATE / "artifact-manifest.json").read_text())
        lines = []
        for item in manifest["payloads"]:
            raw = (ROOT / item["path"]).read_bytes()
            self.assertEqual(len(raw), item["bytes"])
            self.assertEqual(hashlib.sha256(raw).hexdigest(), item["sha256"])
            self.assertEqual(V._git_blob(raw), item["git_blob_sha1"])
            lines.append(json.dumps(item, sort_keys=True, separators=(",", ":")).encode() + b"\n")
        preimage = b"".join(sorted(lines, key=lambda line: json.loads(line)["path"].encode()))
        self.assertEqual(len(preimage), 7123)
        self.assertEqual(hashlib.sha256(preimage).hexdigest(),
                         "58e05dd8ec7c44e7f2d5139812b903e1cd74f9ae3d2e34a5e7d228fccc840bb3")


if __name__ == "__main__":
    unittest.main(verbosity=2)
