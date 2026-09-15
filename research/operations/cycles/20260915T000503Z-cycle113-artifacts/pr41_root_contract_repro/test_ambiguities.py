from __future__ import annotations

import copy
import importlib.util
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
TARGET = HERE.parents[1] / "20260914T230400Z-cycle112-artifacts/pr38_root_contract"
SPEC = importlib.util.spec_from_file_location("target_root", TARGET / "recompute_payload_root.py")
assert SPEC and SPEC.loader
TARGET_ROOT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(TARGET_ROOT)
MANIFEST = json.loads((TARGET / "cycle110-implementer-artifact-manifest.json").read_text(encoding="utf-8"))
EXPECTED = "bf474cfb53d686fdd635291c92b22747dbb61c330ae89533e1ea0ae24a75b856"


class AmbiguityTests(unittest.TestCase):
    def payloads(self):
        return copy.deepcopy(MANIFEST["payloads"])

    def rejects(self, mutate):
        payloads = self.payloads()
        mutate(payloads)
        with self.assertRaises(TARGET_ROOT.PayloadRootError):
            TARGET_ROOT.payload_root(payloads)

    def test_path_separators_absolute_dot_dotdot_empty_and_control_reject(self):
        bad = ["a\\b", "/a", "a/./b", "a/../b", "a//b", "", "a\x00b", "a\x7fb"]
        for value in bad:
            with self.subTest(value=repr(value)):
                self.rejects(lambda p, value=value: p[0].__setitem__("path", value))

    def test_unicode_bytes_are_identity_not_silently_normalized(self):
        left = self.payloads(); right = self.payloads()
        left[0]["path"] = "caf\u00e9/x"
        right[0]["path"] = "cafe\u0301/x"
        self.assertNotEqual(TARGET_ROOT.payload_root(left)[0], TARGET_ROOT.payload_root(right)[0])

    def test_lone_surrogate_raises_untyped_unicode_error(self):
        payloads = self.payloads()
        payloads[0]["path"] = "bad\ud800/x"
        with self.assertRaises(UnicodeEncodeError):
            TARGET_ROOT.payload_root(payloads)

    def test_duplicate_path_reject(self):
        self.rejects(lambda p: p[1].__setitem__("path", p[0]["path"]))

    def test_unknown_missing_and_extra_entry_keys_reject(self):
        self.rejects(lambda p: p[0].__setitem__("unknown", 1))
        self.rejects(lambda p: p[0].pop("sha256"))

    def test_arbitrary_input_order_is_stable(self):
        self.assertEqual(TARGET_ROOT.payload_root(list(reversed(self.payloads())))[0], EXPECTED)

    def test_digest_blob_types_and_values_reject(self):
        changes = [
            ("sha256", None), ("sha256", 1), ("sha256", "A" * 64), ("sha256", "0" * 63),
            ("git_blob_sha", None), ("git_blob_sha", 1), ("git_blob_sha", "A" * 40), ("git_blob_sha", "0" * 39),
        ]
        for key, value in changes:
            with self.subTest(key=key, value=value):
                self.rejects(lambda p, key=key, value=value: p[0].__setitem__(key, value))

    def test_size_types_and_bounds_reject(self):
        for value in (True, False, 1.0, "1", None, -1, 2**63):
            with self.subTest(value=value):
                self.rejects(lambda p, value=value: p[0].__setitem__("size_bytes", value))

    def test_terminal_lf_whitespace_and_domain_tag_are_digest_significant(self):
        preimage = TARGET_ROOT.canonical_preimage(self.payloads())
        import hashlib
        self.assertEqual(hashlib.sha256(preimage).hexdigest(), EXPECTED)
        self.assertNotEqual(hashlib.sha256(preimage[:-1]).hexdigest(), EXPECTED)
        self.assertNotEqual(hashlib.sha256(b"project-om\0" + preimage).hexdigest(), EXPECTED)
        expanded = json.dumps(self.payloads(), ensure_ascii=False, indent=2).encode() + b"\n"
        self.assertNotEqual(hashlib.sha256(expanded).hexdigest(), EXPECTED)

    def test_extra_payload_changes_root_and_expectation_rejects(self):
        payloads = self.payloads()
        item = copy.deepcopy(payloads[0]); item["path"] = "extra/payload"
        payloads.append(item)
        self.assertNotEqual(TARGET_ROOT.payload_root(payloads)[0], EXPECTED)

    def test_self_inclusion_is_accepted_by_implementation(self):
        payloads = self.payloads()
        item = copy.deepcopy(payloads[0]); item["path"] = "artifact-manifest.json"
        payloads.append(item)
        digest, _ = TARGET_ROOT.payload_root(payloads)
        self.assertEqual(len(digest), 64)

    def test_duplicate_json_manifest_and_entry_keys_are_last_wins(self):
        raw = '{"payloads":[],"payloads":' + json.dumps(self.payloads(), separators=(",", ":")) + ',"payload_root_sha256":"x"}'
        parsed = json.loads(raw)
        self.assertEqual(TARGET_ROOT.payload_root(parsed["payloads"])[0], EXPECTED)
        entry = json.dumps(self.payloads()[0], separators=(",", ":"))[1:-1]
        raw_entry = '{"path":"ignored/path",' + entry + '}'
        parsed_entry = json.loads(raw_entry)
        payloads = self.payloads(); payloads[0] = parsed_entry
        self.assertEqual(TARGET_ROOT.payload_root(payloads)[0], EXPECTED)

    def test_unknown_root_keys_and_unbound_claim_are_accepted(self):
        payloads = self.payloads()
        item = copy.deepcopy(payloads[0]); item["path"] = "extra/payload"
        payloads.append(item)
        digest, _ = TARGET_ROOT.payload_root(payloads)
        forged = {"unknown": "accepted", "payloads": payloads, "payload_root_sha256": digest}
        with tempfile.TemporaryDirectory() as directory:
            path = pathlib.Path(directory) / "manifest.json"
            path.write_text(json.dumps(forged), encoding="utf-8")
            proc = subprocess.run([sys.executable, str(TARGET / "recompute_payload_root.py"), str(path)], capture_output=True, text=True, check=False)
        self.assertEqual(proc.returncode, 0)
        self.assertTrue(json.loads(proc.stdout)["matches_expected"])

    def test_missing_payloads_is_typed_rejection(self):
        with self.assertRaises(TARGET_ROOT.PayloadRootError):
            TARGET_ROOT.payload_root(None)


if __name__ == "__main__":
    unittest.main()
