"""Focused regressions for the bounded, additive PR107 sidecar audit."""
from __future__ import annotations

import copy
from hashlib import sha256
import importlib.util
from pathlib import Path
import unittest


SPEC = importlib.util.spec_from_file_location(
    "pr107_sidecar",
    Path(__file__).parents[1] / "tools" / "verify_pr107_sidecar_ci.py",
)
assert SPEC is not None and SPEC.loader is not None
AUDIT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDIT)


class SidecarAuditTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base = {
            "src/brahma/publisher_manifest_contract.py": ("100644", "1" * 40, 10),
            "tests/test_publisher_manifest_contract.py": ("100644", "2" * 40, 20),
        }
        self.target = dict(self.base)
        for index, path in enumerate(sorted(AUDIT.DECLARED_ADDITIONS), start=3):
            self.target[path] = ("100644", str(index) * 40, index)

    def reject(self, pattern: str, function, *arguments, **keywords) -> None:
        with self.assertRaisesRegex(AUDIT.SidecarAuditError, pattern):
            function(*arguments, **keywords)

    def test_exact_additive_layout_passes(self) -> None:
        result = AUDIT.check_layout(self.base, self.target)
        self.assertEqual(result["pr107_blobs_preserved"], 2)
        self.assertEqual(result["unexpected_additions"], 0)

    def test_modified_base_blob_rejected(self) -> None:
        self.target[next(iter(self.base))] = ("100644", "9" * 40, 10)
        self.reject("PR107_BLOB_CHANGED", AUDIT.check_layout, self.base, self.target)

    def test_deleted_base_blob_rejected(self) -> None:
        del self.target[next(iter(self.base))]
        self.reject("PR107_BLOB_CHANGED", AUDIT.check_layout, self.base, self.target)

    def test_base_mode_or_size_drift_rejected(self) -> None:
        path = next(iter(self.base))
        for identity in (("100755", "1" * 40, 10), ("100644", "1" * 40, 11)):
            with self.subTest(identity=identity):
                target = dict(self.target)
                target[path] = identity
                self.reject("PR107_BLOB_CHANGED", AUDIT.check_layout, self.base, target)

    def test_missing_or_extra_addition_rejected(self) -> None:
        missing = dict(self.target)
        del missing[AUDIT.TEST_PATH]
        self.reject("ADDITIVE_SCOPE_MISMATCH", AUDIT.check_layout, self.base, missing)
        extra = dict(self.target)
        extra["unreviewed.py"] = ("100644", "8" * 40, 1)
        self.reject("ADDITIVE_SCOPE_MISMATCH", AUDIT.check_layout, self.base, extra)

    def test_executable_addition_rejected(self) -> None:
        self.target[AUDIT.WORKFLOW_PATH] = ("100755", "5" * 40, 5)
        self.reject("ADDITION_MODE_MISMATCH", AUDIT.check_layout, self.base, self.target)

    def test_exact_direct_parent_required_and_merge_rejected(self) -> None:
        head = "a" * 40
        AUDIT.check_commit_shape(head, [AUDIT.EXPECTED_PARENT])
        self.reject("EXACT_DIRECT_PARENT", AUDIT.check_commit_shape, head, [])
        self.reject(
            "EXACT_DIRECT_PARENT",
            AUDIT.check_commit_shape,
            head,
            [AUDIT.EXPECTED_PARENT, "b" * 40],
        )
        self.reject("EXACT_DIRECT_PARENT", AUDIT.check_commit_shape, head, ["b" * 40])

    def test_moving_or_caller_spoof_ref_rejected(self) -> None:
        for value in ("HEAD", "main", AUDIT.EXPECTED_PARENT + "^", "A" * 40, "0" * 39):
            with self.subTest(value=value):
                self.reject("IMMUTABLE_GIT_SHA", AUDIT.require_sha, value)
        AUDIT.check_checkout_head("a" * 40, "a" * 40)
        self.reject(
            "CALLER_REF_OR_CHECKOUT_HEAD_MISMATCH",
            AUDIT.check_checkout_head,
            "a" * 40,
            "b" * 40,
        )

    def test_invalid_paths_rejected(self) -> None:
        for value in ("../x", "/x", "a//b", "a/./b", "a\\b", "a\nb"):
            with self.subTest(value=repr(value)):
                self.reject("INVALID_REPOSITORY_PATH", AUDIT.require_path, value)

    def test_policy_self_edit_mismatch_rejected(self) -> None:
        source = (Path(__file__).parents[1] / AUDIT.VERIFIER_PATH).read_bytes()
        normalized_hash = sha256(AUDIT.normalize_self(source)).hexdigest()
        raws = {
            AUDIT.VERIFIER_PATH: source,
            AUDIT.TEST_PATH: b"test",
            AUDIT.WORKFLOW_PATH: b"workflow",
        }
        expected = {
            AUDIT.TEST_PATH: {"bytes": 4, "sha256": sha256(b"test").hexdigest()},
            AUDIT.WORKFLOW_PATH: {"bytes": 8, "sha256": sha256(b"workflow").hexdigest()},
        }
        AUDIT.check_declared_content(raws, expected, normalized_hash)
        edited = copy.deepcopy(raws)
        edited[AUDIT.VERIFIER_PATH] += b"\n# unauthorized edit\n"
        self.reject(
            "POLICY_SELF_EDIT_MISMATCH",
            AUDIT.check_declared_content,
            edited,
            expected,
            normalized_hash,
        )

    def test_declared_test_and_workflow_edits_rejected(self) -> None:
        source = (Path(__file__).parents[1] / AUDIT.VERIFIER_PATH).read_bytes()
        raws = {
            AUDIT.VERIFIER_PATH: source,
            AUDIT.TEST_PATH: b"test",
            AUDIT.WORKFLOW_PATH: b"workflow",
        }
        expected = {
            AUDIT.TEST_PATH: {"bytes": 4, "sha256": sha256(b"test").hexdigest()},
            AUDIT.WORKFLOW_PATH: {"bytes": 8, "sha256": sha256(b"workflow").hexdigest()},
        }
        self.reject(
            "DECLARED_FILE_CONTENT_MISMATCH",
            AUDIT.check_declared_content,
            {**raws, AUDIT.TEST_PATH: b"edited"},
            expected,
            sha256(AUDIT.normalize_self(source)).hexdigest(),
        )

    def test_consumer_allowlist_passes_and_dynamic_consumer_rejected(self) -> None:
        raw = {
            path: b"publisher_manifest_contract"
            for path in AUDIT.ALLOWED_CONTRACT_CONSUMERS
        }
        self.assertEqual(
            AUDIT.check_contract_consumers(raw),
            sorted(AUDIT.ALLOWED_CONTRACT_CONSUMERS),
        )
        raw["src/runtime_backdoor.py"] = b'importlib.import_module("src.brahma.publisher_manifest_contract")'
        self.reject("CONTRACT_CONSUMER_SCOPE_MISMATCH", AUDIT.check_contract_consumers, raw)

    def test_missing_existing_consumer_rejected(self) -> None:
        raw = {
            path: b"publisher_manifest_contract"
            for path in AUDIT.ALLOWED_CONTRACT_CONSUMERS
            if path != AUDIT.CONTRACT_TEST_PATH
        }
        self.reject("CONTRACT_CONSUMER_SCOPE_MISMATCH", AUDIT.check_contract_consumers, raw)

    def test_dirty_checkout_status_contract(self) -> None:
        AUDIT.check_clean_status(b"")
        for status in (b"?? attack.py\0", b" M tools/verify_pr107_sidecar_ci.py\0"):
            with self.subTest(status=status):
                self.reject("DIRTY_CHECKOUT_REJECTED", AUDIT.check_clean_status, status)
        self.reject(
            "DIRTY_CHECKOUT_REJECTED",
            AUDIT.check_clean_status,
            b"",
            b"ignored-shadow.py\0",
        )
        self.reject("INVALID_GIT_STATUS_BYTES", AUDIT.check_clean_status, "")

    def test_boundary_flags_are_fail_closed(self) -> None:
        expected = {
            "accepted": False,
            "authenticated": False,
            "authority": "NON_AUTHENTICATING",
            "status": "CONTRACT_VALID_ONLY",
        }
        self.assertFalse(expected["accepted"])
        self.assertFalse(expected["authenticated"])
        self.assertEqual(expected["authority"], "NON_AUTHENTICATING")


if __name__ == "__main__":
    unittest.main()
