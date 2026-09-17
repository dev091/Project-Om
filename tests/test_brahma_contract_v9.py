"""Cycle142 regressions for the repository/operations-backed Brahma verifier-v9."""

from __future__ import annotations

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock

from src.brahma import evidence_adapter as adapter
from src.brahma.evidence_adapter import load_evidence_package, verify_evidence_receipt
from tests import test_brahma_safe_water_contract as legacy


TARGET = "7ed090e40f0c3afd0246f72adfc92556e2c6ba39"
PARENT = "c60e3c73caf693f6698973698999481d97a4a042"


class BrahmaContractV9Tests(unittest.TestCase):
    @staticmethod
    def git(root: Path, *arguments: str, input_text: str | None = None) -> str:
        result = subprocess.run(
            ("/usr/bin/git", "-C", str(root), *arguments), input=input_text,
            text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False,
        )
        if result.returncode:
            raise RuntimeError(result.stderr.strip())
        return result.stdout.strip()

    @classmethod
    def setUpClass(cls) -> None:
        cls.temporary = tempfile.TemporaryDirectory(prefix="project-om-v9-regressions-")
        cls.base = Path(cls.temporary.name)
        cls.target = cls.base / "target"
        subprocess.run(("/usr/bin/git", "clone", "-q", "--no-hardlinks", str(legacy.ROOT),
                        str(cls.target)), check=True)
        subprocess.run(("/usr/bin/git", "-C", str(cls.target), "checkout", "-q",
                        "--detach", TARGET), check=True)
        subprocess.run(("/usr/bin/git", "-C", str(cls.target), "remote", "set-url",
                        "origin", "https://github.com/dev091/Project-Om.git"), check=True)
        cls.authority = cls.base / "authority"
        cls.authority.mkdir()
        legacy.BrahmaSafeWaterContractTests.authority_root = cls.authority
        legacy.BrahmaSafeWaterContractTests._materialize_exact_authority()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.temporary.cleanup()

    def load(self, target: Path | None = None, authority: Path | None = None):
        return load_evidence_package(target or self.target,
                                     authority_repository_root=authority or self.authority)

    def test_exact_published_pr22_and_external_authority_accept(self) -> None:
        receipt = self.load()
        verify_evidence_receipt(receipt)
        self.assertEqual(receipt.authorized_target_revision, TARGET)
        self.assertEqual(receipt.authorized_target_pull_request, 22)
        self.assertEqual(receipt.operations_authority_commit,
                         "8610c735f62efb7b91f10813ab8f2cfbf6ee5221")

    def test_unpublished_same_tree_sibling_rejects(self) -> None:
        with tempfile.TemporaryDirectory(dir=self.base) as temporary:
            sibling = Path(temporary) / "sibling"
            subprocess.run(("/usr/bin/git", "clone", "-q", "--no-hardlinks",
                            str(self.target), str(sibling)), check=True)
            tree = self.git(sibling, "rev-parse", TARGET + "^{tree}")
            # The temporary fixture must not depend on a developer's global
            # Git identity. These settings apply to this one command only.
            commit = self.git(
                sibling, "-c", "user.name=Project OM Test Fixture",
                "-c", "user.email=fixture@project-om.invalid",
                "commit-tree", tree, "-p", PARENT,
                input_text="unpublished same-tree sibling\n",
            )
            self.git(sibling, "update-ref", "HEAD", commit)
            with self.assertRaises(ValueError):
                self.load(target=sibling)

    def test_forged_authority_target_pair_rejects(self) -> None:
        with tempfile.TemporaryDirectory(dir=self.base) as temporary:
            forged = Path(temporary) / "authority"
            shutil.copytree(self.authority, forged)
            path = forged / legacy.AUTHORITY_REL
            path.write_text(path.read_text().replace('"pull_request":22',
                                                      '"pull_request":999'))
            with self.assertRaises(ValueError):
                self.load(authority=forged)

    def test_all_trusted_worktree_mode_substitutions_reject(self) -> None:
        for relative in legacy.TRUSTED_PATHS:
            path = self.target / relative
            original = path.stat().st_mode & 0o777
            path.chmod(0o755)
            try:
                with self.subTest(path=relative), self.assertRaises(ValueError):
                    self.load()
            finally:
                path.chmod(original)
        authority_path = self.authority / legacy.AUTHORITY_REL
        authority_path.chmod(0o755)
        try:
            with self.assertRaises(ValueError):
                self.load()
        finally:
            authority_path.chmod(0o644)

    def test_symlinked_root_and_every_trusted_parent_class_reject(self) -> None:
        with tempfile.TemporaryDirectory(dir=self.base) as temporary:
            root_link = Path(temporary) / "target-link"
            root_link.symlink_to(self.target, target_is_directory=True)
            with self.assertRaises(ValueError):
                self.load(target=root_link)
            authority_link = Path(temporary) / "authority-link"
            authority_link.symlink_to(self.authority, target_is_directory=True)
            with self.assertRaises(ValueError):
                self.load(authority=authority_link)

        attacks = (
            (self.target / "src/brahma", self.target / "src/brahma-real"),
            (self.target / "research/evidence/packages",
             self.target / "research/evidence/packages-real"),
            (self.authority / "research/operations/authorities",
             self.authority / "research/operations/authorities-real"),
        )
        for path, real in attacks:
            path.rename(real)
            path.symlink_to(real.name, target_is_directory=True)
            try:
                with self.subTest(path=str(path)), self.assertRaises(ValueError):
                    self.load()
            finally:
                path.unlink()
                real.rename(path)

    def test_traversal_metadata_rejects_before_candidate_operations(self) -> None:
        attacks = (
            ("shallow", b"0" * 40 + b"\n"),
            ("info/grafts", b"0" * 81 + b"\n"),
            ("objects/info/alternates", b"/tmp/objects\n"),
            ("objects/info/http-alternates", b"https://invalid/objects\n"),
            ("commondir", b"../other\n"),
            ("config.worktree", b"[core]\n\tbare = false\n"),
        )
        for relative, body in attacks:
            with self.subTest(relative=relative), tempfile.TemporaryDirectory(
                    dir=self.base) as temporary:
                authority = Path(temporary) / "authority"
                shutil.copytree(self.authority, authority)
                attack = authority / ".git" / relative
                attack.parent.mkdir(parents=True, exist_ok=True)
                attack.write_bytes(body)
                with mock.patch.object(adapter, "_GitRepository",
                                       wraps=adapter._GitRepository) as repository:
                    with self.assertRaises(ValueError):
                        self.load(authority=authority)
                self.assertEqual(repository.call_count, 2)

    def test_hostile_caller_git_environment_is_ignored(self) -> None:
        hostile = {
            "GIT_DIR": str(self.authority / ".git"), "GIT_WORK_TREE": "/",
            "GIT_REPLACE_REF_BASE": "refs/hostile/",
            "GIT_ALTERNATE_OBJECT_DIRECTORIES": "/tmp/objects",
            "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "core.repositoryformatversion",
            "GIT_CONFIG_VALUE_0": "99", "GIT_SHALLOW_FILE": "/tmp/shallow",
            "GIT_OBJECT_DIRECTORY": "/tmp/objects",
        }
        with mock.patch.dict(os.environ, hostile):
            verify_evidence_receipt(self.load())

    def test_bounded_streaming_timeout_and_cleanup(self) -> None:
        env = {"PATH": "/usr/bin:/bin"}
        with self.assertRaises(ValueError):
            adapter._bounded(["/usr/bin/python3", "-c",
                              "import os;os.write(1,b'x'*65536)"], env=env, cap=1024)
        with self.assertRaises(ValueError):
            adapter._bounded(["/usr/bin/python3", "-c",
                              "import os;os.write(2,b'x'*65536)"], env=env, cap=1024)
        with self.assertRaises(ValueError):
            adapter._bounded(["/usr/bin/python3", "-c", "import time;time.sleep(2)"],
                             env=env, timeout=0.05)
        output = adapter._bounded([
            "/usr/bin/python3", "-c",
            "import os,threading;t=[threading.Thread(target=os.write,args=(f,b'x'*65536)) "
            "for f in (1,2)];[x.start() for x in t];[x.join() for x in t]",
        ], env=env, cap=131072, timeout=2.0)
        self.assertEqual(len(output), 65536)


if __name__ == "__main__":
    unittest.main(verbosity=2)
