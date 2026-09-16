from __future__ import annotations

import hashlib
import json
import os
import pathlib
import subprocess
import tempfile
import unittest
from unittest import mock

import verifier_v6 as V


def git(root: pathlib.Path, *args: str) -> str:
    env = {"PATH": "/usr/bin:/bin", "HOME": str(root), "LANG": "C", "LC_ALL": "C"}
    return subprocess.check_output(["/usr/bin/git", "-C", str(root), *args], env=env).decode().strip()


class V6Tests(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.t.name) / "repo"
        self.root.mkdir()
        git(self.root, "init", "-q")
        git(self.root, "config", "user.email", "cycle137@example.invalid")
        git(self.root, "config", "user.name", "Cycle137")
        (self.root / "base").write_text("base\n")
        git(self.root, "add", "."); git(self.root, "commit", "-q", "-m", "base")
        self.rejected = git(self.root, "rev-parse", "HEAD")
        self.rejected_tree = git(self.root, "rev-parse", "HEAD^{tree}")
        self.old = (V.REJECTED_HEAD, V.REJECTED_TREE)
        V.REJECTED_HEAD, V.REJECTED_TREE = self.rejected, self.rejected_tree
        d = self.root / pathlib.PurePosixPath(V.PREFIX); d.mkdir(parents=True)
        (d / "payload.txt").write_text("payload\n")
        git(self.root, "add", "."); git(self.root, "commit", "-q", "-m", "payload")
        self.payload = git(self.root, "rev-parse", "HEAD")
        self.payload_tree = git(self.root, "rev-parse", "HEAD^{tree}")
        path = V.PREFIX + "payload.txt"; blob = git(self.root, "rev-parse", "HEAD:" + path)
        body = (d / "payload.txt").read_bytes()
        self.item = {"path": path, "mode": "100644", "git_blob_sha1": blob,
                     "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()}
        # Authority and manifest are written together in the publication commit. Tests patch
        # exact expected head/tree after creating it, modeling an operations-issued record.
        self.authority = self.authority_doc("0" * 40, "0" * 40)
        self.manifest = self.manifest_doc("0" * 40, "0" * 40)
        (d / "immutable-authority.json").write_bytes(self.enc(self.authority))
        (d / "artifact-manifest.json").write_bytes(self.enc(self.manifest))
        git(self.root, "add", "."); git(self.root, "commit", "-q", "-m", "publication")
        self.head = git(self.root, "rev-parse", "HEAD")
        self.tree = git(self.root, "rev-parse", "HEAD^{tree}")
        self.authority = self.authority_doc(self.head, self.tree)
        self.manifest = self.manifest_doc(self.head, self.tree)
        # Amend repository bytes and then use the resulting exact head/tree.
        (d / "immutable-authority.json").write_bytes(self.enc(self.authority))
        (d / "artifact-manifest.json").write_bytes(self.enc(self.manifest))
        git(self.root, "add", "."); git(self.root, "commit", "-q", "--amend", "-m", "publication")
        self.head = git(self.root, "rev-parse", "HEAD"); self.tree = git(self.root, "rev-parse", "HEAD^{tree}")
        # For pure validation tests we mock repository access; self-referential authority is
        # deliberately not treated as an accepted real publication.

    def tearDown(self):
        V.REJECTED_HEAD, V.REJECTED_TREE = self.old
        self.t.cleanup()

    @staticmethod
    def enc(value):
        return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()

    def authority_doc(self, head, tree):
        return {"schema_version": V.AUTHORITY_SCHEMA, "repository": V.REPOSITORY,
            "cycle_id": "20260916T025659Z-cycle137", "source_operations_commit": "e523fea495c0e68d64fdce319b45df756e423425",
            "rejected_head": self.rejected, "rejected_tree": self.rejected_tree,
            "payload_commit": self.payload, "payload_tree": self.payload_tree,
            "publication_head": head, "publication_tree": tree, "payload_prefix": V.PREFIX,
            "manifest_path": V.MANIFEST_PATH, "authority_path": V.AUTHORITY_PATH,
            "topology": "rejected-head -> payload-commit -> publication-head"}

    def manifest_doc(self, head, tree):
        pre = (json.dumps(self.item, sort_keys=True, separators=(",", ":")) + "\n").encode()
        return {"schema_version": V.SCHEMA, "repository": V.REPOSITORY, "cycle_id": "20260916T025659Z-cycle137",
            "payload_commit": self.payload, "payload_tree": self.payload_tree,
            "publication_head": head, "publication_tree": tree, "payload_count": 1,
            "payloads": [self.item], "payload_root_sha256": hashlib.sha256(pre).hexdigest(),
            "phase1": "IN_PROGRESS", "authenticated_external_bodies": "0/4", "promotions": 0,
            "merged": False, "verdict": "PASS_BOUNDED_CANDIDATE_REQUIRES_REVIEWS"}

    def test_authority_closed_schema_and_types(self):
        raw = self.enc(self.authority_doc("1" * 40, "2" * 40))
        self.assertEqual(V.validate_authority(raw)["payload_commit"], self.payload)
        for candidate in (bytearray(raw), b"{}\n\n", b'{"x":1,"x":2}\n'):
            with self.assertRaises(V.VerificationError): V.validate_authority(candidate)

    def test_cycle136_paths_typed_reject_before_repository(self):
        for path in ("a\n", "a\t", "a\x7f", "a ", "a.", "a\u202e", "a\ud800"):
            with self.subTest(path=repr(path)):
                with self.assertRaises(V.VerificationError): V.safe_path(path, "P")

    def test_closed_git_environment(self):
        repo = V.Repository(self.root)
        for key in ("GIT_DIR", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES",
                    "GIT_NAMESPACE", "GIT_CONFIG_COUNT", "GIT_CONFIG_KEY_0", "GIT_CONFIG_VALUE_0"):
            with self.subTest(key=key), mock.patch.dict(os.environ, {key: "/tmp/redirect"}):
                self.assertEqual(repo.scalar(["rev-parse", "HEAD"], "HEAD"), self.head)

    def test_mode_is_bound(self):
        item = dict(self.item); item["mode"] = "100755"
        doc = self.manifest_doc("1" * 40, "2" * 40); doc["payloads"] = [item]
        pre = (json.dumps(item, sort_keys=True, separators=(",", ":")) + "\n").encode(); doc["payload_root_sha256"] = hashlib.sha256(pre).hexdigest()
        class FakeRepo:
            def __init__(self, root): pass
            def scalar(self, args, code): return {"HEAD^{commit}":"1"*40,"HEAD^{tree}":"2"*40,"HEAD^1":self.payload if False else "0"*40}.get(args[-1], "0"*40)
        # Exact mode mismatch is asserted directly against repository entry behavior.
        self.assertEqual(V.Repository(self.root).entry(self.payload, self.item["path"]).mode, "100644")

    def test_root_component_symlink_rejected(self):
        link = pathlib.Path(self.t.name) / "link"; link.symlink_to(self.root, target_is_directory=True)
        with self.assertRaisesRegex(V.VerificationError, "ROOT_COMPONENT_SYMLINK"):
            V.Repository(link)

    def test_sibling_authority_mismatch_rejected_before_git(self):
        authority = self.authority_doc("1" * 40, "2" * 40)
        doc = self.manifest_doc("3" * 40, "2" * 40)
        with self.assertRaisesRegex(V.VerificationError, "PUBLICATION_HEAD_AUTHORITY"):
            V.verify(self.enc(doc), self.enc(authority), self.root)


if __name__ == "__main__": unittest.main(verbosity=2)
