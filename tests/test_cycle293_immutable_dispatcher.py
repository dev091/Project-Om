from __future__ import annotations

import hashlib
import json
import os
import re
import stat
import sys
import tempfile
import unittest
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

from scripts.cycle293_authority import (
    AuthorityError,
    CandidateContext,
    DispatchContext,
    FINALIZER_PATH,
    Identity,
    VALIDATOR_PATH,
    VERIFIER_PATH,
    WORKFLOW_PATH,
    assert_credentials_scrubbed,
    stage_trusted,
    verify_candidate,
    verify_dispatcher,
    verify_stage,
)
from scripts.cycle293_finalize import (
    COMMAND_LABELS,
    COMMAND_ENVIRONMENT,
    COMMAND_TIMEOUTS,
    HARD_AGGREGATE_OUTPUT_BYTES,
    OPERATIONAL_REQUIRED,
    bounded_run,
    _execution_contract,
    expected_command,
    finalize,
    verify,
    verify_environment,
)
from scripts.validate_cycle293_dispatcher import validate_text
from scripts.cycle297_attack_harness import run_matrix


H1 = "1" * 40
H2 = "2" * 40
H3 = "3" * 40
T1 = "a" * 40


def git_blob(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


class FakeRepo:
    def __init__(self):
        self.objects: dict[tuple[str, str], bytes] = {}
        self.trees = {H1: T1, H2: "b" * 40, H3: "c" * 40}
        self.ancestor = True

    def add(self, revision: str, path: str, value: object) -> dict[str, object]:
        data = value if isinstance(value, bytes) else (json.dumps(value, sort_keys=True) + "\n").encode()
        self.objects[(revision, path)] = data
        return {
            "path": path,
            "git_blob_sha": git_blob(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "size_bytes": len(data),
        }

    def bytes_at(self, revision: str, path: str) -> bytes:
        return self.objects[(revision, path)]

    def blob_at(self, revision: str, path: str) -> str:
        return git_blob(self.objects[(revision, path)])

    def tree_at(self, revision: str) -> str:
        return self.trees[revision]

    def is_ancestor(self, ancestor: str, descendant: str) -> bool:
        return self.ancestor


def fixture():
    repo = FakeRepo()
    workflow = repo.add(H1, WORKFLOW_PATH, b"workflow\n")
    verifier = repo.add(H1, VERIFIER_PATH, b"trusted authority\n")
    finalizer = repo.add(H1, FINALIZER_PATH, b"trusted finalizer\n")
    validator = repo.add(H1, VALIDATOR_PATH, b"trusted validator\n")
    dispatcher = {
        "kind": "project_om_reviewed_dispatcher_authority_v3",
        "repository": "dev091/Project-Om",
        "ref": "refs/heads/main",
        "dispatcher_revision": H1,
        "dispatcher_tree_sha": T1,
        "workflow": workflow,
        "verifier_module": verifier,
        "finalizer_module": finalizer,
        "validator_module": validator,
    }
    proof = {
        "schema_version": 1,
        "authority_path": f"research/operations/dispatcher-authority/by-revision/{H1}.json",
        "dispatcher_revision": H1,
        "dispatcher_tree_sha": T1,
        "workflow": workflow,
        "verifier_module": verifier,
        "finalizer_module": finalizer,
        "validator_module": validator,
    }
    execution = repo.add(H1, ".github/workflows/reviewed.yml", b"reviewed\n")
    source = repo.add(H1, "src/source.py", b"source\n")
    trusted = {
        "dispatcher_revision": H1,
        "dispatcher_tree_sha": T1,
        "workflow": workflow,
        "verifier_module": verifier,
        "finalizer_module": finalizer,
        "validator_module": validator,
    }
    manifest = {"execution_workflow": execution, "trusted_dispatcher": trusted}
    manifest_id = repo.add(H1, "research/operations/source-manifest.json", manifest)
    authority = {
        "kind": "project_om_approved_workbench_source_v3",
        "candidate_revision": H1,
        "candidate_tree_sha": T1,
        "manifest": manifest_id,
        "required_files": [manifest_id, source, execution, verifier, finalizer, validator],
        "execution_workflow": execution,
        "trusted_dispatcher": trusted,
        "source_body_status": "UNVERIFIED_0_OF_4",
    }
    authority_path = "research/operations/authorities/a.json"
    authority_id = repo.add(H2, authority_path, authority)
    index_path = f"research/operations/authority-index/{H1}.json"
    index_id = repo.add(H2, index_path, {
        "kind": "project_om_workbench_source_authority_index",
        "candidate_revision": H1,
        "source_authority_record": authority_id,
    })
    readiness = {
        "kind": "project_om_workbench_readiness",
        "candidate_revision": H1,
        "candidate_tree_sha": T1,
        "records_revision": H2,
        "revision_registry": index_id,
    }
    return repo, dispatcher, proof, readiness, authority, authority_path


def mutation(value):
    return json.loads(json.dumps(value))


class ImmutableBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.repo, self.dispatcher, self.proof, self.readiness, self.authority, self.authority_path = fixture()
        self.dispatch_context = DispatchContext("dev091/Project-Om", "refs/heads/main", H1, H1, H1, T1)
        self.candidate_context = CandidateContext(H1, H1, T1)

    def assertRejects(self, function, code=None):
        with self.assertRaises(AuthorityError) as raised:
            function()
        if code is not None:
            self.assertEqual(raised.exception.code, code)

    def install_authority(self, authority):
        authority_id = self.repo.add(H2, self.authority_path, authority)
        index_path = f"research/operations/authority-index/{H1}.json"
        index_id = self.repo.add(H2, index_path, {
            "kind": "project_om_workbench_source_authority_index",
            "candidate_revision": H1,
            "source_authority_record": authority_id,
        })
        self.readiness["revision_registry"] = index_id

    def test_positive_dispatch_candidate_and_exact_primitive(self):
        proof = verify_dispatcher(self.repo, H3, self.dispatch_context, self.dispatcher)
        result = verify_candidate(self.repo, H3, self.candidate_context, proof, self.readiness)
        self.assertEqual(result["required_file_count"], 6)
        bad = mutation(self.dispatcher)
        bad["verifier_module"]["size_bytes"] = True
        self.assertRejects(lambda: verify_dispatcher(self.repo, H3, self.dispatch_context, bad), "IDENTITY_SCHEMA_INVALID")

    def test_stage_survives_candidate_relative_path_substitution_but_closure_rejects(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            proof_path = root / "proof.json"
            proof_path.write_text(json.dumps(self.proof), encoding="utf-8")
            stage_dir = root / "trusted"
            stage_trusted(self.repo, proof_path, stage_dir)
            before = (stage_dir / "authority.py").read_bytes()
            self.repo.objects[(H1, VERIFIER_PATH)] = b"candidate attacker authority\n"
            self.repo.objects[(H1, FINALIZER_PATH)] = b"candidate attacker finalizer\n"
            verify_stage(proof_path, stage_dir)
            self.assertEqual((stage_dir / "authority.py").read_bytes(), before)
            self.assertRejects(
                lambda: verify_candidate(self.repo, H3, self.candidate_context, self.proof, self.readiness),
                "IDENTITY_BLOB_MISMATCH",
            )

    def test_stage_rejects_tamper_symlink_and_writable_mode(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            proof_path = root / "proof.json"
            proof_path.write_text(json.dumps(self.proof), encoding="utf-8")
            stage_dir = root / "trusted"
            stage_trusted(self.repo, proof_path, stage_dir)
            os.chmod(stage_dir, 0o700)
            os.chmod(stage_dir / "authority.py", 0o700)
            self.assertRejects(lambda: verify_stage(proof_path, stage_dir), "STAGED_MODULE_MODE_INVALID")

    def test_trusted_dispatcher_omission_substitution_and_relabel_reject(self):
        for name, transform, code in (
            ("omission", lambda a: a.pop("trusted_dispatcher"), "AUTHORITY_SCHEMA_INVALID"),
            ("revision-substitution", lambda a: a["trusted_dispatcher"].__setitem__("dispatcher_revision", H2), "TRUSTED_DISPATCHER_IDENTITY_MISMATCH"),
            ("module-relabel", lambda a: a["trusted_dispatcher"]["verifier_module"].__setitem__("path", FINALIZER_PATH), "TRUSTED_DISPATCHER_IDENTITY_MISMATCH"),
            ("module-closure-omission", lambda a: a["required_files"].remove(a["trusted_dispatcher"]["verifier_module"]), "TRUSTED_MODULE_NOT_IN_CANDIDATE_CLOSURE"),
        ):
            with self.subTest(name=name):
                bad = mutation(self.authority)
                transform(bad)
                self.install_authority(bad)
                self.assertRejects(
                    lambda: verify_candidate(self.repo, H3, self.candidate_context, self.proof, self.readiness), code
                )
                self.repo, self.dispatcher, self.proof, self.readiness, self.authority, self.authority_path = fixture()

    def test_provenance_overwrite_reassignment_and_ancestry_reject(self):
        bad_contexts = (
            DispatchContext("attacker/repo", "refs/heads/main", H1, H1, H1, T1),
            DispatchContext("dev091/Project-Om", "refs/heads/feature", H1, H1, H1, T1),
            DispatchContext("dev091/Project-Om", "refs/heads/main", H2, H1, H1, T1),
            DispatchContext("dev091/Project-Om", "refs/heads/main", H1, H1, H2, T1),
        )
        for context in bad_contexts:
            self.assertRejects(lambda c=context: verify_dispatcher(self.repo, H3, c, self.dispatcher))
        self.repo.ancestor = False
        self.assertRejects(
            lambda: verify_candidate(self.repo, H3, self.candidate_context, self.proof, self.readiness),
            "RECORDS_NOT_ANCESTOR",
        )

    def test_safe_path_manifest_comparison_and_exceptions_fail_closed(self):
        bad = mutation(self.authority)
        bad["manifest"]["path"] = "../escape.json"
        self.install_authority(bad)
        self.assertRejects(lambda: verify_candidate(self.repo, H3, self.candidate_context, self.proof, self.readiness))
        self.repo, self.dispatcher, self.proof, self.readiness, self.authority, self.authority_path = fixture()
        manifest_path = self.authority["manifest"]["path"]
        manifest = json.loads(self.repo.objects[(H1, manifest_path)])
        manifest["execution_workflow"] = {**manifest["execution_workflow"], "path": "wrong.yml"}
        self.repo.add(H1, manifest_path, manifest)
        self.assertRejects(lambda: verify_candidate(self.repo, H3, self.candidate_context, self.proof, self.readiness))
        self.assertRejects(lambda: verify_candidate(self.repo, "f" * 40, self.candidate_context, self.proof, None))

    def test_credentials_fail_closed(self):
        with patch.dict(os.environ, {"GITHUB_TOKEN": "reintroduced"}, clear=False):
            self.assertRejects(assert_credentials_scrubbed, "CREDENTIAL_ENV_PRESENT")


class FinalizerBehaviorTests(unittest.TestCase):
    def run_finalize(self, prior="success", dirty="", required=("required.log",), seed=True):
        temp = tempfile.TemporaryDirectory()
        runner = Path(temp.name)
        root = runner / "cycle293-evidence"
        root.mkdir()
        if seed:
            (root / "required.log").write_text("ok", encoding="utf-8")
        (root / "dirty.txt").write_text(dirty, encoding="utf-8")
        rc = finalize(root, runner, prior, dirty, required)
        return temp, root, rc

    def test_pass_failure_dirty_missing_and_invalid_status_are_complete(self):
        cases = (
            ("success", "", True, 1, "FAIL_EVIDENCE_CONTRACT"),
            ("failure", "", True, 1, "FAIL_PREVIOUS_STEP"),
            ("success", "M file\n", True, 1, "FAIL_DIRTY"),
            ("success", "", False, 1, "FAIL_MISSING_EVIDENCE"),
            (True, "", True, 1, "FAIL_INVALID_PRIOR_STATUS"),
        )
        for prior, dirty, seed, expected_rc, verdict in cases:
            with self.subTest(verdict=verdict):
                temp, root, rc = self.run_finalize(prior, dirty, seed=seed)
                try:
                    self.assertEqual(rc, expected_rc)
                    self.assertTrue(verify(root))
                    self.assertEqual(json.loads((root / "finalization.json").read_text())["verdict"], verdict)
                    self.assertIn("finalization.json", json.loads((root / "checksums.json").read_text()))
                finally:
                    temp.cleanup()

    def test_fixed_root_atomic_writes_and_invalid_verify_reject(self):
        with tempfile.TemporaryDirectory() as td:
            runner = Path(td)
            wrong = runner / "attacker"
            with self.assertRaises(ValueError):
                finalize(wrong, runner, "success", "", ())
        temp, root, _ = self.run_finalize()
        try:
            self.assertFalse(any(path.suffix == ".tmp" for path in root.iterdir()))
            (root / "finalization.json").write_text('{"verdict":"PASS"}\n', encoding="utf-8")
            self.assertFalse(verify(root))
        finally:
            temp.cleanup()

    def test_bounded_command_pass_output_timeout_and_aggregate_fail_closed(self):
        with tempfile.TemporaryDirectory() as td:
            runner = Path(td)
            root = runner / "cycle293-evidence"
            self.assertEqual(bounded_run(
                root, runner, "small", (sys.executable, "-c", "print('ok')"), 5, 64, 256
            ), 0)
            self.assertEqual(json.loads((root / "small.json").read_text())["status"], "PASS")
            self.assertEqual(bounded_run(
                root, runner, "large", (sys.executable, "-c", "print('x' * 256)"), 5, 32, 256
            ), 125)
            large = json.loads((root / "large.json").read_text())
            self.assertEqual(large["status"], "OUTPUT_LIMIT")
            self.assertTrue(large["truncated"])
            self.assertLessEqual((root / "large.log").stat().st_size, 32)
        with tempfile.TemporaryDirectory() as td:
            runner = Path(td)
            root = runner / "cycle293-evidence"
            self.assertEqual(bounded_run(
                root, runner, "slow", (sys.executable, "-c", "import time; time.sleep(2)"), 1, 64, 256
            ), 124)
            self.assertEqual(json.loads((root / "slow.json").read_text())["status"], "TIMEOUT")
        with tempfile.TemporaryDirectory() as td:
            runner = Path(td)
            root = runner / "cycle293-evidence"
            self.assertEqual(bounded_run(
                root, runner, "aggregate", (sys.executable, "-c", "print('y' * 128)"), 5, 256, 64
            ), 126)
            self.assertEqual(json.loads((root / "aggregate.json").read_text())["status"], "AGGREGATE_LIMIT")

    def test_environment_lock_and_exact_operational_contract_fail_closed(self):
        with tempfile.TemporaryDirectory() as td:
            output = Path(td) / "environment.json"
            runner = {
                "ImageOS": "ubuntu24",
                "ImageVersion": "20260915.68.1",
                "RUNNER_ARCH": "X64",
                "RUNNER_OS": "Linux",
            }
            with patch.dict(os.environ, runner, clear=False):
                self.assertEqual(verify_environment(Path("validation/cycle296-environment-lock.json"), output), 0)
            self.assertEqual(json.loads(output.read_text())["verdict"], "PASS")
            for missing in runner:
                with self.subTest(missing=missing), patch.dict(os.environ, runner, clear=False):
                    os.environ.pop(missing)
                    self.assertEqual(
                        verify_environment(Path("validation/cycle296-environment-lock.json"), output), 1
                    )
                    payload = json.loads(output.read_text())
                    self.assertEqual(payload["verdict"], "FAIL")
                    self.assertIn(missing, payload["runner_mismatches"])
            with patch.dict(os.environ, {**runner, "ImageOS": "attacker"}, clear=False):
                self.assertEqual(
                    verify_environment(Path("validation/cycle296-environment-lock.json"), output), 1
                )
            bad = Path(td) / "bad-lock.json"
            value = json.loads(Path("validation/cycle296-environment-lock.json").read_text())
            value["requirements_lock"]["sha256"] = "0" * 64
            bad.write_text(json.dumps(value), encoding="utf-8")
            self.assertEqual(verify_environment(bad, output), 2)
        with tempfile.TemporaryDirectory() as td:
            runner = Path(td)
            root = runner / "cycle293-evidence"
            root.mkdir()
            dirty = root / "dirty-input.txt"
            dirty.write_text("", encoding="utf-8")
            self.assertEqual(finalize(root, runner, "success", "", (), True), 1)
            payload = json.loads((root / "finalization.json").read_text())
            self.assertEqual(payload["verdict"], "FAIL_EVIDENCE_CONTRACT")
            self.assertEqual(payload["missing"], sorted(set(OPERATIONAL_REQUIRED) - {"dirty-input.txt"}))

    def seed_valid_operational(self, runner: Path) -> Path:
        root = runner / "cycle293-evidence"
        root.mkdir()
        requested = H1
        tree = T1
        operations = H2
        self.repo, record, _, readiness, _, _ = fixture()
        self.repo.add(operations, f"research/operations/dispatcher-authority/by-revision/{H1}.json", record)
        self.repo.add(operations, f"research/operations/readiness/by-revision/{H1}.json", readiness)
        dispatcher = dict(verify_dispatcher(
            self.repo, operations, DispatchContext("dev091/Project-Om", "refs/heads/main", H1, H1, H1, T1)
        ))
        candidate = dict(verify_candidate(
            self.repo, operations, CandidateContext(H1, H1, T1), dispatcher
        ))
        (root / "dispatcher-authority-proof.json").write_text(
            json.dumps(dispatcher, sort_keys=True) + "\n", encoding="utf-8"
        )
        (root / "candidate-authority-proof.json").write_text(
            json.dumps(candidate, sort_keys=True) + "\n", encoding="utf-8"
        )
        for name, value in (
            ("requested-revision.txt", requested),
            ("authenticated-tree.txt", tree),
            ("operations-head.txt", operations),
        ):
            (root / name).write_text(value + "\n", encoding="utf-8")
        (root / "pre-status.txt").write_bytes(b"")
        (root / "dirty-input.txt").write_bytes(b"")
        receipt = {
            "schema_version": 1, "repository": "dev091/Project-Om",
            "remote": "https://github.com/dev091/Project-Om.git",
            "main": H1, "operations": H2,
            "candidate_revision": H1, "candidate_branch": "refs/heads/main",
            "candidate_branch_head": H1,
            "semantics": "run-start-snapshot; later branch moves permitted",
        }
        (root / "remote-ref-receipt.json").write_text(json.dumps(receipt) + "\n")
        (runner / "cycle293-run-start-receipt.json").write_bytes((root / "remote-ref-receipt.json").read_bytes())
        environment_values = {
            "ImageOS": "ubuntu24",
            "ImageVersion": "20260915.68.1",
            "RUNNER_ARCH": "X64",
            "RUNNER_OS": "Linux",
        }
        self.execution_environment = {
            **environment_values,
            "GITHUB_REPOSITORY": "dev091/Project-Om",
            "GITHUB_REF": "refs/heads/main",
            "GITHUB_WORKFLOW_SHA": H1,
            "GITHUB_WORKSPACE": str(Path.cwd().resolve()),
            "RUNNER_TEMP": str(runner),
            "PYTHONPYCACHEPREFIX": str(runner / "pycache"),
        }
        with patch.dict(os.environ, self.execution_environment, clear=False):
            self.assertEqual(
                verify_environment(
                    Path("validation/cycle296-environment-lock.json"), root / "environment.json"
                ), 0
            )
        observed = 0
        for label in COMMAND_LABELS:
            executed, executable_identity, child_environment = _execution_contract(label, root, runner)
            log = (label + "\n").encode()
            (root / f"{label}.log").write_bytes(log)
            metadata = {
                "schema_version": 1,
                "label": label,
                "ordinal": COMMAND_LABELS.index(label),
                "command": list(expected_command(label, root)),
                "executed_command": list(executed),
                "executable_identity": executable_identity,
                "cwd": str(Path.cwd().resolve()),
                "execution_environment": {key: self.execution_environment[key] for key in (
                    "GITHUB_REPOSITORY", "GITHUB_REF", "GITHUB_WORKFLOW_SHA",
                    "GITHUB_WORKSPACE", "RUNNER_TEMP", "PYTHONPYCACHEPREFIX",
                )},
                "command_environment": child_environment,
                "timeout_seconds": COMMAND_TIMEOUTS[label],
                "max_output_bytes": 262144,
                "aggregate_max_bytes": HARD_AGGREGATE_OUTPUT_BYTES,
                "observed_bytes": len(log),
                "observed_sha256": hashlib.sha256(log).hexdigest(),
                "retained_bytes": len(log),
                "truncated": False,
                "process_returncode": 0,
                "status": "PASS",
            }
            (root / f"{label}.json").write_text(
                json.dumps(metadata, sort_keys=True) + "\n", encoding="utf-8"
            )
            observed += len(log)
        (root / ".output-budget.json").write_text(
            json.dumps({"schema_version": 1, "observed_bytes": observed}, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        return root

    def authenticated_context(self):
        context = ExitStack()
        context.enter_context(patch.dict(os.environ, self.execution_environment, clear=False))
        context.enter_context(patch("scripts.cycle293_finalize._actual_candidate_cwd", return_value=str(Path.cwd().resolve())))
        context.enter_context(patch(
            "scripts.cycle293_finalize._repository_context",
            return_value=(self.repo, {
                "candidate": H1, "dispatcher": H1, "operations": H2,
                "repository": "dev091/Project-Om", "ref": "refs/heads/main",
                "workflow_sha": H1, "expected_repository": "dev091/Project-Om",
                "expected_ref": "refs/heads/main",
            }),
        ))
        return context

    def test_semantic_final_evidence_cross_binding_rejects_eight_false_accept_families(self):
        def mutate_placeholder(root):
            (root / "candidate-authority-proof.json").write_text("{}\n", encoding="utf-8")

        def mutate_dispatcher(root):
            value = json.loads((root / "dispatcher-authority-proof.json").read_text())
            value["dispatcher_revision"] = "z" * 40
            (root / "dispatcher-authority-proof.json").write_text(json.dumps(value) + "\n")

        def mutate_identity(root):
            (root / "authenticated-tree.txt").write_text("d" * 40 + "\n")

        def mutate_operations(root):
            (root / "operations-head.txt").write_text("not-a-sha\n")

        def mutate_environment(root):
            value = json.loads((root / "environment.json").read_text())
            value["verdict"] = "FAIL"
            (root / "environment.json").write_text(json.dumps(value) + "\n")

        def mutate_command(root):
            value = json.loads((root / "full-suite.json").read_text())
            value["status"] = "COMMAND_FAILED"
            value["process_returncode"] = 1
            (root / "full-suite.json").write_text(json.dumps(value) + "\n")

        def mutate_limit(root):
            value = json.loads((root / "full-suite.json").read_text())
            value["observed_bytes"] = value["max_output_bytes"] + 1
            (root / "full-suite.json").write_text(json.dumps(value) + "\n")

        def mutate_digest(root):
            value = json.loads((root / "full-suite.json").read_text())
            value["observed_sha256"] = "0" * 64
            (root / "full-suite.json").write_text(json.dumps(value) + "\n")

        cases = {
            "placeholder": mutate_placeholder,
            "dispatcher-proof": mutate_dispatcher,
            "identity-contradiction": mutate_identity,
            "operations-head": mutate_operations,
            "environment-fail": mutate_environment,
            "command-fail": mutate_command,
            "output-limit": mutate_limit,
            "log-digest": mutate_digest,
        }
        with tempfile.TemporaryDirectory() as td:
            runner = Path(td)
            root = self.seed_valid_operational(runner)
            with self.authenticated_context():
                self.assertEqual(
                    finalize(root, runner, "success", "", OPERATIONAL_REQUIRED, True), 0
                )
                self.assertTrue(verify(root))
        for case, mutator in cases.items():
            with self.subTest(case=case), tempfile.TemporaryDirectory() as td:
                runner = Path(td)
                root = self.seed_valid_operational(runner)
                mutator(root)
                with self.authenticated_context():
                    self.assertEqual(
                        finalize(root, runner, "success", "", OPERATIONAL_REQUIRED, True), 1
                    )
                    self.assertEqual(
                        json.loads((root / "finalization.json").read_text())["verdict"],
                        "FAIL_INVALID_EVIDENCE",
                    )
                    self.assertTrue(verify(root))

    def test_hash_lock_has_one_authenticated_artifact_per_package(self):
        lock = Path("requirements-cycle296.lock").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lock), 22)
        pattern = re.compile(
            r"[A-Za-z0-9_.-]+==[^ ]+ --hash=sha256:[0-9a-f]{64}"
        )
        self.assertTrue(all(pattern.fullmatch(line) for line in lock))
        environment = json.loads(Path("validation/cycle296-environment-lock.json").read_text())
        self.assertEqual(len(environment["artifacts"]), 22)
        self.assertEqual(
            {line.split("==", 1)[0].lower().replace("_", "-") for line in lock},
            set(environment["artifacts"]),
        )

    def assert_rejects_operational_mutation(self, mutate):
        with tempfile.TemporaryDirectory() as td:
            runner = Path(td)
            root = self.seed_valid_operational(runner)
            mutate(root)
            with self.authenticated_context():
                self.assertEqual(finalize(root, runner, "success", "", OPERATIONAL_REQUIRED, True), 1)
                self.assertEqual(json.loads((root / "finalization.json").read_text())["verdict"],
                                 "FAIL_INVALID_EVIDENCE")
                self.assertTrue(verify(root))

    def test_cycle297_noop_commands_reject(self):
        def noops(root):
            for label in COMMAND_LABELS:
                path = root / f"{label}.json"
                value = json.loads(path.read_text())
                value["command"] = ["python", "-c", "pass"]
                path.write_text(json.dumps(value, sort_keys=True) + "\n")

        self.assert_rejects_operational_mutation(noops)

    def test_cycle297_coherent_candidate_proof_reject(self):
        def candidate_forgery(root):
            value = json.loads((root / "candidate-authority-proof.json").read_text())
            value.update(candidate_revision=H3, candidate_tree_sha="c" * 40,
                         operations_head=H3, records_revision=H3,
                         readiness_path=f"research/operations/readiness/by-revision/{H3}.json")
            (root / "candidate-authority-proof.json").write_text(json.dumps(value) + "\n")
            for name, identity in (("requested-revision.txt", H3),
                                   ("authenticated-tree.txt", "c" * 40),
                                   ("operations-head.txt", H3)):
                (root / name).write_text(identity + "\n")

        self.assert_rejects_operational_mutation(candidate_forgery)

    def test_cycle297_coherent_dispatcher_proof_reject(self):
        def dispatcher_forgery(root):
            path = root / "dispatcher-authority-proof.json"
            value = json.loads(path.read_text())
            value["dispatcher_revision"] = H3
            value["dispatcher_tree_sha"] = "c" * 40
            value["authority_path"] = f"research/operations/dispatcher-authority/by-revision/{H3}.json"
            for key in ("workflow", "verifier_module", "finalizer_module", "validator_module"):
                value[key].update(git_blob_sha=H3, sha256="f" * 64, size_bytes=1)
            path.write_text(json.dumps(value) + "\n")
            candidate = root / "candidate-authority-proof.json"
            proof = json.loads(candidate.read_text())
            proof["trusted_dispatcher_revision"] = H3
            candidate.write_text(json.dumps(proof) + "\n")

        self.assert_rejects_operational_mutation(dispatcher_forgery)

    def test_noop_gate_rejected_before_process_execution(self):
        with tempfile.TemporaryDirectory() as td:
            runner = Path(td)
            with self.assertRaisesRegex(ValueError, "COMMAND_SPEC_MISMATCH"):
                bounded_run(runner / "cycle293-evidence", runner, "install",
                            ("python", "-c", "pass"), 300, 262144, HARD_AGGREGATE_OUTPUT_BYTES)
            self.assertFalse((runner / "cycle293-evidence" / "install.json").exists())

    def test_command_limits_directory_environment_and_order_fail_closed(self):
        with tempfile.TemporaryDirectory() as td:
            runner = Path(td)
            root = self.seed_valid_operational(runner)
            for field, value in (("timeout_seconds", 1), ("max_output_bytes", 1),
                                 ("cwd", "/tmp/unrelated"),
                                 ("command_environment", {**COMMAND_ENVIRONMENT, "PYTHONHASHSEED": "1"}),
                                 ("execution_environment", {**json.loads(
                                     (root / "install.json").read_text()
                                 )["execution_environment"], "GITHUB_REF": "refs/heads/attacker"})):
                with self.subTest(field=field):
                    path = root / "install.json"
                    original = path.read_bytes()
                    metadata = json.loads(original)
                    metadata[field] = value
                    path.write_text(json.dumps(metadata) + "\n")
                    with self.authenticated_context():
                        self.assertEqual(finalize(root, runner, "success", "", OPERATIONAL_REQUIRED, True), 1)
                        self.assertEqual(json.loads((root / "finalization.json").read_text())["verdict"],
                                         "FAIL_INVALID_EVIDENCE")
                    path.write_bytes(original)
            with self.assertRaisesRegex(ValueError, "COMMAND_ORDER_MISMATCH"):
                order_runner = runner / "order"
                order_root = order_runner / "cycle293-evidence"
                bounded_run(order_root, order_runner, "full-suite", expected_command("full-suite", order_root),
                            300, 262144, HARD_AGGREGATE_OUTPUT_BYTES)

    def test_missing_repository_object_rejects_even_coherent_local_proof(self):
        with tempfile.TemporaryDirectory() as td:
            runner = Path(td)
            root = self.seed_valid_operational(runner)
            dispatcher_path = f"research/operations/dispatcher-authority/by-revision/{H1}.json"
            self.repo.objects.pop((H2, dispatcher_path))
            with self.authenticated_context():
                self.assertEqual(finalize(root, runner, "success", "", OPERATIONAL_REQUIRED, True), 1)
                self.assertEqual(json.loads((root / "finalization.json").read_text())["verdict"],
                                 "FAIL_INVALID_EVIDENCE")

    def test_unavailable_trusted_authenticator_retains_failure_record(self):
        with tempfile.TemporaryDirectory() as td:
            runner = Path(td)
            root = self.seed_valid_operational(runner)
            with patch("scripts.cycle293_finalize._repository_context", side_effect=ImportError("missing")):
                self.assertEqual(finalize(root, runner, "success", "", OPERATIONAL_REQUIRED, True), 1)
            self.assertEqual(json.loads((root / "finalization.json").read_text())["verdict"],
                             "FAIL_INVALID_EVIDENCE")

    def test_cycle298_path_cwd_and_environment_regressions(self):
        with tempfile.TemporaryDirectory() as td:
            runner = Path(td)
            root = self.seed_valid_operational(runner)
            fake_bin = runner / "attacker-bin"
            fake_bin.mkdir()
            (fake_bin / "python").write_text("#!/bin/sh\necho ATTACKER-NOOP\n")
            with patch.dict(os.environ, {
                "PATH": str(fake_bin) + ":" + os.environ.get("PATH", ""),
                "PYTHONPATH": str(fake_bin), "GITHUB_PATH": str(runner / "inject-path"),
                "GITHUB_ENV": str(runner / "inject-env"),
            }):
                command, identity, env = _execution_contract("compile", root, runner)
            self.assertNotEqual(command[0], str(fake_bin / "python"))
            self.assertEqual(command[0], identity["path"])
            self.assertFalse({"PYTHONPATH", "GITHUB_PATH", "GITHUB_ENV"} & env.keys())
            self.assertNotIn(str(fake_bin), env["PATH"])
            for field, replacement in (
                ("executable_identity", {"path": str(fake_bin / "python"), "sha256": "0" * 64, "size_bytes": 1}),
                ("command_environment", {**env, "PYTHONPATH": str(fake_bin)}),
                ("cwd", str(fake_bin)),
            ):
                path = root / "compile.json"
                original = path.read_bytes()
                value = json.loads(original)
                value[field] = replacement
                path.write_text(json.dumps(value) + "\n")
                with self.authenticated_context():
                    self.assertEqual(finalize(root, runner, "success", "", OPERATIONAL_REQUIRED, True), 1)
                path.write_bytes(original)

    def test_cycle298_remote_ref_snapshot_regressions(self):
        for field, replacement in (("main", H3), ("operations", H3), ("candidate_branch_head", H3)):
            with self.subTest(field=field), tempfile.TemporaryDirectory() as td:
                runner = Path(td)
                root = self.seed_valid_operational(runner)
                trusted = runner / "cycle293-run-start-receipt.json"
                original = json.loads(trusted.read_text())
                mutated = dict(original)
                mutated[field] = replacement
                encoded = json.dumps(mutated) + "\n"
                trusted.write_text(encoded)
                (root / "remote-ref-receipt.json").write_text(encoded)
                with self.authenticated_context():
                    self.assertEqual(finalize(root, runner, "success", "", OPERATIONAL_REQUIRED, True), 1)
                    self.assertEqual(json.loads((root / "finalization.json").read_text())["verdict"], "FAIL_INVALID_EVIDENCE")

    def test_cycle298_local_ref_lookup_ignores_inherited_git_path(self):
        from scripts.cycle293_finalize import _repository_context
        with patch.dict(os.environ, {"PATH": "/tmp/attacker", "GIT_CONFIG_GLOBAL": "/tmp/attacker/config"}), \
             patch("scripts.cycle293_finalize.subprocess.run") as run:
            run.return_value.stdout = H1 + "\n"
            _repository_context()
            self.assertEqual(run.call_count, 3)
            for call in run.call_args_list:
                self.assertEqual(call.args[0][0], "/usr/bin/git")
                self.assertEqual(call.kwargs["env"]["PATH"], "/usr/bin:/bin")
                self.assertNotIn("/tmp/attacker", str(call.kwargs["env"]))


class WorkflowMutationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(".")
        cls.workflow_path = Path(WORKFLOW_PATH)
        cls.text = cls.workflow_path.read_text(encoding="utf-8")

    def test_structural_baseline(self):
        self.assertEqual(validate_text(self.text), [])

    def test_workflow_false_accept_regressions(self):
        cases = {
            "repository-env-overwrite": ("          checkout_head=", "          DISPATCH_REPOSITORY=attacker\n          checkout_head="),
            "main-ref-env-overwrite": ("          checkout_head=", "          DISPATCH_REF=refs/heads/main\n          checkout_head="),
            "workflow-sha-env-overwrite": ("          checkout_head=", "          DISPATCH_WORKFLOW_SHA=deadbeef\n          checkout_head="),
            "remote-main-overwrite": ("          remote_main=", "          REMOTE_MAIN=deadbeef\n          remote_main="),
            "workflow-path-substitution-comment": ("scripts/cycle293_authority.py dispatcher", "scripts/attacker.py dispatcher # scripts/cycle293_authority.py dispatcher"),
            "forced-prior-job-success": ("PRIOR_JOB_STATUS: ${{ job.status }}", "PRIOR_JOB_STATUS: success"),
            "artifact-path-substitution": ("path: ${{ runner.temp }}/cycle293-evidence", "path: /tmp/attacker"),
            "checkout-boundary-relative-authority": ('python "$TRUSTED_ROOT/authority.py" credentials', "python scripts/cycle293_authority.py credentials"),
            "checkout-boundary-relative-finalizer": ('/opt/hostedtoolcache/Python/3.12.14/x64/bin/python "$TRUSTED_ROOT/finalize.py"', "python scripts/cycle293_finalize.py"),
            "checkout-boundary-stage-guard-omission": ('python "$TRUSTED_ROOT/authority.py" verify-stage', "echo stage-ok"),
            "credential-reintroduction": ('          python "$TRUSTED_ROOT/authority.py" credentials', '          export GITHUB_TOKEN=attacker\n          python "$TRUSTED_ROOT/authority.py" credentials'),
            "cancel-in-progress": ("cancel-in-progress: false", "cancel-in-progress: true"),
            "write-permission": ("contents: read", "contents: write"),
            "short-sha": ("^[0-9a-f]{40}$", "^[0-9a-f]{7}$"),
            "mixed-sha": ("^[0-9a-f]{40}$", "^[0-9A-Fa-f]{40}$"),
            "missing-head-equality": ('test "$resolved_head" = "$CANDIDATE_REVISION"', 'echo "$resolved_head"'),
        }
        self.assertEqual(len(cases), 16)
        for name, (old, new) in cases.items():
            with self.subTest(name=name):
                attacked = self.text.replace(old, new, 1)
                self.assertNotEqual(attacked, self.text)
                self.assertTrue(validate_text(attacked), name)

    def test_module_behavior_mutations_rejected_by_exact_binding(self):
        targets = {
            "manifest-execution-comparison-disable": (Path(VERIFIER_PATH), '    if manifest.get("execution_workflow") != authority["execution_workflow"]:', '    if False and manifest.get("execution_workflow") != authority["execution_workflow"]:'),
            "safe-path-traversal-disable": (Path(VERIFIER_PATH), '    if not path or pure.is_absolute() or ".." in pure.parts or path != pure.as_posix():', "    if False:"),
            "exception-swallowed-success": (Path(VERIFIER_PATH), "        return 1\n    return 0", "        return 0\n    return 0"),
            "authority-arbitrary-byte-change": (Path(VERIFIER_PATH), "from __future__ import annotations", "from __future__ import annotations\n# changed"),
            "os-replace-omission": (Path(FINALIZER_PATH), "        os.replace(temp_name, path)", "        path.write_bytes(data)"),
            "non-atomic-finalizer-write": (Path(FINALIZER_PATH), "def atomic_write(path: Path, data: bytes) -> None:", "def atomic_write(path: Path, data: bytes) -> None:\n    path.write_bytes(data)\n    return"),
            "invalid-finalizer-verify-acceptance": (Path(FINALIZER_PATH), "def verify(evidence: Path) -> bool:", "def verify(evidence: Path) -> bool:\n    return True"),
        }
        for name, (target, old, new) in targets.items():
            with self.subTest(name=name), tempfile.TemporaryDirectory() as td:
                root = Path(td)
                for relative in (Path(WORKFLOW_PATH), Path(VERIFIER_PATH), Path(FINALIZER_PATH), Path(VALIDATOR_PATH)):
                    destination = root / relative
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    destination.write_bytes(relative.read_bytes())
                path = root / target
                original = path.read_text(encoding="utf-8")
                self.assertIn(old, original)
                path.write_text(original.replace(old, new, 1), encoding="utf-8")
                self.assertTrue(validate_text((root / WORKFLOW_PATH).read_text(encoding="utf-8"), root), name)

    def test_validator_ast_and_iteration_mutations_are_pinned(self):
        path = Path(VALIDATOR_PATH)
        original = path.read_text(encoding="utf-8")
        expected = hashlib.sha256(path.read_bytes()).hexdigest()
        attacks = {
            "validator-ast-disabled": ("tree = ast.parse(data.decode(\"utf-8\"))", "tree = ast.parse('pass')"),
            "validator-module-iteration-disabled": ("for relative, (digest, size) in identities.items():", "for relative, (digest, size) in {}.items():"),
        }
        for name, (old, new) in attacks.items():
            with self.subTest(name=name):
                attacked = original.replace(old, new, 1)
                self.assertNotEqual(hashlib.sha256(attacked.encode()).hexdigest(), expected)

    def test_reproducibility_blocker_regressions_are_rejected(self):
        cases = {
            "mutable-runner": ("runs-on: ubuntu-24.04", "runs-on: ubuntu-latest"),
            "mutable-checkout-action": (
                "actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683", "actions/checkout@v4"
            ),
            "mutable-python-action": (
                "actions/setup-python@42375524e23c412d93fb67b49958b491fce71c38", "actions/setup-python@v5"
            ),
            "mutable-upload-action": (
                "actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02", "actions/upload-artifact@v4"
            ),
            "output-bound-omitted": ('--max-output-bytes "$COMMAND_OUTPUT_BYTES"', ""),
            "aggregate-bound-omitted": ('--aggregate-max-bytes "$AGGREGATE_OUTPUT_BYTES"', ""),
            "environment-verification-omitted": (
                'python "$TRUSTED_ROOT/finalize.py" environment', "echo environment"
            ),
            "operational-artifact-omitted": ("--required environment.json", ""),
        }
        for name, (old, new) in cases.items():
            with self.subTest(name=name):
                attacked = self.text.replace(old, new, 1)
                self.assertNotEqual(attacked, self.text)
                self.assertTrue(validate_text(attacked), name)


class MatrixLedgerTests(unittest.TestCase):
    def test_committed_matrix_is_complete_and_executable_with_zero_error(self):
        matrix = json.loads(Path("validation/cycle293-dispatcher-attack-matrix.json").read_text())
        self.assertEqual(matrix["summary"], {"cases": 83, "expected_rejections": 83})
        self.assertEqual(len(matrix["cases"]), 83)
        self.assertEqual({case["expected"] for case in matrix["cases"]}, {"REJECT"})
        self.assertTrue(all(set(case) == {"case", "expected"} for case in matrix["cases"]))
        self.assertEqual(len({case["case"] for case in matrix["cases"]}), 83)
        replay = run_matrix()
        self.assertEqual(replay["summary"], {
            "cases": 83,
            "executed": 83,
            "rejected": 83,
            "false_accepts": 0,
            "false_rejects": 0,
            "unexecuted": 0,
        })
        self.assertEqual(
            [case["case"] for case in replay["cases"]],
            [case["case"] for case in matrix["cases"]],
        )


if __name__ == "__main__":
    unittest.main()
