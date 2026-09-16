from __future__ import annotations

import copy
import hashlib
import json
import os
import pathlib
import unittest
from unittest import mock

import verifier_v6_1 as V


HERE = pathlib.Path(__file__).resolve().parent
MANIFEST_RAW = (HERE / "target-manifest.json").read_bytes()
AUTHORITY_RAW = (HERE / "external-authority.json").read_bytes()
ROOT = pathlib.Path(os.environ["PROJECT_OM_PR67_CHECKOUT"]).resolve()


def encode(value: object) -> bytes:
    return json.dumps(value, indent=2, ensure_ascii=False).encode("utf-8") + b"\n"


def reroot(value: dict) -> bytes:
    items = value["payloads"]
    preimage = b"".join(
        json.dumps(item, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8") + b"\n"
        for item in items
    )
    value["payload_count"] = len(items)
    value["payload_root_sha256"] = hashlib.sha256(preimage).hexdigest()
    return encode(value)


class IndependentMetrologyProbes(unittest.TestCase):
    def setUp(self) -> None:
        self.manifest = json.loads(MANIFEST_RAW)
        self.authority = json.loads(AUTHORITY_RAW)

    def assert_reject(self, manifest: bytes, authority: bytes, pattern: str) -> None:
        with self.assertRaisesRegex(V.VerificationError, pattern):
            V.verify(manifest, authority, ROOT)

    def test_exact_direct_verification_and_command_count(self) -> None:
        calls: list[tuple[str, ...]] = []
        original = V.Repository.run

        def counted(repository, args, limit=V.MAX_OUTPUT):
            calls.append(tuple(args))
            return original(repository, args, limit)

        with mock.patch.object(V.Repository, "run", counted):
            result = V.verify(MANIFEST_RAW, AUTHORITY_RAW, ROOT)
        self.assertEqual(result, {"payloads": 8, "git_commands": 18})
        self.assertEqual(len(calls), 18)

    def test_external_authority_is_only_publication_identity(self) -> None:
        self.assertEqual(len(AUTHORITY_RAW), 1026)
        self.assertEqual(V.git_blob_sha1(AUTHORITY_RAW), V.AUTHORITY_BLOB)
        self.assertEqual(self.manifest["publication_head"], "0" * 40)
        self.assertEqual(self.manifest["publication_tree"], "0" * 40)
        self.assertEqual(self.authority["publication_head"], "e93419fb95e077f5936a30074afac3e284ffba99")
        self.assertEqual(self.authority["publication_tree"], "caf2ce61d7a53cb6e4356a0347be6700fb5689ab")

    def test_all_inherited_git_authority_is_ignored(self) -> None:
        poison = {
            "GIT_DIR": "/tmp/not-a-repository",
            "GIT_COMMON_DIR": "/tmp/not-a-common-dir",
            "GIT_OBJECT_DIRECTORY": "/tmp/not-an-object-dir",
            "GIT_ALTERNATE_OBJECT_DIRECTORIES": "/tmp/not-an-alternate",
            "GIT_NAMESPACE": "attacker",
            "GIT_CONFIG_COUNT": "1",
            "GIT_CONFIG_KEY_0": "core.repositoryformatversion",
            "GIT_CONFIG_VALUE_0": "1",
        }
        with mock.patch.dict(os.environ, poison):
            self.assertEqual(V.verify(MANIFEST_RAW, AUTHORITY_RAW, ROOT), {"payloads": 8, "git_commands": 18})

    def test_authority_byte_drift_fails_before_repository(self) -> None:
        self.assert_reject(MANIFEST_RAW, AUTHORITY_RAW + b"\n", "AUTHORITY_BLOB_IDENTITY")
        changed = AUTHORITY_RAW.replace(b'"publication_head": "', b'"publication_head": "0', 1)
        self.assert_reject(MANIFEST_RAW, changed, "AUTHORITY_BLOB_IDENTITY")

    def test_manifest_self_authority_fails(self) -> None:
        value = copy.deepcopy(self.manifest)
        value["publication_head"] = self.authority["publication_head"]
        value["publication_tree"] = self.authority["publication_tree"]
        self.assert_reject(encode(value), AUTHORITY_RAW, "MANIFEST_SELF_AUTHORITY_FORBIDDEN")

    def test_reverse_order_fails_even_with_recomputed_root(self) -> None:
        value = copy.deepcopy(self.manifest)
        value["payloads"].reverse()
        self.assert_reject(reroot(value), AUTHORITY_RAW, "MANIFEST_PAYLOAD_ORDER_OR_DUPLICATE")

    def test_duplicate_fails_even_with_recomputed_root(self) -> None:
        value = copy.deepcopy(self.manifest)
        value["payloads"].append(copy.deepcopy(value["payloads"][-1]))
        self.assert_reject(reroot(value), AUTHORITY_RAW, "MANIFEST_PAYLOAD_ORDER_OR_DUPLICATE")

    def test_omitted_payload_fails_against_repository_set(self) -> None:
        value = copy.deepcopy(self.manifest)
        value["payloads"] = value["payloads"][1:]
        self.assert_reject(reroot(value), AUTHORITY_RAW, "MANIFEST_PAYLOAD_SET")

    def test_framing_schema_and_type_contradictions_fail(self) -> None:
        self.assert_reject(MANIFEST_RAW + b"\n", AUTHORITY_RAW, "MANIFEST_FRAMING")
        value = copy.deepcopy(self.manifest)
        value["extra"] = 1
        self.assert_reject(encode(value), AUTHORITY_RAW, "MANIFEST_SCHEMA")
        value = copy.deepcopy(self.manifest)
        value["payload_count"] = True
        self.assert_reject(encode(value), AUTHORITY_RAW, "MANIFEST_COUNT_TYPE")

    def test_topology_and_exact_tree_are_repository_derived(self) -> None:
        repo = V.Repository(ROOT)
        self.assertEqual(repo.scalar(["rev-parse", "HEAD^{commit}"], "H"), self.authority["publication_head"])
        self.assertEqual(repo.scalar(["rev-parse", "HEAD^{tree}"], "T"), self.authority["publication_tree"])
        self.assertEqual(repo.scalar(["rev-parse", "HEAD^"], "P"), self.authority["payload_commit"])
        self.assertEqual(repo.scalar(["rev-parse", self.authority["payload_commit"] + "^"], "B"), self.authority["rejected_head"])
        self.assertEqual(repo.scalar(["rev-parse", self.authority["payload_commit"] + "^{tree}"], "PT"), self.authority["payload_tree"])
        self.assertEqual(repo.scalar(["rev-parse", self.authority["rejected_head"] + "^{tree}"], "BT"), self.authority["rejected_tree"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
