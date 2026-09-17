import importlib.util
import json
from dataclasses import asdict
from functools import partial
from hashlib import sha256
from pathlib import Path
import subprocess
import tempfile
import unittest

from src.council.execution_authority import (
    authenticate_execution_files, load_execution_authority,
)
from src.council.repository_trust import load_repository_authority
from src.council.self_improvement import Candidate, NumericalCase, digest, run_cycle


def _commit(root: Path, message: str) -> str:
    subprocess.run(["git", "add", "."], cwd=root, check=True)
    subprocess.run(["git", "commit", "-qm", message], cwd=root, check=True)
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()


def _identity(root: Path, path: str) -> dict:
    data = (root / path).read_bytes()
    blob = subprocess.check_output(
        ["git", "rev-parse", f"HEAD:{path}"], cwd=root, text=True
    ).strip()
    return {"path": path, "git_blob_sha": blob,
            "sha256": sha256(data).hexdigest(), "size_bytes": len(data)}


class CallableStateRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run(["git", "config", "user.email", "test@example.invalid"], cwd=self.root, check=True)
        subprocess.run(["git", "config", "user.name", "Test"], cwd=self.root, check=True)
        (self.root / "policy.json").write_text(json.dumps({"replay_tolerance": 0.0}))
        (self.root / "candidate_mod.py").write_text(
            "calls = []\n"
            "def predict(x, *, offset):\n"
            "    calls.append((x, offset))\n"
            "    return x + offset\n"
        )
        _commit(self.root, "sources")
        config = {"offset": 1.0}; dependencies = {"python": ">=3.12"}
        source = _identity(self.root, "candidate_mod.py")
        policy = _identity(self.root, "policy.json")
        manifest = {
            "schema_version": "1.0", "authority_id": "callable-state-test",
            "files": [source, policy], "policy_path": "policy.json",
            "policy_sha256": policy["sha256"],
            "candidate_specs": {
                name: {"version": name, "source_path": "candidate_mod.py",
                       "callable_qualname": "predict", "config_sha256": digest(config),
                       "dependencies_sha256": digest(dependencies)}
                for name in ("baseline", "candidate")
            },
            "required_artifacts": ["report.json", "checkpoint.json", "receipts", "logs"],
            "public_fixture_development_only": True,
        }
        (self.root / "authority.json").write_text(json.dumps(manifest, sort_keys=True))
        _commit(self.root, "authority")
        spec = importlib.util.spec_from_file_location("cycle160_candidate", self.root / "candidate_mod.py")
        self.module = importlib.util.module_from_spec(spec); spec.loader.exec_module(self.module)
        self.authority = load_repository_authority(self.root, manifest_path="authority.json")
        self.config, self.dependencies = config, dependencies

    def bind(self, candidate_id: str, callback) -> Candidate:
        return self.authority.bind_candidate(
            candidate_id, callback, config=self.config,
            dependencies=self.dependencies, candidate_type=Candidate,
        )

    def test_mutated_partial_rejected_before_candidate_callback(self):
        baseline_partial = partial(self.module.predict, offset=1.0)
        candidate_partial = partial(self.module.predict, offset=1.0)
        baseline = self.bind("baseline", baseline_partial)
        candidate = self.bind("candidate", candidate_partial)
        self.assertTrue(candidate.repository_authenticated)
        candidate_partial.keywords["offset"] = 0.0
        self.assertFalse(candidate.repository_authenticated)
        development = [NumericalCase("d", (1.0,), 1.0)]
        validation = [NumericalCase(f"v{i}", (float(i + 2),), float(i + 2)) for i in range(30)]
        with self.assertRaisesRegex(ValueError, "callable/configuration changed"):
            run_cycle(baseline, [candidate], development, validation,
                      source_revision=self.authority.source_revision,
                      previously_used_validation_digests=())
        self.assertNotIn((1.0, 0.0), self.module.calls)


class TransitiveExecutionClosureTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for directory in ("examples", "research/operations"):
            (self.root / directory).mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run(["git", "config", "user.email", "test@example.invalid"], cwd=self.root, check=True)
        subprocess.run(["git", "config", "user.name", "Test"], cwd=self.root, check=True)
        (self.root / "examples/isolated_candidate_worker.py").write_text(
            "from examples.helper import value\nprint(value)\n"
        )
        (self.root / "examples/run_institutional_evaluation.py").write_text("VALUE = 1\n")
        (self.root / "examples/helper.py").write_text("value = 'ORIGINAL'\n")
        _commit(self.root, "execution sources")

    def write_manifest(self, paths: list[str]) -> str:
        rows = [_identity(self.root, path) for path in sorted(paths)]
        manifest = {"schema_version": "4.0", "repository": "dev091/Project-Om",
                    "execution_files": rows}
        path = self.root / "research/operations/execution-source-authority.json"
        path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
        return _commit(self.root, "authority")

    def test_unlisted_import_is_rejected_and_listed_mutation_fails_reauthentication(self):
        roots = ["examples/isolated_candidate_worker.py",
                 "examples/run_institutional_evaluation.py"]
        rejected_revision = self.write_manifest(roots)
        with self.assertRaisesRegex(ValueError, "does not bind transitive closure"):
            load_execution_authority(self.root, revision=rejected_revision)
        accepted_revision = self.write_manifest([*roots, "examples/helper.py"])
        authority = load_execution_authority(self.root, revision=accepted_revision)
        (self.root / "examples/helper.py").write_text("value = 'TAMPERED'\n")
        with self.assertRaisesRegex(ValueError, "execution source identity mismatch"):
            authenticate_execution_files(authority)


if __name__ == "__main__":
    unittest.main()
