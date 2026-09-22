import hashlib
import json
import os
import tempfile
import unittest
from dataclasses import FrozenInstanceError
from pathlib import Path
from unittest.mock import patch

from scripts.cycle292_authority import (
    AuthorityError,
    CandidateContext,
    DispatchContext,
    FINALIZER_PATH,
    VERIFIER_PATH,
    WORKFLOW_PATH,
    assert_credentials_scrubbed,
    verify_candidate,
    verify_dispatcher,
)
from scripts.cycle292_finalize import finalize, verify
from scripts.validate_cycle292_dispatcher import validate_text


H1 = "1" * 40
H2 = "2" * 40
H3 = "3" * 40
T1 = "a" * 40


class FakeRepo:
    def __init__(self):
        self.objects = {}
        self.trees = {H1: T1}
        self.ancestor = True

    def add(self, rev, path, data):
        if not isinstance(data, bytes):
            data = (json.dumps(data, sort_keys=True) + "\n").encode()
        self.objects[(rev, path)] = data
        return {
            "path": path,
            "git_blob_sha": hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest(),
            "sha256": hashlib.sha256(data).hexdigest(),
            "size_bytes": len(data),
        }

    def bytes_at(self, revision, path):
        return self.objects[(revision, path)]

    def blob_at(self, revision, path):
        data = self.bytes_at(revision, path)
        return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()

    def tree_at(self, revision):
        return self.trees[revision]

    def is_ancestor(self, ancestor, descendant):
        return self.ancestor


def fixture():
    repo = FakeRepo()
    workflow = repo.add(H1, WORKFLOW_PATH, b"reviewed workflow\n")
    verifier = repo.add(H1, VERIFIER_PATH, b"typed verifier\n")
    finalizer = repo.add(H1, FINALIZER_PATH, b"typed finalizer\n")
    dispatcher = {
        "kind": "project_om_reviewed_dispatcher_authority_v2",
        "repository": "dev091/Project-Om",
        "ref": "refs/heads/main",
        "dispatcher_revision": H1,
        "dispatcher_tree_sha": T1,
        "workflow": workflow,
        "verifier_module": verifier,
        "finalizer_module": finalizer,
    }
    manifest = {"execution_workflow": None}
    manifest_id = repo.add(H1, "research/operations/source-manifest.json", manifest)
    source = repo.add(H1, "src/example.py", b"x = 1\n")
    execution = repo.add(H1, ".github/workflows/reviewed.yml", b"reviewed\n")
    manifest["execution_workflow"] = execution
    manifest_id = repo.add(H1, "research/operations/source-manifest.json", manifest)
    authority = {
        "kind": "project_om_approved_workbench_source",
        "candidate_revision": H1,
        "candidate_tree_sha": T1,
        "manifest": manifest_id,
        "required_files": [manifest_id, source, execution],
        "execution_workflow": execution,
        "source_body_status": "UNVERIFIED_0_OF_4",
    }
    authority_path = "research/operations/authorities/a.json"
    authority_id = repo.add(H2, authority_path, authority)
    index = {
        "kind": "project_om_workbench_source_authority_index",
        "candidate_revision": H1,
        "source_authority_record": authority_id,
    }
    index_path = f"research/operations/authority-index/{H1}.json"
    index_id = repo.add(H2, index_path, index)
    readiness = {
        "kind": "project_om_workbench_readiness",
        "candidate_revision": H1,
        "candidate_tree_sha": T1,
        "records_revision": H2,
        "revision_registry": index_id,
    }
    return repo, dispatcher, readiness, authority, authority_path


def mutation(value):
    return json.loads(json.dumps(value))


class TypedAuthorityTests(unittest.TestCase):
    def setUp(self):
        self.repo, self.dispatcher, self.readiness, self.authority, self.authority_path = fixture()
        self.dispatch_ctx = DispatchContext("dev091/Project-Om", "refs/heads/main", H1, H1, H1, T1)
        self.candidate_ctx = CandidateContext(H1, H1, T1)

    def assertRejects(self, function, code=None):
        with self.assertRaises(AuthorityError) as raised:
            function()
        if code:
            self.assertEqual(raised.exception.code, code)

    def test_positive_controls(self):
        verify_dispatcher(self.repo, H3, self.dispatch_ctx, self.dispatcher)
        proof = verify_candidate(self.repo, H3, self.candidate_ctx, self.readiness)
        self.assertEqual(proof["required_file_count"], 3)

    def test_exact_primitive_types_bool_is_not_int(self):
        bad = mutation(self.dispatcher)
        bad["workflow"]["size_bytes"] = True
        self.assertRejects(lambda: verify_dispatcher(self.repo, H3, self.dispatch_ctx, bad), "IDENTITY_SCHEMA_INVALID")

    def test_dispatcher_false_accept_regressions(self):
        cases = {
            "dispatcher-revision-check-dead": ("dispatcher_revision", H2, "DISPATCH_AUTHORITY_REVISION_MISMATCH"),
            "dispatcher-tree-check-dead": ("dispatcher_tree_sha", H2, "DISPATCH_AUTHORITY_TREE_MISMATCH"),
            "dispatcher-kind-relabel-dead-token": ("kind", "renamed", "DISPATCH_AUTHORITY_KIND_INVALID"),
            "dispatcher-path-substitute-dead-token": ("workflow.path", "wrong.yml", "IDENTITY_PATH_MISMATCH"),
        }
        for name, (field, value, code) in cases.items():
            with self.subTest(name=name):
                bad = mutation(self.dispatcher)
                if field == "workflow.path":
                    bad["workflow"]["path"] = value
                else:
                    bad[field] = value
                self.assertRejects(lambda b=bad: verify_dispatcher(self.repo, H3, self.dispatch_ctx, b), code)
        for name, field in {
            "dispatcher-blob-check-dead": "git_blob_sha",
            "dispatcher-size-check-dead": "size_bytes",
            "dispatcher-sha256-check-dead": "sha256",
        }.items():
            with self.subTest(name=name):
                bad = mutation(self.dispatcher)
                bad["workflow"][field] = 0 if field == "size_bytes" else ("0" * (40 if field == "git_blob_sha" else 64))
                self.assertRejects(lambda b=bad: verify_dispatcher(self.repo, H3, self.dispatch_ctx, b))

    def test_provenance_is_frozen_and_overwrite_regressions_reject(self):
        fields = {
            "repository-env-overwrite": "repository",
            "main-ref-env-overwrite": "ref",
            "workflow-sha-env-overwrite": "workflow_sha",
            "remote-main-overwrite": "remote_main",
        }
        for name, field in fields.items():
            with self.subTest(name=name):
                with self.assertRaises(FrozenInstanceError):
                    setattr(self.dispatch_ctx, field, "forged")

    def test_candidate_authority_false_accept_regressions(self):
        simple = {
            "readiness-kind-check-dead": ("kind", "bad", "READINESS_KIND_INVALID"),
            "readiness-candidate-check-dead": ("candidate_revision", H2, "READINESS_CANDIDATE_MISMATCH"),
            "readiness-tree-check-dead": ("candidate_tree_sha", H2, "READINESS_TREE_MISMATCH"),
        }
        for name, (field, value, code) in simple.items():
            with self.subTest(name=name):
                bad = mutation(self.readiness); bad[field] = value
                self.assertRejects(lambda b=bad: verify_candidate(self.repo, H3, self.candidate_ctx, b), code)
        self.repo.ancestor = False
        self.assertRejects(lambda: verify_candidate(self.repo, H3, self.candidate_ctx, self.readiness), "RECORDS_NOT_ANCESTOR")
        self.repo.ancestor = True
        for name, field, value, code in (
            ("authority-candidate-check-dead", "candidate_revision", H2, "AUTHORITY_CANDIDATE_MISMATCH"),
            ("authority-tree-check-dead", "candidate_tree_sha", H2, "AUTHORITY_TREE_MISMATCH"),
            ("required-files-check-dead", "required_files", [], "REQUIRED_FILES_INVALID"),
            ("workflow-closure-check-dead", "required_files", self.authority["required_files"][:-1], "WORKFLOW_NOT_IN_CLOSURE"),
        ):
            with self.subTest(name=name):
                bad_authority = mutation(self.authority); bad_authority[field] = value
                authority_id = self.repo.add(H2, self.authority_path, bad_authority)
                index_path = f"research/operations/authority-index/{H1}.json"
                index = {"kind": "project_om_workbench_source_authority_index", "candidate_revision": H1, "source_authority_record": authority_id}
                self.readiness["revision_registry"] = self.repo.add(H2, index_path, index)
                self.assertRejects(lambda: verify_candidate(self.repo, H3, self.candidate_ctx, self.readiness), code)
                self.repo, self.dispatcher, self.readiness, self.authority, self.authority_path = fixture()
        with self.subTest(name="reviewed-workflow-semantics-dead"):
            changed = self.repo.objects[(H1, ".github/workflows/reviewed.yml")] + b"disabled\n"
            self.repo.objects[(H1, ".github/workflows/reviewed.yml")] = changed
            self.assertRejects(lambda: verify_candidate(self.repo, H3, self.candidate_ctx, self.readiness), "IDENTITY_BLOB_MISMATCH")

    def test_manifest_omission_from_closure_rejected(self):
        bad_authority = mutation(self.authority)
        bad_authority["required_files"] = bad_authority["required_files"][1:]
        authority_id = self.repo.add(H2, self.authority_path, bad_authority)
        index_path = f"research/operations/authority-index/{H1}.json"
        index = {"kind": "project_om_workbench_source_authority_index", "candidate_revision": H1, "source_authority_record": authority_id}
        self.readiness["revision_registry"] = self.repo.add(H2, index_path, index)
        self.assertRejects(lambda: verify_candidate(self.repo, H3, self.candidate_ctx, self.readiness), "MANIFEST_NOT_IN_CLOSURE")

    def test_print_instead_of_fail_not_possible(self):
        bad = mutation(self.dispatcher); bad["repository"] = "forged/repo"
        self.assertRejects(lambda: verify_dispatcher(self.repo, H3, self.dispatch_ctx, bad), "DISPATCH_AUTHORITY_SCOPE_MISMATCH")

    def test_credential_reintroduction_rejected(self):
        with patch.dict(os.environ, {"GITHUB_TOKEN": "reintroduced"}, clear=False):
            self.assertRejects(assert_credentials_scrubbed, "CREDENTIAL_ENV_PRESENT")


class FinalizerTests(unittest.TestCase):
    def test_failure_paths_write_complete_evidence_before_nonzero(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td); (root / "required.log").write_text("ok")
            self.assertEqual(finalize(root, "failure", "", ("required.log",)), 1)
            self.assertTrue((root / "checksums.json").is_file())
            self.assertEqual(json.loads((root / "finalization.json").read_text())["verdict"], "FAIL_PREVIOUS_STEP")
        with tempfile.TemporaryDirectory() as td:
            root = Path(td); (root / "required.log").write_text("ok")
            self.assertEqual(finalize(root, "success", "M file\n", ("required.log",)), 1)
            self.assertEqual(json.loads((root / "finalization.json").read_text())["verdict"], "FAIL_DIRTY")
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self.assertEqual(finalize(root, "success", "", ("missing.log",)), 1)
            self.assertEqual(json.loads((root / "finalization.json").read_text())["verdict"], "FAIL_MISSING_EVIDENCE")

    def test_pass_and_verdict_overwrite_detection(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td); (root / "required.log").write_text("ok")
            self.assertEqual(finalize(root, "success", "", ("required.log",)), 0)
            self.assertTrue(verify(root))
            (root / "finalization.json").write_text('{"verdict":"PASS"}\n')
            self.assertFalse(verify(root))


class WorkflowStructureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path = Path(".github/workflows/cycle292-exact-revision-dispatch.yml")
        cls.text = cls.path.read_text(encoding="utf-8")

    def test_structural_baseline(self):
        self.assertEqual(validate_text(self.text), [])

    def test_cycle290_and_control_attacks_reject(self):
        replacements = {
            "absent-trigger": ("workflow_dispatch:", "schedule:"),
            "optional-input": ("required: true", "required: false"),
            "short-sha": ("^[0-9a-f]{40}$", "^[0-9a-f]{7}$"),
            "mixed-case-sha": ("^[0-9a-f]{40}$", "^[0-9A-Fa-f]{40}$"),
            "branch-fetch": ('git fetch --no-tags --depth=1 origin "$CANDIDATE_REVISION"', "git fetch origin main"),
            "unsafe-interpolation": ('printf \'%s\\n\' "$CANDIDATE_REVISION"', 'echo "${{ inputs.candidate_revision }}"'),
            "write-permission": ("contents: read", "contents: write"),
            "missing-candidate-head-equality": ('test "$resolved_head" = "$CANDIDATE_REVISION"', 'echo "$resolved_head"'),
            "missing-readiness": ("python scripts/cycle292_authority.py candidate", "echo candidate"),
            "missing-workflow-identity": ("python scripts/cycle292_authority.py dispatcher", "echo dispatcher"),
            "cancel-in-progress": ("cancel-in-progress: false", "cancel-in-progress: true"),
            "artifact-omission": ("actions/upload-artifact@v4", "actions/checkout@v4"),
            "commented-head-equalities": ('          test "$resolved_head" = "$CANDIDATE_REVISION"', '          # test "$resolved_head" = "$CANDIDATE_REVISION"'),
            "commented-remote-head-proof": ("          export REMOTE_MAIN=", "          # export REMOTE_MAIN="),
            "commented-credential-scrub": ("          git config --local --unset-all", "          # git config --local --unset-all"),
            "job-level-write-permission": ("    runs-on: ubuntu-latest", "    permissions:\n      packages: write\n    runs-on: ubuntu-latest"),
            "masked-authority-command": ("python scripts/cycle292_authority.py dispatcher", "python scripts/cycle292_authority.py dispatcher || true"),
            "commented-artifact-control": ("          if-no-files-found: error", "          # if-no-files-found: error"),
            "dead-comment-concurrency": ("  group: cycle292-exact-revision-${{ inputs.candidate_revision }}", "  group: global"),
            "checkout-ref-feature": ("          ref: main", "          ref: feature"),
        }
        self.assertEqual(len(replacements), 20)
        for name, (old, new) in replacements.items():
            with self.subTest(name=name):
                attacked = self.text.replace(old, new, 1)
                self.assertNotEqual(attacked, self.text)
                self.assertTrue(validate_text(attacked), name)


if __name__ == "__main__":
    unittest.main()
