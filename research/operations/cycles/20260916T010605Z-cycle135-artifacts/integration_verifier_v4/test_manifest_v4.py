from __future__ import annotations

import copy
import hashlib
import json
import unittest

from build_manifest_v4 import ManifestError, Payload, build_manifest, canonical_payload_preimage, verify_manifest


class PublicationV4Tests(unittest.TestCase):
    def setUp(self):
        self.tree = {
            "a.log": ("0" * 40, b"alpha\n"),
            "z.json": ("f" * 40, b'{"ok":true}\n'),
        }
        self.raw = build_manifest(
            {"repository": "dev091/Project-Om", "phase1": "IN_PROGRESS"},
            [Payload(path, blob, body) for path, (blob, body) in self.tree.items()],
        )

    def test_manifest_is_one_valid_json_value_with_terminal_lf(self):
        self.assertTrue(self.raw.endswith(b"\n"))
        self.assertFalse(self.raw.endswith(b"\\n"))
        self.assertIsInstance(json.loads(self.raw), dict)

    def test_exact_tree_readback_passes(self):
        result = verify_manifest(self.raw, self.tree)
        self.assertEqual(result["payload_count"], 2)

    def test_actual_blob_ids_are_bound(self):
        doc = json.loads(self.raw)
        observed = {item["path"]: item["git_blob_sha1"] for item in doc["payloads"]}
        self.assertEqual(observed, {path: blob for path, (blob, _) in self.tree.items()})

    def test_byte_count_and_sha256_are_bound(self):
        doc = json.loads(self.raw)
        for item in doc["payloads"]:
            body = self.tree[item["path"]][1]
            self.assertEqual(item["bytes"], len(body))
            self.assertEqual(item["sha256"], hashlib.sha256(body).hexdigest())

    def test_root_uses_real_one_byte_lf(self):
        doc = json.loads(self.raw)
        preimage = canonical_payload_preimage(doc["payloads"])
        self.assertEqual(doc["payload_preimage_bytes"], len(preimage))
        self.assertEqual(doc["payload_root_sha256"], hashlib.sha256(preimage).hexdigest())
        literal = b"".join(line[:-1] + b"\\n" for line in preimage.splitlines(keepends=True))
        self.assertNotEqual(hashlib.sha256(literal).hexdigest(), doc["payload_root_sha256"])

    def test_trailing_literal_backslash_n_is_rejected(self):
        with self.assertRaisesRegex(ManifestError, "MANIFEST_JSON"):
            verify_manifest(self.raw + b"\\n", self.tree)

    def test_wrong_blob_id_is_rejected(self):
        doc = json.loads(self.raw)
        doc["payloads"][0]["git_blob_sha1"] = "1" * 40
        tampered = json.dumps(doc).encode() + b"\n"
        with self.assertRaisesRegex(ManifestError, "MANIFEST_BLOB_0"):
            verify_manifest(tampered, self.tree)

    def test_wrong_root_is_rejected(self):
        doc = json.loads(self.raw)
        doc["payload_root_sha256"] = "0" * 64
        tampered = json.dumps(doc).encode() + b"\n"
        with self.assertRaisesRegex(ManifestError, "MANIFEST_ROOT_SHA256"):
            verify_manifest(tampered, self.tree)


if __name__ == "__main__":
    unittest.main(verbosity=2)
