import importlib.util
import json
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
import subprocess
import tempfile
import unittest

from src.council.repository_trust import load_repository_authority
from src.council.self_improvement import Candidate, digest
from tests.repository_authority_fixture import (
    complete_authority_manifest, write_exact_execution_workflow,
)


class RepositoryAuthorityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "candidate_mod.py").write_text("def predict(x):\n    return x\n")
        (self.root / "policy.json").write_text(json.dumps({"replay_tolerance": 1e-12}))
        workflow_path = write_exact_execution_workflow(self.root)
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run(["git", "config", "user.email", "test@example.invalid"], cwd=self.root, check=True)
        subprocess.run(["git", "config", "user.name", "Test"], cwd=self.root, check=True)
        subprocess.run(["git", "add", "."], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "sources"], cwd=self.root, check=True)
        files = []
        for name in ("candidate_mod.py", "policy.json", workflow_path):
            data = (self.root / name).read_bytes()
            blob = subprocess.check_output(
                ["git", "rev-parse", f"HEAD:{name}"], cwd=self.root, text=True
            ).strip()
            files.append({"path": name, "git_blob_sha": blob,
                          "sha256": sha256(data).hexdigest(), "size_bytes": len(data)})
        config = {"mode": "identity"}
        dependencies = {"python": ">=3.12"}
        manifest = complete_authority_manifest(
            self.root, authority_id="fixture-authority", files=files,
            policy_path="policy.json",
            policy_sha256=sha256((self.root / "policy.json").read_bytes()).hexdigest(),
            candidate_specs={"identity": {
                "version": "identity-v1", "source_path": "candidate_mod.py",
                "callable_qualname": "predict", "config_sha256": digest(config),
                "dependencies_sha256": digest(dependencies),
            }},
            required_artifacts=["report.json", "checkpoint.json", "receipts", "logs"],
        )
        (self.root / "authority.json").write_text(json.dumps(manifest, sort_keys=True))
        subprocess.run(["git", "add", "authority.json"], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "authority"], cwd=self.root, check=True)
        spec = importlib.util.spec_from_file_location("candidate_mod", self.root / "candidate_mod.py")
        self.module = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(self.module)
        self.config, self.dependencies = config, dependencies

    def test_exact_git_revision_mints_bound_candidate(self):
        authority = load_repository_authority(self.root, manifest_path="authority.json")
        candidate = authority.bind_candidate(
            "identity", self.module.predict, config=self.config,
            dependencies=self.dependencies, candidate_type=Candidate,
        )
        self.assertTrue(candidate.repository_authenticated)
        self.assertEqual(candidate.repository_revision, authority.source_revision)

    def test_fake_revision_and_caller_flags_cannot_mint_authority(self):
        with self.assertRaises(subprocess.CalledProcessError):
            load_repository_authority(self.root, manifest_path="authority.json", revision="f" * 40)
        forged = Candidate("forged", "0" * 64, self.module.predict,
                           authority_id="caller-says-authenticated",
                           repository_revision="f" * 40, identity_sha256="1" * 64,
                           source_path="candidate_mod.py", callable_qualname="predict",
                           config_sha256="2" * 64, dependencies_sha256="3" * 64)
        self.assertFalse(forged.repository_authenticated)

    def test_loader_proof_is_bound_to_complete_candidate(self):
        authority = load_repository_authority(self.root, manifest_path="authority.json")
        candidate = authority.bind_candidate(
            "identity", self.module.predict, config=self.config,
            dependencies=self.dependencies, candidate_type=Candidate,
        )
        self.assertTrue(candidate.repository_authenticated)
        self.assertFalse(replace(candidate, version="copied-proof").repository_authenticated)
        self.assertFalse(replace(candidate, predict=lambda x: x).repository_authenticated)

    def test_changed_source_bytes_fail_reauthentication(self):
        (self.root / "candidate_mod.py").write_text("def predict(x):\n    return x + 1\n")
        with self.assertRaises(ValueError):
            load_repository_authority(self.root, manifest_path="authority.json")

    def test_config_and_callable_identity_mismatch_fail_closed(self):
        authority = load_repository_authority(self.root, manifest_path="authority.json")
        with self.assertRaises(ValueError):
            authority.bind_candidate("identity", self.module.predict, config={"mode": "other"},
                                     dependencies=self.dependencies, candidate_type=Candidate)
        with self.assertRaises(ValueError):
            authority.bind_candidate("identity", lambda x: x, config=self.config,
                                     dependencies=self.dependencies, candidate_type=Candidate)

    def test_policy_tolerance_cannot_exceed_bound(self):
        (self.root / "policy.json").write_text(json.dumps({"replay_tolerance": 1.0}))
        subprocess.run(["git", "add", "policy.json"], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "weak policy"], cwd=self.root, check=True)
        with self.assertRaises(ValueError):
            load_repository_authority(self.root, manifest_path="authority.json")


if __name__ == "__main__":
    unittest.main()
