from __future__ import annotations

import copy
import json
import os
import pathlib
import subprocess
import unittest
from unittest import mock

import rejected_verifier_v6_1 as OLD
import verifier_v7 as V


BASE = pathlib.Path(__file__).resolve().parents[1]
OPERATIONS = BASE / "ops_exact1"
CANDIDATE = BASE / "candidate_exact1"
PR67 = BASE / "pr67_exact"


def git_blob(repository: pathlib.Path, blob: str) -> bytes:
    return subprocess.run(
        ["git", "--git-dir=" + os.fspath(repository / ".git"), "cat-file", "blob", blob],
        check=True,
        stdout=subprocess.PIPE,
    ).stdout


MANIFEST_RAW = git_blob(CANDIDATE, "b0741379fdb616b83872e09eca61e22fb48d3bd9")
AUTHORITY_RAW = git_blob(OPERATIONS, V.AUTHORITY_BLOB)
OLD_MANIFEST_RAW = git_blob(PR67, "19df208bdb678ea9344cf29df3a4170ccea2d2a2")


def encode(value: object) -> bytes:
    return json.dumps(value, indent=2, ensure_ascii=False).encode("utf-8") + b"\n"


class VerifierV7Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.manifest = json.loads(MANIFEST_RAW)

    def test_reproduces_caller_held_authority_unsafe_accept(self) -> None:
        detached = bytes(bytearray(AUTHORITY_RAW))
        self.assertEqual(
            OLD.verify(OLD_MANIFEST_RAW, detached, PR67),
            {"payloads": 8, "git_commands": 18},
        )

    def test_v7_has_no_caller_authority_parameter(self) -> None:
        with self.assertRaises(TypeError):
            V.verify(MANIFEST_RAW, AUTHORITY_RAW, OPERATIONS, CANDIDATE)  # type: ignore[call-arg]

    def test_exact_operations_loader_and_pr68_positive(self) -> None:
        result = V.verify(MANIFEST_RAW, OPERATIONS, CANDIDATE)
        self.assertEqual(result["payloads"], 15)
        self.assertEqual(result["operations_git_commands"], 3)
        self.assertEqual(result["candidate_git_commands"], 24)

    def test_hostile_git_environment_is_ignored(self) -> None:
        with mock.patch.dict(os.environ, {"GIT_DIR": os.fspath(PR67 / ".git"), "GIT_WORK_TREE": "/"}):
            self.assertEqual(V.verify(MANIFEST_RAW, OPERATIONS, CANDIDATE)["payloads"], 15)

    def test_safety_paths_are_typed_before_any_git(self) -> None:
        unsafe = (
            "CON", "AUX.txt", "COM1.log", "NUL.json", "safe.txt:stream",
            "bad\ufdd0.txt", "bad\ud800.txt", "bad\u202e.txt", "bad\x00.txt",
            "terminal ", "terminal.",
        )
        for path in unsafe:
            with self.subTest(path=repr(path)):
                value = copy.deepcopy(self.manifest)
                value["payloads"][0]["path"] = path
                raw = json.dumps(value, indent=2, ensure_ascii=True).encode("ascii") + b"\n"
                with mock.patch.object(V, "GitRepository") as repository:
                    with self.assertRaises(V.VerificationError):
                        V.verify(raw, OPERATIONS, CANDIDATE)
                repository.assert_not_called()

    def test_operations_substitution_rejected_before_candidate_repository(self) -> None:
        class FakeOperations:
            commands = 2
            def scalar(self, arguments, label):
                return V.OPERATIONS_COMMIT
            def entry(self, revision, path):
                return V.Entry("100644", V.AUTHORITY_BLOB, V.AUTHORITY_PATH)
            def run(self, arguments, cap=V.MAX_OUTPUT):
                return AUTHORITY_RAW[:-1] + b" "

        with mock.patch.object(V, "GitRepository", side_effect=[FakeOperations()]) as repository:
            with self.assertRaisesRegex(V.VerificationError, "AUTHORITY_BODY_IDENTITY"):
                V.verify(MANIFEST_RAW, OPERATIONS, CANDIDATE)
        self.assertEqual(repository.call_count, 1)

    def test_authority_commit_path_blob_constants_are_pinned(self) -> None:
        self.assertEqual(V.OPERATIONS_COMMIT, "d025cbb3446ba040730a8aa26c537d7ecf0ba78b")
        self.assertEqual(V.AUTHORITY_BLOB, "d7127b45a44594f0830c4d61f4511a5bc829ce50")
        self.assertEqual(len(AUTHORITY_RAW), 1026)
        self.assertEqual(__import__("hashlib").sha256(AUTHORITY_RAW).hexdigest(), V.AUTHORITY_SHA256)

    def test_streaming_stdout_cap(self) -> None:
        with self.assertRaisesRegex(V.VerificationError, "COMMAND_STDOUT_LIMIT"):
            V.run_bounded(["/usr/bin/python3", "-c", "import os; os.write(1,b'x'*65536)"], cap=1024)

    def test_streaming_stderr_cap(self) -> None:
        with self.assertRaisesRegex(V.VerificationError, "COMMAND_STDERR_LIMIT"):
            V.run_bounded(["/usr/bin/python3", "-c", "import os; os.write(2,b'x'*65536)"], cap=1024)

    def test_timeout_kills_process_group(self) -> None:
        with self.assertRaisesRegex(V.VerificationError, "COMMAND_TIMEOUT"):
            V.run_bounded(["/usr/bin/python3", "-c", "import time; time.sleep(2)"], timeout=0.05)

    def test_symlinked_operations_and_candidate_roots_rejected(self) -> None:
        import tempfile
        with tempfile.TemporaryDirectory() as temp:
            link = pathlib.Path(temp) / "repo"
            link.symlink_to(OPERATIONS, target_is_directory=True)
            with self.assertRaisesRegex(V.VerificationError, "ROOT_COMPONENT_SYMLINK"):
                V.load_authority(link)
            link.unlink()
            link.symlink_to(CANDIDATE, target_is_directory=True)
            with self.assertRaisesRegex(V.VerificationError, "ROOT_COMPONENT_SYMLINK"):
                V.verify(MANIFEST_RAW, OPERATIONS, link)

    def test_manifest_complete_set_and_mode_are_repository_bound(self) -> None:
        value = copy.deepcopy(self.manifest)
        value["payloads"] = value["payloads"][1:]
        value["payload_count"] = len(value["payloads"])
        preimage = b"".join(
            json.dumps(item, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode() + b"\n"
            for item in value["payloads"]
        )
        value["payload_root_sha256"] = __import__("hashlib").sha256(preimage).hexdigest()
        with self.assertRaisesRegex(V.VerificationError, "MANIFEST_PAYLOAD_SET"):
            V.verify(encode(value), OPERATIONS, CANDIDATE)

        value = copy.deepcopy(self.manifest)
        value["payloads"][0]["mode"] = "100755"
        preimage = b"".join(
            json.dumps(item, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode() + b"\n"
            for item in value["payloads"]
        )
        value["payload_root_sha256"] = __import__("hashlib").sha256(preimage).hexdigest()
        with self.assertRaisesRegex(V.VerificationError, "TREE_IDENTITY"):
            V.verify(encode(value), OPERATIONS, CANDIDATE)


if __name__ == "__main__":
    unittest.main(verbosity=2)
