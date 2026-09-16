"""Cycle144 byte-level publication regressions for artifact manifests."""

from __future__ import annotations

from hashlib import sha1, sha256
import json
import unittest

from src.council.artifact_manifest import (
    contract_v15_identity_fields,
    git_blob_sha1,
    identity_entry,
    parse_canonical_json,
    root_preimage,
    root_sha256,
    verify_manifest_contract,
)


class ArtifactManifestContractV11Tests(unittest.TestCase):
    @staticmethod
    def _manifest() -> dict[str, object]:
        entries = [
            identity_entry("artifacts/a.txt", b"alpha\n"),
            identity_entry("tests/test_a.py", b"assert True\n"),
        ]
        changed = [
            {key: entry[key] for key in ("git_blob_sha1", "mode", "path")}
            for entry in entries
        ]
        changed_root, changed_size = root_sha256(changed)
        return {
            **contract_v15_identity_fields("2" * 40, "3" * 40),
            "artifact_payload_count": 1,
            "artifact_payload_root_sha256": root_sha256(entries[:1])[0],
            "artifact_payloads": entries[:1],
            "changed_path_count": 2,
            "changed_path_root_preimage_bytes": changed_size,
            "changed_path_root_sha256": changed_root,
            "changed_paths": changed,
            "root_preimage_bytes": len(root_preimage(entries[:1])),
        }

    def test_git_blob_identity_uses_raw_nul_header(self) -> None:
        data = b"exact bytes\n"
        expected = sha1(b"blob 12\0" + data).hexdigest()
        literal_backslash_zero = sha1(b"blob 12\\0" + data).hexdigest()
        self.assertEqual(git_blob_sha1(data), expected)
        self.assertNotEqual(expected, literal_backslash_zero)

    def test_root_uses_real_lf_and_is_order_sensitive(self) -> None:
        entries = [identity_entry("a", b"a"), identity_entry("b", b"b")]
        preimage = root_preimage(entries)
        self.assertTrue(preimage.endswith(b"\n"))
        self.assertNotIn(b"\\n", preimage)
        self.assertEqual(root_sha256(entries), (sha256(preimage).hexdigest(), len(preimage)))
        with self.assertRaises(ValueError):
            root_preimage(reversed(entries))

    def test_canonical_json_rejects_literal_suffix_and_duplicate_keys(self) -> None:
        value = {"a": 1, "b": [2]}
        raw = (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()
        self.assertEqual(parse_canonical_json(raw), value)
        for malformed in (raw[:-1] + b"\\n", raw + b"\n", b'{"a":1,"a":2}\n'):
            with self.subTest(malformed=malformed), self.assertRaises(ValueError):
                parse_canonical_json(malformed)

    def test_complete_manifest_accepts_exact_inventory(self) -> None:
        result = verify_manifest_contract(self._manifest())
        self.assertEqual(result["artifact_payload_count"], 1)
        self.assertEqual(result["changed_path_count"], 2)

    def test_manifest_rejects_duplicate_omission_order_and_identity_drift(self) -> None:
        mutations: list[tuple[str, callable]] = [
            ("duplicate", lambda m: m["changed_paths"].append(dict(m["changed_paths"][0]))),
            ("omission", lambda m: m["changed_paths"].pop(0)),
            ("order", lambda m: m["changed_paths"].reverse()),
            ("blob", lambda m: m["artifact_payloads"][0].update(git_blob_sha1="0" * 40)),
            ("root", lambda m: m.update(changed_path_root_sha256="0" * 64)),
        ]
        for name, mutate in mutations:
            manifest = json.loads(json.dumps(self._manifest()))
            mutate(manifest)
            with self.subTest(name=name), self.assertRaises(ValueError):
                verify_manifest_contract(manifest)

    def test_identity_entry_binds_exact_bytes_and_sha256(self) -> None:
        data = "évidence\n".encode("utf-8")
        entry = identity_entry("artifacts/evidence.txt", data)
        self.assertEqual(entry["bytes"], len(data))
        self.assertEqual(entry["sha256"], sha256(data).hexdigest())
        self.assertEqual(entry["git_blob_sha1"], git_blob_sha1(data))


if __name__ == "__main__":
    unittest.main(verbosity=2)
