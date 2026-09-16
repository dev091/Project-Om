from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("manifest_verifier_v5", HERE / "manifest_verifier_v5.py")
assert spec and spec.loader
V = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = V
spec.loader.exec_module(V)


def run(root: pathlib.Path, *args: str) -> str:
    return subprocess.check_output(["/usr/bin/git", "-C", str(root), *args]).decode().strip()


class VerifierV5Tests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.temp.name)
        run(self.root.parent, "init", "-q", str(self.root))
        run(self.root, "config", "user.email", "cycle136@example.invalid")
        run(self.root, "config", "user.name", "Cycle136")
        (self.root / "base.txt").write_text("base\n")
        run(self.root, "add", ".")
        run(self.root, "commit", "-q", "-m", "base")
        base_commit = run(self.root, "rev-parse", "HEAD")
        base_tree = run(self.root, "rev-parse", "HEAD^{tree}")
        self.old_parent = V.REJECTED_PARENT_COMMIT
        self.old_tree = V.REJECTED_PARENT_TREE
        V.REJECTED_PARENT_COMMIT = base_commit
        V.REJECTED_PARENT_TREE = base_tree
        payload_dir = self.root / pathlib.PurePosixPath(V.PAYLOAD_PREFIX)
        payload_dir.mkdir(parents=True)
        (payload_dir / "a.log").write_text("alpha\n")
        (payload_dir / "z.json").write_text('{"ok":true}\n')
        run(self.root, "add", ".")
        run(self.root, "commit", "-q", "-m", "payload")
        self.commit = run(self.root, "rev-parse", "HEAD")
        self.tree = run(self.root, "rev-parse", "HEAD^{tree}")
        entries = []
        for path in sorted(
            [
                V.PAYLOAD_PREFIX + "a.log",
                V.PAYLOAD_PREFIX + "z.json",
            ],
            key=lambda value: value.encode(),
        ):
            body = (self.root / pathlib.PurePosixPath(path)).read_bytes()
            blob = run(self.root, "rev-parse", "HEAD:" + path)
            entries.append(
                {
                    "path": path,
                    "git_blob_sha1": blob,
                    "bytes": len(body),
                    "sha256": hashlib.sha256(body).hexdigest(),
                }
            )
        preimage = V.canonical_preimage(entries)
        self.doc = {
            "schema_version": V.SCHEMA,
            "repository": V.REPOSITORY,
            "cycle_id": "20260916T020623Z-cycle136",
            "task_id": "phase1-integration-repository-manifest-verifier-v5-cycle136-1",
            "run_id": "/root/cycle136_verifier_v5",
            "branch": "integration/phase1-pr64-verifier-v5-cycle136",
            "rejected_parent_commit": base_commit,
            "rejected_parent_tree": base_tree,
            "payload_commit": self.commit,
            "payload_tree": self.tree,
            "manifest_published_last": True,
            "root_algorithm": V.ROOT_ALGORITHM,
            "payload_count": len(entries),
            "payload_preimage_bytes": len(preimage),
            "payload_root_sha256": hashlib.sha256(preimage).hexdigest(),
            "payloads": entries,
            "gate_boundaries": {
                "phase1": "IN_PROGRESS",
                "authenticated_external_bodies": "0/4",
                "promotions": 0,
                "merged": False,
                "scientific_or_physical_certification": False,
            },
            "verdict": "PASS_BOUNDED_CANDIDATE_REQUIRES_INDEPENDENT_REVIEWS",
        }
        self.raw = self.encode(self.doc)
        manifest_path = self.root / pathlib.PurePosixPath(V.MANIFEST_PATH)
        manifest_path.write_bytes(self.raw)
        run(self.root, "add", V.MANIFEST_PATH)
        run(self.root, "commit", "-q", "-m", "manifest last")

    def tearDown(self):
        V.REJECTED_PARENT_COMMIT = self.old_parent
        V.REJECTED_PARENT_TREE = self.old_tree
        self.temp.cleanup()

    @staticmethod
    def encode(doc):
        return json.dumps(doc, sort_keys=True, indent=2, ensure_ascii=False).encode() + b"\n"

    def reroot(self, doc):
        preimage = V.canonical_preimage(doc["payloads"])
        doc["payload_count"] = len(doc["payloads"])
        doc["payload_preimage_bytes"] = len(preimage)
        doc["payload_root_sha256"] = hashlib.sha256(preimage).hexdigest()
        return self.encode(doc)

    def reject_before_repository(self, raw, code):
        with mock.patch.object(V, "RepositoryReader") as reader:
            with self.assertRaisesRegex(V.ManifestError, code):
                V.verify_manifest(raw, self.root)
        reader.assert_not_called()

    def test_positive_repository_backed_verification(self):
        self.assertEqual(V.verify_manifest(self.raw, self.root)["payloads"], 2)

    def test_exact_framing(self):
        for raw in (self.raw[:-1], self.raw + b"\n", b" " + self.raw, self.raw + b" "):
            with self.subTest(raw=repr(raw[:8])):
                self.reject_before_repository(raw, "MANIFEST_FRAMING")

    def test_duplicate_json_keys_rejected(self):
        raw = self.raw.replace(b"{\n", b'{\n  "schema_version": "wrong",\n', 1)
        self.reject_before_repository(raw, "MANIFEST_DUPLICATE_KEY")

    def test_nonfinite_rejected(self):
        raw = self.raw.replace(b'"payload_count": 2', b'"payload_count": NaN')
        self.reject_before_repository(raw, "MANIFEST_NONFINITE")

    def test_closed_schema_and_exact_types(self):
        cases = []
        value = copy.deepcopy(self.doc); value["extra"] = 1; cases.append((value, "MANIFEST_SCHEMA"))
        value = copy.deepcopy(self.doc); value["payload_count"] = True; cases.append((value, "MANIFEST_PAYLOAD_COUNT_TYPE"))
        value = copy.deepcopy(self.doc); value["payloads"][0]["bytes"] = True; cases.append((value, "PAYLOAD_0_BYTES_TYPE"))
        value = copy.deepcopy(self.doc); value["manifest_published_last"] = 1; cases.append((value, "MANIFEST_PUBLISHED_LAST_TYPE"))
        for value, code in cases:
            with self.subTest(code=code):
                self.reject_before_repository(self.encode(value), code)

    def test_sorted_unique_paths(self):
        value = copy.deepcopy(self.doc)
        value["payloads"].reverse()
        self.reject_before_repository(self.reroot(value), "MANIFEST_PAYLOAD_ORDER")
        value = copy.deepcopy(self.doc)
        value["payloads"].append(copy.deepcopy(value["payloads"][0]))
        self.reject_before_repository(self.reroot(value), "MANIFEST_PAYLOAD_ORDER|MANIFEST_PAYLOAD_DUPLICATE")

    def test_unsafe_paths(self):
        for path, code in (
            ("../escape", "SEGMENT"),
            ("/absolute", "ABSOLUTE"),
            ("a\u202elog", "FORMAT_CONTROL"),
        ):
            value = copy.deepcopy(self.doc)
            value["payloads"][0]["path"] = path
            self.reject_before_repository(self.reroot(value), code)

    def test_lineage_and_gate_fields(self):
        cases = (
            ("rejected_parent_commit", "0" * 40),
            ("rejected_parent_tree", "0" * 40),
            ("root_algorithm", "wrong"),
            ("manifest_published_last", False),
        )
        for field, bad in cases:
            value = copy.deepcopy(self.doc)
            value[field] = bad
            self.reject_before_repository(self.encode(value), "VALUE")
        value = copy.deepcopy(self.doc)
        value["gate_boundaries"]["phase1"] = "COMPLETE"
        self.reject_before_repository(self.encode(value), "GATE_BOUNDARIES_VALUE")

    def test_omitted_repository_payload_rejected(self):
        value = copy.deepcopy(self.doc)
        value["payloads"] = value["payloads"][:1]
        with self.assertRaisesRegex(V.ManifestError, "MANIFEST_PAYLOAD_SET"):
            V.verify_manifest(self.reroot(value), self.root)

    def test_caller_mapping_cannot_authenticate(self):
        with self.assertRaisesRegex(V.ManifestError, "ROOT_TYPE"):
            V.verify_manifest(self.raw, {"fake": ("0" * 40, b"fake")})

    def test_repository_blob_identity_enforced(self):
        value = copy.deepcopy(self.doc)
        value["payloads"][0]["git_blob_sha1"] = "0" * 40
        with self.assertRaisesRegex(V.ManifestError, "BLOB_VALUE"):
            V.verify_manifest(self.reroot(value), self.root)

    def test_manifest_must_be_repository_bytes_published_last(self):
        value = copy.deepcopy(self.doc)
        value["verdict"] = "PASS_BOUNDED_CANDIDATE_REQUIRES_INDEPENDENT_REVIEWS"
        raw = self.encode(value).replace(b'"payload_count": 2', b'"payload_count": 2 ')
        with self.assertRaisesRegex(V.ManifestError, "GIT_MANIFEST_BYTES"):
            V.verify_manifest(raw, self.root)

    def test_malformed_is_typed(self):
        for raw in (None, bytearray(self.raw), b"{bad}\n", b"[]\n"):
            with self.subTest(value=type(raw).__name__):
                with self.assertRaises(V.ManifestError):
                    V.verify_manifest(raw, self.root)


if __name__ == "__main__":
    unittest.main(verbosity=2)
