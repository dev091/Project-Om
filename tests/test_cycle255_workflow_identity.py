"""Cycle 256 exact execution-workflow identity regressions."""
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace
import json
import subprocess
import tempfile
import unittest

from src.council.repository_trust import AuthenticatedFile, load_repository_authority
from tests.repository_authority_fixture import (
    FIXTURE_WORKFLOW_PATH, committed_file_identity,
    complete_authority_manifest, write_exact_execution_workflow,
)
from src.council.workbench import (
    _MANDATORY_OPERATIONS_SOURCE_FILES,
    _validate_execution_workflow_identity,
    _validate_operations_required_files,
    build_operations_source_authority_record,
    validate_operations_source_authority_publication,
)


class ExecutionWorkflowIdentityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.repository_root = Path(__file__).resolve().parents[1]
        revision = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=cls.repository_root, text=True
        ).strip()
        raw = subprocess.check_output(
            ["git", "show", f"{revision}:research/operations/evaluation-authority.json"],
            cwd=cls.repository_root,
        )
        manifest = json.loads(raw)
        cls.manifest_workflow = manifest["execution_workflow"]
        cls.path = cls.manifest_workflow["path"]

    def setUp(self):
        self.identity = {
            "path": self.path,
            "git_blob_sha": "1" * 40,
            "sha256": "2" * 64,
            "size_bytes": 123,
        }
        self.authority = SimpleNamespace(
            execution_workflow=AuthenticatedFile(
                self.path, "1" * 40, "2" * 64, 123
            )
        )
        self.required = {self.path: dict(self.identity)}

    def test_fixture_helper_binds_complete_exact_workflow(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "policy.json").write_text(json.dumps({"replay_tolerance": 1e-12}))
            (root / "source.py").write_text("VALUE = 1\n")
            workflow_path = write_exact_execution_workflow(root)
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            subprocess.run(["git", "config", "user.email", "test@example.invalid"], cwd=root, check=True)
            subprocess.run(["git", "config", "user.name", "Test"], cwd=root, check=True)
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            subprocess.run(["git", "commit", "-qm", "sources"], cwd=root, check=True)
            files = [
                committed_file_identity(root, "policy.json"),
                committed_file_identity(root, "source.py"),
                committed_file_identity(root, workflow_path),
            ]
            manifest = complete_authority_manifest(
                root, authority_id="helper-authority", files=files,
                policy_path="policy.json",
                policy_sha256=sha256((root / "policy.json").read_bytes()).hexdigest(),
                candidate_specs={},
                required_artifacts=["report.json", "checkpoint.json", "receipts", "logs"],
            )
            self.assertEqual(manifest["execution_workflow"]["path"], FIXTURE_WORKFLOW_PATH)
            self.assertIn(manifest["execution_workflow"], manifest["files"])
            (root / "authority.json").write_text(json.dumps(manifest, sort_keys=True))
            subprocess.run(["git", "add", "authority.json"], cwd=root, check=True)
            subprocess.run(["git", "commit", "-qm", "authority"], cwd=root, check=True)
            authority = load_repository_authority(root, manifest_path="authority.json")
            self.assertEqual(authority.execution_workflow.path, FIXTURE_WORKFLOW_PATH)

    def test_exact_manifest_operations_required_file_agreement_passes(self):
        self.assertEqual(
            _validate_execution_workflow_identity(
                self.authority, dict(self.identity), dict(self.required)
            ),
            self.identity,
        )

    def test_absent_or_omitted_execution_workflow_rejects(self):
        with self.assertRaises(ValueError):
            _validate_execution_workflow_identity(self.authority, None, self.required)
        with self.assertRaises(ValueError):
            _validate_execution_workflow_identity(self.authority, self.identity, {})

    def test_substitution_and_manifest_operations_disagreement_reject(self):
        variants = []
        for key, value in (
            ("path", ".github/workflows/another.yml"),
            ("git_blob_sha", "3" * 40),
            ("sha256", "4" * 64),
            ("size_bytes", 124),
        ):
            trial = dict(self.identity); trial[key] = value; variants.append(trial)
        for index, trial in enumerate(variants):
            with self.subTest(index=index), self.assertRaises(ValueError):
                _validate_execution_workflow_identity(
                    self.authority, trial, self.required
                )

    def test_generic_latest_noncanonical_and_control_paths_reject(self):
        paths = (
            ".github/workflows/latest.yml",
            ".github/workflows/generic.yaml",
            ".github/workflows/workflow.yml",
            ".github/workflows/../workflows/exact.yml",
            ".github/workflows/nested/exact.yml",
            ".github\\workflows\\exact.yml",
            ".github/workflows/exact.json",
            ".github/workflows/exact\u202eyml",
        )
        for path in paths:
            trial = dict(self.identity); trial["path"] = path
            with self.subTest(path=repr(path)), self.assertRaises(ValueError):
                _validate_execution_workflow_identity(
                    self.authority, trial, self.required
                )

    def test_required_file_identity_substitution_rejects(self):
        for key, value in (
            ("git_blob_sha", "3" * 40),
            ("sha256", "4" * 64),
            ("size_bytes", 124),
        ):
            required = json.loads(json.dumps(self.required))
            required[self.path][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                _validate_execution_workflow_identity(
                    self.authority, self.identity, required
                )

    def test_operations_record_must_include_manifest_identity(self):
        complete = set(_MANDATORY_OPERATIONS_SOURCE_FILES)
        _validate_operations_required_files(complete)
        for omitted in sorted(complete):
            trial = complete - {omitted}
            with self.subTest(omitted=omitted), self.assertRaises(ValueError):
                _validate_operations_required_files(trial)

    def test_publisher_binds_manifest_pointer_self_and_all_manifest_files(self):
        authority = load_repository_authority(
            self.repository_root,
            revision=subprocess.check_output(
                ["git", "rev-parse", "HEAD"],
                cwd=self.repository_root, text=True,
            ).strip(),
        )
        record = build_operations_source_authority_record(authority)
        self.assertEqual(
            "research/operations/evaluation-authority.json",
            record["manifest"]["path"],
        )
        required = {item["path"]: item for item in record["required_files"]}
        self.assertEqual(record["manifest"], required[record["manifest"]["path"]])
        self.assertEqual(
            set(authority.files) | {authority.manifest_path},
            set(required),
        )

    def test_publisher_rejects_missing_manifest_path_and_manifest_self_entry(self):
        authority = load_repository_authority(
            self.repository_root,
            revision=subprocess.check_output(
                ["git", "rev-parse", "HEAD"],
                cwd=self.repository_root, text=True,
            ).strip(),
        )
        record = build_operations_source_authority_record(authority)
        missing_path = json.loads(json.dumps(record))
        missing_path["manifest"].pop("path")
        with self.assertRaisesRegex(ValueError, "manifest pointer"):
            validate_operations_source_authority_publication(missing_path, authority)
        missing_self = json.loads(json.dumps(record))
        missing_self["required_files"] = [
            item for item in missing_self["required_files"]
            if item["path"] != authority.manifest_path
        ]
        with self.assertRaisesRegex(ValueError, "manifest self identity"):
            validate_operations_source_authority_publication(missing_self, authority)

    def test_repository_manifest_binds_exact_current_workflow_bytes(self):
        root = Path(__file__).resolve().parents[1]
        revision = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=root, text=True
        ).strip()
        authority = load_repository_authority(root, revision=revision)
        workflow = authority.execution_workflow
        manifest_raw = subprocess.check_output(
            ["git", "show", f"{revision}:research/operations/evaluation-authority.json"],
            cwd=root,
        )
        manifest = json.loads(manifest_raw)
        self.assertEqual(workflow.path, manifest["execution_workflow"]["path"])
        self.assertEqual(manifest["execution_workflow"], self.manifest_workflow)
        self.assertIn(manifest["execution_workflow"], manifest["files"])
        committed = subprocess.check_output(
            ["git", "show", f"{revision}:{workflow.path}"], cwd=root
        )
        blob = subprocess.check_output(
            ["git", "rev-parse", f"{revision}:{workflow.path}"],
            cwd=root, text=True,
        ).strip()
        self.assertEqual(blob, workflow.git_blob_sha)
        self.assertEqual(len(committed), workflow.size_bytes)
        self.assertEqual(sha256(committed).hexdigest(), workflow.sha256)
        self.assertEqual((root / workflow.path).read_bytes(), committed)


if __name__ == "__main__":
    unittest.main()
