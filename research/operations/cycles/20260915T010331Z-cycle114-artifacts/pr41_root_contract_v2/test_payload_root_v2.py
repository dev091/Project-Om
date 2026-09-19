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

HERE = pathlib.Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("payload_root_v2", HERE / "recompute_payload_root_v2.py")
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
MANIFEST_PATH = HERE / "cycle110-implementer-artifact-manifest.json"
RAW = MANIFEST_PATH.read_bytes()
MANIFEST = MODULE.load_bound_manifest_bytes(RAW)
EXPECTED = "bf474cfb53d686fdd635291c92b22747dbb61c330ae89533e1ea0ae24a75b856"


class RootContractV2Tests(unittest.TestCase):
    def payloads(self):
        return copy.deepcopy(MANIFEST["payloads"])

    def rejects_payload(self, mutate):
        payloads = self.payloads(); mutate(payloads)
        with self.assertRaises(MODULE.PayloadRootError):
            MODULE.payload_root(payloads)

    def rejects_bound(self, mutate):
        document = copy.deepcopy(MANIFEST); mutate(document)
        raw = json.dumps(document, ensure_ascii=False, indent=2).encode("utf-8") + b"\n"
        with self.assertRaises(MODULE.PayloadRootError):
            MODULE.load_bound_manifest_bytes(raw)

    def test_01_exact_five_payload_historical_root_and_body_identity(self):
        digest, size = MODULE.payload_root(self.payloads())
        self.assertEqual((digest, size), (EXPECTED, 1277))
        self.assertEqual((len(RAW), hashlib.sha256(RAW).hexdigest()), (2106, MODULE.BOUND_MANIFEST_SHA256))

    def test_02_arbitrary_input_order_is_stable(self):
        self.assertEqual(MODULE.payload_root(list(reversed(self.payloads())))[0], EXPECTED)

    def test_03_path_separators_absolute_dot_dotdot_empty_and_control_reject(self):
        for value in ["a\\b", "/a", "a/./b", "a/../b", "a//b", "", "a\x00b", "a\x7fb"]:
            with self.subTest(value=repr(value)):
                self.rejects_payload(lambda p, value=value: p[0].__setitem__("path", value))

    def test_04_unicode_bytes_are_identity_not_silently_normalized(self):
        left = self.payloads(); right = self.payloads()
        left[0]["path"] = "caf\u00e9/x"; right[0]["path"] = "cafe\u0301/x"
        self.assertNotEqual(MODULE.payload_root(left)[0], MODULE.payload_root(right)[0])

    def test_05_lone_surrogate_is_typed_rejection(self):
        payloads = self.payloads(); payloads[0]["path"] = "bad\ud800/x"
        with self.assertRaises(MODULE.PayloadRootError):
            MODULE.payload_root(payloads)

    def test_06_duplicate_path_rejects(self):
        self.rejects_payload(lambda p: p[1].__setitem__("path", p[0]["path"]))

    def test_07_unknown_missing_and_extra_entry_keys_reject(self):
        self.rejects_payload(lambda p: p[0].__setitem__("unknown", 1))
        self.rejects_payload(lambda p: p[0].pop("sha256"))

    def test_08_digest_blob_types_and_values_reject(self):
        for key, value in [("sha256", None), ("sha256", 1), ("sha256", "A"*64), ("sha256", "0"*63), ("git_blob_sha", None), ("git_blob_sha", 1), ("git_blob_sha", "A"*40), ("git_blob_sha", "0"*39)]:
            with self.subTest(key=key, value=value):
                self.rejects_payload(lambda p, key=key, value=value: p[0].__setitem__(key, value))

    def test_09_size_types_and_bounds_reject(self):
        for value in (True, False, 1.0, "1", None, -1, 2**63):
            with self.subTest(value=value):
                self.rejects_payload(lambda p, value=value: p[0].__setitem__("size_bytes", value))

    def test_10_terminal_lf_whitespace_and_domain_tag_are_digest_significant(self):
        preimage = MODULE.canonical_preimage(self.payloads())
        self.assertEqual(hashlib.sha256(preimage).hexdigest(), EXPECTED)
        self.assertNotEqual(hashlib.sha256(preimage[:-1]).hexdigest(), EXPECTED)
        self.assertNotEqual(hashlib.sha256(b"project-om\0" + preimage).hexdigest(), EXPECTED)
        expanded = json.dumps(self.payloads(), ensure_ascii=False, indent=2).encode() + b"\n"
        self.assertNotEqual(hashlib.sha256(expanded).hexdigest(), EXPECTED)

    def test_11_extra_payload_and_caller_alternate_root_reject_bound_loader(self):
        def mutate(d):
            item = copy.deepcopy(d["payloads"][0]); item["path"] = "extra/payload"; d["payloads"].append(item)
            d["payload_root_sha256"] = MODULE.payload_root(d["payloads"])[0]
        self.rejects_bound(mutate)

    def test_12_manifest_self_inclusion_rejects_bound_loader(self):
        def mutate(d):
            item = copy.deepcopy(d["payloads"][0]); item["path"] = "artifact-manifest.json"; d["payloads"].append(item)
        self.rejects_bound(mutate)

    def test_13_duplicate_json_manifest_and_nested_entry_keys_reject(self):
        payload_json = json.dumps(self.payloads(), separators=(",", ":"))
        top = ('{"payloads":[],"payloads":' + payload_json + '}').encode()
        entry = json.dumps(self.payloads()[0], separators=(",", ":"))[1:-1]
        nested = ('{"payloads":[{"path":"ignored/path",' + entry + '}]}').encode()
        for raw in (top, nested):
            with self.subTest(raw=raw[:40]), self.assertRaises(MODULE.PayloadRootError):
                MODULE.parse_json_document(raw)

    def test_14_unknown_root_keys_and_unbound_claim_reject(self):
        self.rejects_bound(lambda d: d.__setitem__("unknown", "rejected"))
        self.rejects_bound(lambda d: d.__setitem__("payload_root_sha256", "0"*64))

    def test_15_missing_payloads_is_typed_rejection(self):
        self.rejects_bound(lambda d: d.pop("payloads"))
        with self.assertRaises(MODULE.PayloadRootError):
            MODULE.payload_root(None)

    def test_16_duplicate_non_payload_nested_object_rejects(self):
        raw = b'{"outer":{"x":1,"x":2}}'
        with self.assertRaises(MODULE.PayloadRootError):
            MODULE.parse_json_document(raw)

    def test_17_nonfinite_and_invalid_utf8_documents_are_typed_rejections(self):
        for raw in (b'{"x":NaN}', b'{"x":Infinity}', b'\xff'):
            with self.subTest(raw=raw), self.assertRaises(MODULE.PayloadRootError):
                MODULE.parse_json_document(raw)

    def test_18_exact_bytes_type_and_filename_are_required(self):
        for raw in (bytearray(RAW), memoryview(RAW), RAW.decode("utf-8")):
            with self.subTest(kind=type(raw).__name__), self.assertRaises(MODULE.PayloadRootError):
                MODULE.load_bound_manifest_bytes(raw)
        with tempfile.TemporaryDirectory() as directory:
            path = pathlib.Path(directory) / "alternate.json"; path.write_bytes(RAW)
            with self.assertRaises(MODULE.PayloadRootError):
                MODULE.load_bound_manifest(path)

    def test_19_cli_has_no_caller_expect_override_and_fails_closed(self):
        proc = subprocess.run([sys.executable, str(HERE / "recompute_payload_root_v2.py"), str(MANIFEST_PATH), "--expect", "0"*64], capture_output=True, text=True, check=False)
        self.assertNotEqual(proc.returncode, 0)
        forged = json.loads(RAW); forged["payload_root_sha256"] = "0"*64
        with tempfile.TemporaryDirectory() as directory:
            path = pathlib.Path(directory) / MODULE.BOUND_MANIFEST_NAME
            path.write_text(json.dumps(forged), encoding="utf-8")
            proc = subprocess.run([sys.executable, str(HERE / "recompute_payload_root_v2.py"), str(path)], capture_output=True, text=True, check=False)
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(json.loads(proc.stdout)["error_type"], "PayloadRootError")

    def test_20_root_identity_fields_require_exact_types_and_values(self):
        for key, value in [("repository", 1), ("manifest_published_last", 1), ("cycle_id", "other")]:
            with self.subTest(key=key, value=value):
                self.rejects_bound(lambda d, key=key, value=value: d.__setitem__(key, value))


if __name__ == "__main__":
    unittest.main()
