from __future__ import annotations

import copy
import hashlib
import json
import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock

import verifier_v8 as V


ROOT = pathlib.Path(__file__).resolve().parents[5]
OPERATIONS = ROOT / "fixtures" / "operations_clean"
CANDIDATE = ROOT / "fixtures" / "candidate_pr69"


def git_blob(repository: pathlib.Path, blob: str) -> bytes:
    return subprocess.run(
        ["/usr/bin/git", "--no-replace-objects", "--git-dir=" + os.fspath(repository / ".git"),
         "cat-file", "blob", blob],
        check=True, stdout=subprocess.PIPE,
        env={"PATH": "/usr/bin:/bin", "GIT_NO_REPLACE_OBJECTS": "1"},
    ).stdout


MANIFEST_RAW = git_blob(CANDIDATE, "e2b9fcfcc50416ddc07231e4173217f7b97b5441")
MANIFEST = json.loads(MANIFEST_RAW)
AUTHORITY_RAW = git_blob(OPERATIONS, V.AUTHORITY_BLOB)


def encode(value: object) -> bytes:
    return json.dumps(value, indent=2, ensure_ascii=True).encode("ascii") + b"\n"


def reroot(value: dict[str, object]) -> None:
    payloads = value["payloads"]
    assert isinstance(payloads, list)
    value["payload_count"] = len(payloads)
    value["payload_root_sha256"] = hashlib.sha256(b"".join(
        json.dumps(item, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8") + b"\n"
        for item in payloads
    )).hexdigest()


class VerifierV8Tests(unittest.TestCase):
    def test_exact_operations_loader_and_pr69_positive(self) -> None:
        self.assertEqual(
            V.verify(MANIFEST_RAW, OPERATIONS, CANDIDATE),
            {"payloads": 24, "operations_git_commands": 3, "candidate_git_commands": 32},
        )

    def test_authority_commit_path_blob_body_are_pinned(self) -> None:
        self.assertEqual(V.OPERATIONS_COMMIT, "d025cbb3446ba040730a8aa26c537d7ecf0ba78b")
        self.assertEqual(V.AUTHORITY_PATH, "research/operations/authorities/20260916T025659Z-pr67-verifier-v6-authority.json")
        self.assertEqual(V.AUTHORITY_BLOB, "d7127b45a44594f0830c4d61f4511a5bc829ce50")
        self.assertEqual(len(AUTHORITY_RAW), 1026)
        self.assertEqual(hashlib.sha256(AUTHORITY_RAW).hexdigest(), V.AUTHORITY_SHA256)

    def test_candidate_replace_refs_are_typed_reject(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = pathlib.Path(temp) / "candidate"
            shutil.copytree(CANDIDATE, root)
            attack = root / ".git" / "refs" / "replace"
            attack.mkdir()
            (attack / V.TARGET_HEAD).write_text(V.TARGET_PAYLOAD_COMMIT + "\n", encoding="ascii")
            with self.assertRaisesRegex(V.VerificationError, "CANDIDATE_ROOT_REPLACE_REFS"):
                V.verify(MANIFEST_RAW, OPERATIONS, root)

    def test_operations_replace_refs_are_typed_reject_before_candidate(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = pathlib.Path(temp) / "operations"
            shutil.copytree(OPERATIONS, root)
            attack = root / ".git" / "refs" / "replace"
            attack.mkdir()
            (attack / V.OPERATIONS_COMMIT).write_text(V.OPERATIONS_COMMIT + "\n", encoding="ascii")
            with mock.patch.object(V, "GitRepository", wraps=V.GitRepository) as repository:
                with self.assertRaisesRegex(V.VerificationError, "OPERATIONS_ROOT_REPLACE_REFS"):
                    V.verify(MANIFEST_RAW, root, CANDIDATE)
            self.assertEqual(repository.call_count, 1)

    def test_traversal_metadata_is_rejected(self) -> None:
        attacks = (
            ("shallow", b"0" * 40 + b"\n", "SHALLOW"),
            ("info/grafts", b"0" * 81 + b"\n", "GRAFTS"),
            ("objects/info/alternates", b"/tmp/objects\n", "ALTERNATES"),
            ("objects/info/http-alternates", b"https://invalid/objects\n", "HTTP_ALTERNATES"),
            ("commondir", b"../other\n", "COMMONDIR"),
            ("config.worktree", b"[core]\n\tbare = false\n", "WORKTREE_CONFIG"),
        )
        for relative, body, code in attacks:
            with self.subTest(relative=relative), tempfile.TemporaryDirectory() as temp:
                root = pathlib.Path(temp) / "candidate"
                shutil.copytree(CANDIDATE, root)
                target = root / ".git" / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(body)
                with self.assertRaisesRegex(V.VerificationError, "CANDIDATE_ROOT_" + code):
                    V.verify(MANIFEST_RAW, OPERATIONS, root)

    def test_traversal_config_is_rejected(self) -> None:
        attacks = (
            b"\n[include]\n\tpath = /tmp/hostile\n",
            b"\n[extensions]\n\tobjectFormat = sha256\n",
            b"\n[remote \"origin\"]\n\tpromisor = true\n",
            b"\n[core]\n\talternateRefsCommand = hostile\n",
        )
        for addition in attacks:
            with self.subTest(addition=addition), tempfile.TemporaryDirectory() as temp:
                root = pathlib.Path(temp) / "candidate"
                shutil.copytree(CANDIDATE, root)
                config = root / ".git" / "config"
                config.write_bytes(config.read_bytes() + addition)
                with self.assertRaisesRegex(V.VerificationError, "CANDIDATE_ROOT_CONFIG_POLICY"):
                    V.verify(MANIFEST_RAW, OPERATIONS, root)

    def test_packed_replace_ref_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = pathlib.Path(temp) / "candidate"
            shutil.copytree(CANDIDATE, root)
            (root / ".git" / "packed-refs").write_text(
                "# pack-refs with: peeled fully-peeled sorted\n" +
                V.TARGET_PAYLOAD_COMMIT + " refs/replace/" + V.TARGET_HEAD + "\n", encoding="ascii")
            with self.assertRaisesRegex(V.VerificationError, "CANDIDATE_ROOT_PACKED_REPLACE_REFS"):
                V.verify(MANIFEST_RAW, OPERATIONS, root)

    def test_ordinary_local_metadata_variants_are_safe_exact(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = pathlib.Path(temp) / "candidate"
            shutil.copytree(CANDIDATE, root)
            config = root / ".git" / "config"
            config.write_bytes(config.read_bytes() + (
                b"\n# ordinary metadata\n[user]\n\tname = Reviewer\n\temail = reviewer@example.invalid\n"
                b"[remote \"origin\"]\n\turl = https://example.invalid/repo.git\n\tfetch = +refs/heads/*:refs/remotes/origin/*\n"
                b"[branch \"review\"]\n\tremote = origin\n\tmerge = refs/heads/review\n"
            ))
            (root / ".git" / "logs").mkdir(exist_ok=True)
            (root / ".git" / "logs" / "ordinary").write_text("ignored\n", encoding="ascii")
            self.assertEqual(V.verify(MANIFEST_RAW, OPERATIONS, root)["payloads"], 24)

    def test_hostile_process_git_environment_is_ignored(self) -> None:
        hostile = {
            "GIT_DIR": os.fspath(OPERATIONS / ".git"), "GIT_WORK_TREE": "/",
            "GIT_REPLACE_REF_BASE": "refs/hostile/", "GIT_ALTERNATE_OBJECT_DIRECTORIES": "/tmp/objects",
            "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "core.repositoryformatversion", "GIT_CONFIG_VALUE_0": "99",
            "GIT_SHALLOW_FILE": "/tmp/shallow", "GIT_OBJECT_DIRECTORY": "/tmp/objects",
        }
        with mock.patch.dict(os.environ, hostile):
            self.assertEqual(V.verify(MANIFEST_RAW, OPERATIONS, CANDIDATE)["payloads"], 24)

    def test_caller_authority_parameter_is_forbidden(self) -> None:
        with self.assertRaises(TypeError):
            V.verify(MANIFEST_RAW, AUTHORITY_RAW, OPERATIONS, CANDIDATE)  # type: ignore[call-arg]

    def test_paths_are_typed_before_any_repository(self) -> None:
        for path in ("CON", "AUX.txt", "safe.txt:stream", "bad\ufdd0.txt", "bad\ud800.txt", "bad\u202e.txt", "terminal ", "terminal."):
            with self.subTest(path=repr(path)):
                value = copy.deepcopy(MANIFEST)
                value["payloads"][0]["path"] = path
                with mock.patch.object(V, "GitRepository") as repository:
                    with self.assertRaises(V.VerificationError):
                        V.verify(encode(value), OPERATIONS, CANDIDATE)
                repository.assert_not_called()

    def test_manifest_complete_set_and_mode_are_repository_bound(self) -> None:
        value = copy.deepcopy(MANIFEST)
        value["payloads"] = value["payloads"][1:]
        reroot(value)
        with self.assertRaisesRegex(V.VerificationError, "MANIFEST_PAYLOAD_SET"):
            V.verify(encode(value), OPERATIONS, CANDIDATE)

        value = copy.deepcopy(MANIFEST)
        value["payloads"][0]["mode"] = "100755"
        reroot(value)
        with self.assertRaisesRegex(V.VerificationError, "TREE_IDENTITY"):
            V.verify(encode(value), OPERATIONS, CANDIDATE)

    def test_symlinked_roots_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            link = pathlib.Path(temp) / "repo"
            link.symlink_to(CANDIDATE, target_is_directory=True)
            with self.assertRaisesRegex(V.VerificationError, "ROOT_COMPONENT_SYMLINK"):
                V.verify(MANIFEST_RAW, OPERATIONS, link)

    def test_streaming_caps_timeout_and_concurrent_output(self) -> None:
        with self.assertRaisesRegex(V.VerificationError, "COMMAND_STDOUT_LIMIT"):
            V.run_bounded(["/usr/bin/python3", "-c", "import os;os.write(1,b'x'*65536)"], cap=1024)
        with self.assertRaisesRegex(V.VerificationError, "COMMAND_STDERR_LIMIT"):
            V.run_bounded(["/usr/bin/python3", "-c", "import os;os.write(2,b'x'*65536)"], cap=1024)
        with self.assertRaisesRegex(V.VerificationError, "COMMAND_TIMEOUT"):
            V.run_bounded(["/usr/bin/python3", "-c", "import time;time.sleep(2)"], timeout=0.05)
        output = V.run_bounded([
            "/usr/bin/python3", "-c",
            "import os,threading;t=[threading.Thread(target=os.write,args=(fd,b'x'*65536)) for fd in (1,2)];[x.start() for x in t];[x.join() for x in t]",
        ], cap=131072, timeout=2.0)
        self.assertEqual(len(output), 65536)

    def test_timeout_kills_descendant_group(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            pidfile = pathlib.Path(temp) / "child.pid"
            code = ("import pathlib,subprocess,time,sys;"
                    "p=subprocess.Popen(['/usr/bin/python3','-c','import time;time.sleep(20)']);"
                    "pathlib.Path(sys.argv[1]).write_text(str(p.pid));time.sleep(20)")
            with self.assertRaisesRegex(V.VerificationError, "COMMAND_TIMEOUT"):
                V.run_bounded(["/usr/bin/python3", "-c", code, os.fspath(pidfile)], timeout=0.2)
            if pidfile.exists():
                pid = int(pidfile.read_text())
                stat_path = pathlib.Path(f"/proc/{pid}/stat")
                if stat_path.exists():
                    self.assertEqual(stat_path.read_text().split()[2], "Z")


if __name__ == "__main__":
    unittest.main(verbosity=2)
