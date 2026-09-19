from __future__ import annotations

import copy
import importlib.util
import json
import pathlib
import unittest

HERE = pathlib.Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("payload_root_contract", HERE / "recompute_payload_root.py")
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)

MANIFEST = HERE / "cycle110-implementer-artifact-manifest.json"
EXPECTED = "bf474cfb53d686fdd635291c92b22747dbb61c330ae89533e1ea0ae24a75b856"


class PayloadRootContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))

    def test_exact_five_payload_root(self):
        digest, preimage_bytes = MODULE.payload_root(self.manifest["payloads"])
        self.assertEqual(len(self.manifest["payloads"]), 5)
        self.assertEqual(digest, EXPECTED)
        self.assertEqual(preimage_bytes, 1277)

    def test_input_order_does_not_change_root(self):
        reversed_payloads = list(reversed(self.manifest["payloads"]))
        self.assertEqual(MODULE.payload_root(reversed_payloads)[0], EXPECTED)

    def test_malformed_entry_is_rejected(self):
        payloads = copy.deepcopy(self.manifest["payloads"])
        payloads[0].pop("sha256")
        with self.assertRaises(MODULE.PayloadRootError):
            MODULE.payload_root(payloads)

    def test_noncanonical_and_duplicate_paths_are_rejected(self):
        payloads = copy.deepcopy(self.manifest["payloads"])
        payloads[0]["path"] = "../escape"
        with self.assertRaises(MODULE.PayloadRootError):
            MODULE.payload_root(payloads)
        payloads = copy.deepcopy(self.manifest["payloads"])
        payloads[1]["path"] = payloads[0]["path"]
        with self.assertRaises(MODULE.PayloadRootError):
            MODULE.payload_root(payloads)

    def test_digest_and_blob_formats_are_rejected(self):
        payloads = copy.deepcopy(self.manifest["payloads"])
        payloads[0]["sha256"] = "A" * 64
        with self.assertRaises(MODULE.PayloadRootError):
            MODULE.payload_root(payloads)
        payloads = copy.deepcopy(self.manifest["payloads"])
        payloads[0]["git_blob_sha"] = "0" * 39
        with self.assertRaises(MODULE.PayloadRootError):
            MODULE.payload_root(payloads)

    def test_size_type_and_range_are_rejected(self):
        for bad in (True, -1, 2**63, "1106"):
            payloads = copy.deepcopy(self.manifest["payloads"])
            payloads[0]["size_bytes"] = bad
            with self.subTest(bad=bad), self.assertRaises(MODULE.PayloadRootError):
                MODULE.payload_root(payloads)


if __name__ == "__main__":
    unittest.main()
