#!/usr/bin/env python3
from __future__ import annotations

import copy
import unittest

from readiness_gate import REQUIRED_BINDINGS, evaluate


def base() -> dict:
    binding = {key: "bound" for key in REQUIRED_BINDINGS}
    binding["http_status"] = 200
    binding["body_bytes"] = 10
    return {
        "source_id": "SRC-WAT-X",
        "repository_authority": {"approved_shared_key_record": "git:record"},
        "rights": {"raw_body_storage_and_republication": "AUTHORIZED"},
        "acquisitions": [
            {"path_identity": "direct-a", "publisher_authenticated": True, "body_sha256": "abc", "bytes": 10},
            {"path_identity": "direct-b", "publisher_authenticated": True, "body_sha256": "abc", "bytes": 10},
        ],
        "immutable_binding": binding,
    }


class GateTests(unittest.TestCase):
    def test_positive_control(self):
        self.assertTrue(evaluate(base())["publish_raw_body"])

    def reject(self, mutate):
        item = base()
        mutate(item)
        self.assertFalse(evaluate(item)["publish_raw_body"])

    def test_01_caller_authenticated_flag_ignored(self):
        self.reject(lambda x: (x.update(authenticated=True), x["repository_authority"].clear()))

    def test_02_ordinal_mapping_ignored(self):
        self.reject(lambda x: (x.update(ordinal_mapping=1), x["repository_authority"].clear()))

    def test_03_http_200_is_not_authentication(self):
        self.reject(lambda x: x["acquisitions"].__setitem__(0, {"path_identity":"a","publisher_authenticated":False,"body_sha256":"abc","bytes":10,"http_status":200}))

    def test_04_media_type_is_not_authentication(self):
        self.reject(lambda x: x["acquisitions"].__setitem__(0, {"path_identity":"a","publisher_authenticated":False,"body_sha256":"abc","bytes":10,"media_type":"text/html"}))

    def test_05_local_hash_is_not_authentication(self):
        self.reject(lambda x: x["acquisitions"].__setitem__(0, {"path_identity":"a","publisher_authenticated":False,"body_sha256":"abc","bytes":10}))

    def test_06_proxy_tls_is_not_end_to_end_authentication(self):
        self.reject(lambda x: x["acquisitions"].__setitem__(0, {"path_identity":"inspection-proxy","publisher_authenticated":False,"body_sha256":"abc","bytes":10}))

    def test_07_one_path_is_insufficient(self):
        self.reject(lambda x: x.__setitem__("acquisitions", x["acquisitions"][:1]))

    def test_08_same_path_twice_is_not_independent(self):
        self.reject(lambda x: x["acquisitions"][1].__setitem__("path_identity", "direct-a"))

    def test_09_body_hash_drift_rejected(self):
        self.reject(lambda x: x["acquisitions"][1].__setitem__("body_sha256", "def"))

    def test_10_body_size_drift_rejected(self):
        self.reject(lambda x: x["acquisitions"][1].__setitem__("bytes", 11))

    def test_11_rights_alone_is_insufficient(self):
        self.reject(lambda x: x["repository_authority"].clear())

    def test_12_rights_withheld_blocks_publication(self):
        self.reject(lambda x: x["rights"].__setitem__("raw_body_storage_and_republication", "WITHHOLD"))

    def test_13_metadata_is_not_body_evidence(self):
        self.reject(lambda x: x["immutable_binding"].__setitem__("body_bytes", None))

    def test_14_missing_certificate_rejected(self):
        self.reject(lambda x: x["immutable_binding"].pop("leaf_certificate_sha256"))

    def test_15_missing_headers_rejected(self):
        self.reject(lambda x: x["immutable_binding"].pop("selected_response_headers"))

    def test_16_url_binding_missing_rejected(self):
        self.reject(lambda x: x["immutable_binding"].pop("canonical_url"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
