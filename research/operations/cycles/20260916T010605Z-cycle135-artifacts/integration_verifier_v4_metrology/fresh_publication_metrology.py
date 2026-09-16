from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import unittest


HERE = Path(__file__).resolve().parent
MANIFEST = HERE / "remote-artifact-manifest.json"
PREFIX = "research/operations/cycles/20260916T010605Z-cycle135-artifacts/integration_verifier_v4/"


def git_blob(body: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(body)).encode("ascii") + b"\0" + body).hexdigest()


def canonical(records: list[dict[str, object]]) -> bytes:
    return b"".join(
        json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8") + b"\n"
        for record in sorted(records, key=lambda item: str(item["path"]).encode("utf-8"))
    )


class FreshPublicationMetrology(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.raw = MANIFEST.read_bytes()
        cls.doc = json.loads(cls.raw)

    def test_01_exact_manifest_framing_and_identity(self):
        self.assertEqual(git_blob(self.raw), "059f481177ac082c831e21582463736944364ce3")
        self.assertEqual(len(self.raw), 5068)
        self.assertTrue(self.raw.endswith(b"}\n"))
        self.assertFalse(self.raw.endswith(b"}\\n"))
        decoder = json.JSONDecoder()
        text = self.raw.decode("utf-8")
        value, end = decoder.raw_decode(text)
        self.assertIsInstance(value, dict)
        self.assertEqual(text[end:], "\n")

    def test_02_closed_manifest_schema_and_lineage(self):
        self.assertEqual(self.doc["schema_version"], "project-om-cycle-artifact-manifest-v2")
        self.assertEqual(self.doc["payload_commit"], "25ab185a367f7fd09ff5b959071239bf71f16f45")
        self.assertEqual(self.doc["payload_tree"], "1aedfb2477b349a9afeb9af6ac8eee5b354d1275")
        self.assertEqual(self.doc["rejected_pr63_commit"], "67ceb3a4ff378f48a47e713f5692b12e3fdb3a68")
        self.assertTrue(self.doc["manifest_published_last"])
        self.assertEqual(self.doc["gate_boundaries"], {
            "authenticated_external_bodies": "0/4",
            "merged": False,
            "phase1": "IN_PROGRESS",
            "promotions": 0,
            "scientific_or_physical_certification": False,
        })

    def test_03_paths_are_unique_and_utf8_sorted(self):
        paths = [item["path"] for item in self.doc["payloads"]]
        self.assertEqual(len(paths), 12)
        self.assertEqual(len(set(paths)), 12)
        self.assertEqual(paths, sorted(paths, key=lambda value: value.encode("utf-8")))

    def test_04_every_declared_payload_exactly_matches_frozen_tree_blob(self):
        matches = {"blob": 0, "bytes": 0, "sha256": 0}
        for item in self.doc["payloads"]:
            path = item["path"]
            self.assertTrue(path.startswith(PREFIX))
            body = (HERE / path.removeprefix(PREFIX)).read_bytes()
            matches["blob"] += git_blob(body) == item["git_blob_sha1"]
            matches["bytes"] += len(body) == item["bytes"]
            matches["sha256"] += hashlib.sha256(body).hexdigest() == item["sha256"]
        self.assertEqual(matches, {"blob": 12, "bytes": 12, "sha256": 12})

    def test_05_real_lf_preimage_and_root_reproduce(self):
        preimage = canonical(self.doc["payloads"])
        self.assertEqual(len(preimage), 3178)
        self.assertEqual(hashlib.sha256(preimage).hexdigest(), "ffd493997d89f8af983824a389ff54e641e31867b495ef610c7d6c145cd5f52c")
        self.assertEqual(self.doc["payload_preimage_bytes"], len(preimage))
        self.assertEqual(self.doc["payload_root_sha256"], hashlib.sha256(preimage).hexdigest())

    def test_06_literal_backslash_n_contradiction_does_not_match(self):
        preimage = canonical(self.doc["payloads"])
        slash_n = b"".join(line[:-1] + b"\\n" for line in preimage.splitlines(keepends=True))
        self.assertEqual(len(slash_n), len(preimage) + 12)
        self.assertNotEqual(hashlib.sha256(slash_n).hexdigest(), self.doc["payload_root_sha256"])

    def test_07_crlf_and_reversed_order_contradictions_do_not_match(self):
        records = self.doc["payloads"]
        crlf = canonical(records).replace(b"\n", b"\r\n")
        reversed_order = b"".join(
            json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8") + b"\n"
            for record in reversed(records)
        )
        self.assertNotEqual(hashlib.sha256(crlf).hexdigest(), self.doc["payload_root_sha256"])
        self.assertNotEqual(hashlib.sha256(reversed_order).hexdigest(), self.doc["payload_root_sha256"])

    def test_08_schema_blob_byte_sha_root_mutations_are_observable(self):
        original = self.doc["payloads"]
        cases = []
        for key, value in (
            ("git_blob_sha1", "0" * 40),
            ("bytes", 0),
            ("sha256", "0" * 64),
            ("path", "z"),
        ):
            mutated = copy.deepcopy(original)
            mutated[0][key] = value
            cases.append(hashlib.sha256(canonical(mutated)).hexdigest())
        self.assertEqual(len(set(cases)), 4)
        self.assertTrue(all(value != self.doc["payload_root_sha256"] for value in cases))

    def test_09_environment_invariance(self):
        expected = hashlib.sha256(canonical(self.doc["payloads"])).hexdigest()
        for env in (
            {"PYTHONHASHSEED": "1", "TZ": "UTC", "LANG": "C"},
            {"PYTHONHASHSEED": "999", "TZ": "Pacific/Honolulu", "LANG": "C.UTF-8"},
        ):
            old = {key: os.environ.get(key) for key in env}
            try:
                os.environ.update(env)
                self.assertEqual(hashlib.sha256(canonical(self.doc["payloads"])).hexdigest(), expected)
            finally:
                for key, value in old.items():
                    if value is None:
                        os.environ.pop(key, None)
                    else:
                        os.environ[key] = value

    def _candidate_module(self):
        spec = importlib.util.spec_from_file_location("cycle135_candidate_manifest", HERE / "build_manifest_v4.py")
        assert spec and spec.loader
        module = importlib.util.module_from_spec(spec)
        import sys
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        return module

    def _tree(self):
        return {
            item["path"]: (
                item["git_blob_sha1"],
                (HERE / item["path"].removeprefix(PREFIX)).read_bytes(),
            )
            for item in self.doc["payloads"]
        }

    def test_10_candidate_verifier_accepts_exact_publication(self):
        candidate = self._candidate_module()
        self.assertEqual(candidate.verify_manifest(self.raw, self._tree())["payload_count"], 12)

    def test_11_candidate_verifier_unexpectedly_accepts_extra_real_lf(self):
        candidate = self._candidate_module()
        self.assertEqual(candidate.verify_manifest(self.raw + b"\n", self._tree())["payload_count"], 12)

    def test_12_candidate_verifier_unexpectedly_accepts_duplicate_and_omission(self):
        candidate = self._candidate_module()
        mutated = copy.deepcopy(self.doc)
        mutated["payloads"][1] = copy.deepcopy(mutated["payloads"][0])
        mutated["payload_root_sha256"] = hashlib.sha256(canonical(mutated["payloads"])).hexdigest()
        mutated["payload_preimage_bytes"] = len(canonical(mutated["payloads"]))
        raw = json.dumps(mutated).encode("utf-8") + b"\n"
        self.assertEqual(candidate.verify_manifest(raw, self._tree())["payload_count"], 12)
        omitted = copy.deepcopy(self.doc)
        omitted["payloads"].pop()
        omitted["payload_count"] = 11
        omitted["payload_root_sha256"] = hashlib.sha256(canonical(omitted["payloads"])).hexdigest()
        omitted["payload_preimage_bytes"] = len(canonical(omitted["payloads"]))
        raw = json.dumps(omitted).encode("utf-8") + b"\n"
        self.assertEqual(candidate.verify_manifest(raw, self._tree())["payload_count"], 11)

    def test_13_candidate_verifier_unexpectedly_accepts_unsorted_records(self):
        candidate = self._candidate_module()
        mutated = copy.deepcopy(self.doc)
        mutated["payloads"] = list(reversed(mutated["payloads"]))
        raw = json.dumps(mutated).encode("utf-8") + b"\n"
        self.assertEqual(candidate.verify_manifest(raw, self._tree())["payload_count"], 12)


if __name__ == "__main__":
    unittest.main(verbosity=2)
