from __future__ import annotations

import copy
import hashlib
import json
import os
import pathlib
import tempfile
import unittest
from unittest import mock

import verifier_v6_1 as V


HERE = pathlib.Path(__file__).resolve().parent
ROOT = pathlib.Path(
    os.environ.get("PROJECT_OM_PR67_CHECKOUT", os.fspath(pathlib.Path.cwd() / "cycle137_pr67_exact_v1"))
).resolve()
MANIFEST_RAW = pathlib.Path(
    os.environ.get("PROJECT_OM_PR67_MANIFEST", os.fspath(HERE / "target-manifest.json"))
).read_bytes()
AUTHORITY_RAW = pathlib.Path(
    os.environ.get("PROJECT_OM_EXTERNAL_AUTHORITY", os.fspath(pathlib.Path.cwd() / "external-authority.json"))
).read_bytes()


def encode(value: object) -> bytes:
    return json.dumps(value, indent=2, ensure_ascii=False).encode("utf-8") + b"\n"


def reroot(document: dict) -> bytes:
    items = document["payloads"]
    preimage = b"".join(
        json.dumps(item, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8") + b"\n"
        for item in items
    )
    document["payload_count"] = len(items)
    document["payload_root_sha256"] = hashlib.sha256(preimage).hexdigest()
    return encode(document)


class VerifierV61Tests(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads(MANIFEST_RAW)
        self.authority = json.loads(AUTHORITY_RAW)

    def assert_pre_repository_reject(self, manifest_raw, authority_raw, code):
        with mock.patch.object(V, "Repository") as repository:
            with self.assertRaisesRegex(V.VerificationError, code):
                V.verify(manifest_raw, authority_raw, ROOT)
        repository.assert_not_called()

    def test_exact_pr67_external_authority_positive(self):
        self.assertEqual(V.verify(MANIFEST_RAW, AUTHORITY_RAW, ROOT), {"payloads": 8, "git_commands": 18})

    def test_authority_exact_blob_and_closed_schema(self):
        value = copy.deepcopy(self.authority)
        value["publication_head"] = "1" * 40
        self.assert_pre_repository_reject(MANIFEST_RAW, encode(value), "AUTHORITY_BLOB_IDENTITY")
        value = copy.deepcopy(self.authority)
        value["extra"] = True
        self.assert_pre_repository_reject(MANIFEST_RAW, encode(value), "AUTHORITY_BLOB_IDENTITY")

    def test_candidate_publication_self_authority_forbidden(self):
        value = copy.deepcopy(self.manifest)
        value["publication_head"] = self.authority["publication_head"]
        value["publication_tree"] = self.authority["publication_tree"]
        self.assert_pre_repository_reject(encode(value), AUTHORITY_RAW, "MANIFEST_SELF_AUTHORITY_FORBIDDEN")

    def test_sibling_payload_revision_rejected_before_git(self):
        value = copy.deepcopy(self.manifest)
        value["payload_commit"] = "1" * 40
        self.assert_pre_repository_reject(encode(value), AUTHORITY_RAW, "MANIFEST_PAYLOAD_COMMIT_AUTHORITY")

    def test_cycle136_unsafe_paths_typed_before_git(self):
        for path in ("a\n", "a\t", "a\x7f", "a ", "a.", "a\u202e"):
            with self.subTest(path=repr(path)):
                value = copy.deepcopy(self.manifest)
                value["payloads"][0]["path"] = path
                self.assert_pre_repository_reject(encode(value), AUTHORITY_RAW, "PATH")

    def test_lone_surrogate_typed_before_git(self):
        value = copy.deepcopy(self.manifest)
        value["payloads"][0]["path"] = "bad\ud800.log"
        raw = json.dumps(value, indent=2, ensure_ascii=True).encode("ascii") + b"\n"
        self.assert_pre_repository_reject(raw, AUTHORITY_RAW, "UNICODE_SCALAR")

    def test_mode_is_repository_bound(self):
        value = copy.deepcopy(self.manifest)
        value["payloads"][0]["mode"] = "100755"
        with self.assertRaisesRegex(V.VerificationError, "TREE_IDENTITY"):
            V.verify(reroot(value), AUTHORITY_RAW, ROOT)

    def test_complete_payload_set_is_repository_derived(self):
        value = copy.deepcopy(self.manifest)
        value["payloads"] = value["payloads"][1:]
        with self.assertRaisesRegex(V.VerificationError, "MANIFEST_PAYLOAD_SET"):
            V.verify(reroot(value), AUTHORITY_RAW, ROOT)

    def test_symlinked_root_component_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            link = pathlib.Path(temp) / "via"
            link.symlink_to(ROOT.parent, target_is_directory=True)
            aliased = link / ROOT.name
            with self.assertRaisesRegex(V.VerificationError, "ROOT_COMPONENT_SYMLINK"):
                V.verify(MANIFEST_RAW, AUTHORITY_RAW, aliased)

    def test_inherited_git_dir_is_ignored(self):
        with mock.patch.dict(os.environ, {"GIT_DIR": os.fspath((HERE / "cycle136_pr65_metrology_exact/.git").resolve())}):
            self.assertEqual(V.verify(MANIFEST_RAW, AUTHORITY_RAW, ROOT)["payloads"], 8)

    def test_exact_framing_duplicate_and_types(self):
        for raw in (MANIFEST_RAW[:-1], MANIFEST_RAW + b"\n", b" " + MANIFEST_RAW):
            with self.subTest(raw=repr(raw[:12])):
                self.assert_pre_repository_reject(raw, AUTHORITY_RAW, "MANIFEST_FRAMING")
        duplicate = MANIFEST_RAW.replace(b"{\n", b'{\n  "schema_version": "wrong",\n', 1)
        self.assert_pre_repository_reject(duplicate, AUTHORITY_RAW, "MANIFEST_DUPLICATE_KEY")
        value = copy.deepcopy(self.manifest)
        value["payload_count"] = True
        self.assert_pre_repository_reject(encode(value), AUTHORITY_RAW, "MANIFEST_COUNT_TYPE")

    def test_manifest_bytes_are_exact_repository_bytes(self):
        value = copy.deepcopy(self.manifest)
        raw = encode(value).replace(b'"payload_count": 8', b'"payload_count": 8 ')
        with self.assertRaisesRegex(V.VerificationError, "MANIFEST_REPOSITORY_BYTES"):
            V.verify(raw, AUTHORITY_RAW, ROOT)


if __name__ == "__main__":
    unittest.main(verbosity=2)
