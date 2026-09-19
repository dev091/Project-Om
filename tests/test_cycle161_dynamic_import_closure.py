import json
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from src.council.execution_authority import (
    authenticate_execution_files,
    load_execution_authority,
)


def _commit(root: Path, message: str) -> str:
    subprocess.run(["git", "add", "."], cwd=root, check=True)
    subprocess.run(["git", "commit", "-qm", message], cwd=root, check=True)
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()


def _identity(root: Path, path: str) -> dict:
    data = (root / path).read_bytes()
    blob = subprocess.check_output(
        ["git", "rev-parse", f"HEAD:{path}"], cwd=root, text=True
    ).strip()
    return {
        "path": path,
        "git_blob_sha": blob,
        "sha256": sha256(data).hexdigest(),
        "size_bytes": len(data),
    }


class DynamicImportClosureRecoveryTests(unittest.TestCase):
    ROOTS = (
        "examples/isolated_candidate_worker.py",
        "examples/run_institutional_evaluation.py",
    )

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for directory in ("examples", "research/operations"):
            (self.root / directory).mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run(
            ["git", "config", "user.email", "test@example.invalid"],
            cwd=self.root,
            check=True,
        )
        subprocess.run(
            ["git", "config", "user.name", "Test"], cwd=self.root, check=True
        )
        (self.root / "examples/run_institutional_evaluation.py").write_text(
            "VALUE = 1\n"
        )
        (self.root / "examples/helper.py").write_text("value = 'ORIGINAL'\n")

    def _write_authority(self, worker_source: str, paths=ROOTS) -> str:
        (self.root / "examples/isolated_candidate_worker.py").write_text(
            worker_source
        )
        _commit(self.root, "execution sources")
        rows = [_identity(self.root, path) for path in sorted(paths)]
        manifest = {
            "schema_version": "4.0",
            "repository": "dev091/Project-Om",
            "execution_files": rows,
        }
        authority_path = (
            self.root / "research/operations/execution-source-authority.json"
        )
        authority_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
        return _commit(self.root, "execution authority")

    def _assert_rejected_without_marker(self, worker_source: str) -> None:
        revision = self._write_authority(worker_source)
        output = b""
        with self.assertRaisesRegex(ValueError, "dynamic imports are not allowed"):
            authority = load_execution_authority(self.root, revision=revision)
            authenticate_execution_files(authority)
            completed = subprocess.run(
                [sys.executable, "-m", "examples.isolated_candidate_worker"],
                cwd=self.root,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )
            output = completed.stdout
        self.assertEqual(output, b"")
        self.assertNotIn(b"TAMPERED_UNLISTED_HELPER", output)

    def test_from_import_alias_is_rejected_before_authority_mint(self):
        self._assert_rejected_without_marker(
            "from importlib import import_module as load\n"
            "print(load('examples.helper').value)\n"
        )

    def test_importlib_module_alias_is_rejected_before_authority_mint(self):
        self._assert_rejected_without_marker(
            "import importlib as il\n"
            "print(il.import_module('examples.helper').value)\n"
        )

    def test_assignment_alias_from_attribute_is_rejected(self):
        self._assert_rejected_without_marker(
            "import importlib as il\n"
            "load = il.import_module\n"
            "print(load('examples.helper').value)\n"
        )

    def test_builtins_import_alias_is_rejected(self):
        self._assert_rejected_without_marker(
            "from builtins import __import__ as load\n"
            "print(load('examples.helper', fromlist=['value']).value)\n"
        )

    def test_computed_getattr_dispatch_is_rejected(self):
        self._assert_rejected_without_marker(
            "import importlib as il\n"
            "load = getattr(il, 'import_' + 'module')\n"
            "print(load('examples.helper').value)\n"
        )

    def test_builtin_namespace_getattr_dispatch_is_rejected(self):
        self._assert_rejected_without_marker(
            "load = getattr(__builtins__, ''.join(('__im', 'port__')))\n"
            "print(load('examples.helper', fromlist=['value']).value)\n"
        )

    def test_uncertain_rebinding_of_import_alias_is_rejected(self):
        self._assert_rejected_without_marker(
            "from importlib import import_module as load\n"
            "load = lambda name: None\n"
            "print('unreachable')\n"
        )

    def test_static_import_closure_and_positive_execution_are_preserved(self):
        source = "from examples.helper import value\nprint(value)\n"
        revision = self._write_authority(source, (*self.ROOTS, "examples/helper.py"))
        authority = load_execution_authority(self.root, revision=revision)
        checked = authenticate_execution_files(authority)
        self.assertEqual(
            {row["path"] for row in checked}, {*self.ROOTS, "examples/helper.py"}
        )
        completed = subprocess.run(
            [sys.executable, "-m", "examples.isolated_candidate_worker"],
            cwd=self.root,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=True,
        )
        self.assertEqual(completed.stdout, "ORIGINAL\n")
        self.assertEqual(completed.stderr, "")


if __name__ == "__main__":
    unittest.main()
