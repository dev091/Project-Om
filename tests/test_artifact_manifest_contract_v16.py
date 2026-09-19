"""Cycle149 exact-container and closed device-confusable regressions."""

from __future__ import annotations

import copy
import unittest

from src.council.artifact_manifest import (
    contract_v16_identity_fields,
    identity_entry,
    root_preimage,
    root_sha256,
    verify_manifest_contract,
)


def bound_manifest_v16() -> dict[str, object]:
    payload = [identity_entry("artifacts/a.txt", b"a")]
    changed = [
        {key: payload[0][key] for key in ("git_blob_sha1", "mode", "path")},
        {"git_blob_sha1": "1" * 40, "mode": "100644", "path": "src/a.py"},
    ]
    changed.sort(key=lambda item: item["path"])
    payload_root, payload_bytes = root_sha256(payload)
    changed_root, changed_bytes = root_sha256(changed)
    return {
        "artifact_payload_count": 1,
        "artifact_payload_root_sha256": payload_root,
        "artifact_payloads": payload,
        "changed_path_count": 2,
        "changed_path_root_preimage_bytes": changed_bytes,
        "changed_path_root_sha256": changed_root,
        "changed_paths": changed,
        "root_preimage_bytes": payload_bytes,
        **contract_v16_identity_fields("2" * 40, "3" * 40),
    }


class CallbackList(list):
    callbacks = 0

    def __iter__(self):
        type(self).callbacks += 1
        return super().__iter__()

    def __len__(self):
        type(self).callbacks += 1
        return super().__len__()


class CallbackDict(dict):
    callbacks = 0

    def __iter__(self):
        type(self).callbacks += 1
        return super().__iter__()

    def keys(self):
        type(self).callbacks += 1
        return super().keys()


class CallbackIterable:
    callbacks = 0

    def __iter__(self):
        type(self).callbacks += 1
        return iter([identity_entry("artifacts/z.txt", b"z")])


class ContractV16Tests(unittest.TestCase):
    def test_bound_manifest_control(self) -> None:
        self.assertEqual(verify_manifest_contract(bound_manifest_v16())["changed_path_count"], 2)

    def test_closed_confusable_device_policy(self) -> None:
        aliases = (
            "C\u041eM1.txt", "\u0421OM1.txt", "CO\u039c1.txt", "\u03f9OM1.txt",
            "C\u0555M1.txt", "L\u0420\u04221.txt", "L\u03a1T1.txt", "\u13deOM1.txt",
        )
        for alias in aliases:
            with self.subTest(alias=alias), self.assertRaises(ValueError):
                identity_entry(alias, b"x")

    def test_exact_top_level_lists_reject_before_callbacks(self) -> None:
        for field in ("artifact_payloads", "changed_paths"):
            manifest = bound_manifest_v16()
            CallbackList.callbacks = 0
            manifest[field] = CallbackList(manifest[field])
            with self.subTest(field=field), self.assertRaises(TypeError):
                verify_manifest_contract(manifest)
            self.assertEqual(CallbackList.callbacks, 0)

    def test_exact_entry_dicts_reject_before_callbacks(self) -> None:
        for field in ("artifact_payloads", "changed_paths"):
            manifest = bound_manifest_v16()
            CallbackDict.callbacks = 0
            manifest[field][0] = CallbackDict(manifest[field][0])
            with self.subTest(field=field), self.assertRaises(TypeError):
                verify_manifest_contract(manifest)
            self.assertEqual(CallbackDict.callbacks, 0)

    def test_root_preimage_rejects_caller_iterable_before_callback(self) -> None:
        CallbackIterable.callbacks = 0
        with self.assertRaises(ValueError):
            root_preimage(CallbackIterable())
        self.assertEqual(CallbackIterable.callbacks, 0)

    def test_fresh_mutations_and_control(self) -> None:
        mutations = (
            lambda m: m["changed_paths"][0].update(mode="100755"),
            lambda m: m["changed_paths"][0].update(git_blob_sha1="f" * 40),
            lambda m: m.update(root_preimage_bytes=True),
            lambda m: m.update(changed_path_root_preimage_bytes=1.0),
            lambda m: m.update(base_pull_request=True),
        )
        for mutate in mutations:
            manifest = bound_manifest_v16()
            mutate(manifest)
            with self.assertRaises((TypeError, ValueError)):
                verify_manifest_contract(manifest)
        self.assertEqual(verify_manifest_contract(copy.deepcopy(bound_manifest_v16()))["artifact_payload_count"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
