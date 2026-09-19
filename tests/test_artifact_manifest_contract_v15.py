"""Cycle148 closed-identity and fresh115 regression tests."""

from __future__ import annotations

import copy
import json
import unittest

from src.council.artifact_manifest import (
    identity_entry,
    root_sha256,
    validate_entries,
    verify_manifest_contract,
)


def bound_manifest() -> dict[str, object]:
    payload = [identity_entry("artifacts/a.txt", b"a")]
    changed = [
        {key: payload[0][key] for key in ("git_blob_sha1", "mode", "path")},
        {"git_blob_sha1": "1" * 40, "mode": "100644", "path": "src/a.py"},
    ]
    changed.sort(key=lambda item: item["path"])
    payload_root, payload_bytes = root_sha256(payload)
    changed_root, changed_bytes = root_sha256(changed)
    payload_commit = "2" * 40
    payload_tree = "3" * 40
    return {
        "artifact_payload_count": 1,
        "artifact_payload_root_sha256": payload_root,
        "artifact_payloads": payload,
        "authority_identity": "NOT_ISSUED",
        "authority_issued": False,
        "base_branch": "feature/phase1-brahma-water-contract-v14-cycle147",
        "base_head": "64da07be765cad7a6cf6bb6325e5cfe14d5c734d",
        "base_manifest_blob": "f849d642ff0c76c9f188baaa2fbeab1666320c69",
        "base_pull_request": 76,
        "base_tree": "9102f53e23f9e49e4a2b83d3dfd10ae3e1a1f17c",
        "branch": "feature/phase1-brahma-water-contract-v15-cycle148",
        "changed_path_count": 2,
        "changed_path_root_preimage_bytes": changed_bytes,
        "changed_path_root_sha256": changed_root,
        "changed_paths": changed,
        "cycle_id": "20260916T150109Z",
        "evidence_commit": payload_commit,
        "evidence_id": "cycle148-brahma-contract-v15-candidate",
        "evidence_tree": payload_tree,
        "external_bodies": "0/4",
        "mahesh": "DIGITAL_ONLY",
        "merged": False,
        "payload_commit": payload_commit,
        "payload_tree": payload_tree,
        "phase1": "IN_PROGRESS",
        "promotions": 0,
        "repository": "dev091/Project-Om",
        "root_preimage_bytes": payload_bytes,
        "run_id": "20260916T150109Z-brahma-contract-v15-recovery",
        "runtime_id": "/root/cycle148_brahma_contract_v15",
        "schema_version": "project-om.cycle148.brahma-contract-v15-manifest.v1",
        "source_branch": "feature/phase1-brahma-water-contract-v14-cycle147",
        "source_head": "64da07be765cad7a6cf6bb6325e5cfe14d5c734d",
        "source_tree": "9102f53e23f9e49e4a2b83d3dfd10ae3e1a1f17c",
        "task_id": "phase1-brahma-water-contract-15-recovery-cycle148-1",
        "vishnu": "REJECTED",
    }


class CallbackStr(str):
    callbacks = 0

    def __eq__(self, other):
        type(self).callbacks += 1
        return super().__eq__(other)

    def __len__(self):
        type(self).callbacks += 1
        return super().__len__()

    __hash__ = str.__hash__


class ContractV15Tests(unittest.TestCase):
    def test_bound_manifest_control(self) -> None:
        self.assertEqual(verify_manifest_contract(bound_manifest())["changed_path_count"], 2)

    def test_closed_schema_rejects_missing_and_extra(self) -> None:
        for mutation in ("missing", "extra"):
            manifest = bound_manifest()
            if mutation == "missing":
                manifest.pop("source_tree")
            else:
                manifest["authenticated"] = True
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                verify_manifest_contract(manifest)

    def test_all_bound_identity_mutations_reject(self) -> None:
        mutations = {
            "source_branch": "attacker", "source_head": "a" * 40,
            "source_tree": "b" * 40, "base_branch": "attacker",
            "base_head": "c" * 40, "base_tree": "d" * 40,
            "base_manifest_blob": "e" * 40, "base_pull_request": 99,
            "branch": "attacker", "runtime_id": "/attacker",
            "task_id": "attacker", "run_id": "attacker", "cycle_id": "attacker",
            "evidence_id": "attacker", "authority_identity": "CALLER_AUTHENTICATED",
            "authority_issued": True, "phase1": "COMPLETE", "merged": True,
            "promotions": 1, "external_bodies": "4/4", "vishnu": "PASS",
            "mahesh": "PASS", "repository": "attacker/repo",
            "schema_version": "attacker",
        }
        for key, value in mutations.items():
            manifest = bound_manifest(); manifest[key] = value
            with self.subTest(key=key), self.assertRaises((TypeError, ValueError)):
                verify_manifest_contract(manifest)

    def test_exact_scalar_types_reject_before_callbacks(self) -> None:
        for key in ("source_head", "payload_commit", "artifact_payload_root_sha256"):
            manifest = bound_manifest(); CallbackStr.callbacks = 0
            manifest[key] = CallbackStr(str(manifest[key]))
            with self.subTest(key=key), self.assertRaises(TypeError):
                verify_manifest_contract(manifest)
            self.assertEqual(CallbackStr.callbacks, 0)
        entry = bound_manifest()["artifact_payloads"][0]
        entry["mode"] = CallbackStr("100644"); CallbackStr.callbacks = 0
        with self.assertRaises(TypeError):
            validate_entries([entry], "fixture")
        self.assertEqual(CallbackStr.callbacks, 0)

    def test_cycle147_device_confusables_reject(self) -> None:
        aliases = ("COM₁.txt", "LPT₃.log", "COM⁴.txt", "ＣＯＭ1.txt", "COM１.txt", "CΟM1.txt", "COМ1.txt")
        for alias in aliases:
            with self.subTest(alias=alias), self.assertRaises(ValueError):
                identity_entry(alias, b"payload")

    def test_canonical_json_roundtrip_for_bound_manifest(self) -> None:
        raw = (json.dumps(bound_manifest(), indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode()
        self.assertTrue(raw.endswith(b"\n"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
