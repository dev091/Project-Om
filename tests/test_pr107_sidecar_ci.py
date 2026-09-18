"""Focused regressions for the bounded, additive PR107 sidecar audit."""
from __future__ import annotations

import copy
from hashlib import sha256
import importlib.util
import os
from pathlib import Path
import shutil
import tempfile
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

    def test_job_level_runner_context_rejected_but_step_env_allowed(self) -> None:
        invalid = b"""jobs:\n  bounded-sidecar:\n    env:\n      CACHE: ${{ runner.temp }}/cache\n    steps: []\n"""
        self.reject(
            "RUNNER_CONTEXT_FORBIDDEN_IN_JOB_ENV",
            AUDIT.check_workflow_context_scope,
            invalid,
        )
        valid = b"""jobs:\n  bounded-sidecar:\n    steps:\n      - name: Run\n        env:\n          CACHE: ${{ runner.temp }}/cache\n        run: python -B test.py\n"""
        self.assertEqual(
            AUDIT.check_workflow_context_scope(valid),
            {"forbidden_job_env_runner_contexts": 0},
        )
        self.reject("INVALID_WORKFLOW_BYTES", AUDIT.check_workflow_context_scope, "")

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

    @unittest.skipUnless(
        os.environ.get("GITHUB_ACTIONS") == "true",
        "exact-checkout integration runs only inside GitHub Actions",
    )
    def test_exact_current_head_in_clean_detached_worktree(self) -> None:
        """Replay the complete verifier away from logs in the primary checkout."""
        repository = Path(__file__).resolve().parents[1]
        head = AUDIT.git(repository, "rev-parse", "--verify", "HEAD").decode("ascii").strip()
        runner_temp = Path(os.environ["RUNNER_TEMP"]).resolve()
        worktree = Path(tempfile.mkdtemp(prefix="project-om-pr108-clean-", dir=runner_temp))
        worktree.rmdir()  # git worktree add owns creation of the detached checkout.
        added = False
        try:
            AUDIT.git(
                repository,
                "worktree",
                "add",
                "--detach",
                str(worktree),
                head,
            )
            added = True
            self.assertNotIn(repository, worktree.parents)
            receipt = AUDIT.verify(worktree, head)
            self.assertEqual(receipt["result"], "PASS_BOUNDED_ADDITIVE_SIDECAR_ONLY")
            self.assertEqual(receipt["candidate_commit"], head)
            self.assertEqual(receipt["exact_parent_commit"], AUDIT.EXPECTED_PARENT)
            self.assertEqual(receipt["exact_parent_tree"], AUDIT.EXPECTED_PARENT_TREE)
            self.assertEqual(receipt["pr107_blobs_preserved"], 640)
            self.assertEqual(receipt["declared_additions"], sorted(AUDIT.DECLARED_ADDITIONS))
            self.assertEqual(len(receipt["addition_identities"]), 3)
            self.assertEqual(receipt["authority"], "NON_AUTHENTICATING")
            self.assertFalse(receipt["source_body_authenticated"])
            self.assertFalse(receipt["evidence_promoted"])
            self.assertFalse(receipt["vishnu_gate_granted"])
            self.assertFalse(receipt["mahesh_physical_authorization"])
            self.assertFalse(receipt["phase1_complete"])
            self.assertTrue(receipt["tracked_and_untracked_checkout_clean"])
        finally:
            if added:
                try:
                    AUDIT.git(repository, "worktree", "remove", "--force", str(worktree))
                except AUDIT.SidecarAuditError:
                    shutil.rmtree(worktree, ignore_errors=True)
            else:
                shutil.rmtree(worktree, ignore_errors=True)
            AUDIT.git(repository, "worktree", "prune")


if __name__ == "__main__":
    unittest.main()
