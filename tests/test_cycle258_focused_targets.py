from __future__ import annotations

from hashlib import sha256
from pathlib import Path
import json
import subprocess
import tempfile
import unittest

from src.council.focused_targets import extract_focused_targets, verify_focused_targets
from src.council.workbench import canonical_operations_record_bytes, verify_operations_record_readback


class FocusedTargetAgreementTests(unittest.TestCase):
    def test_one_serializer_emits_sorted_compact_json_and_one_newline(self):
        value = {"z": 1, "a": "é"}
        encoded = canonical_operations_record_bytes(value)
        self.assertEqual(encoded, b'{"a":"\\u00e9","z":1}\n')
        self.assertEqual(verify_operations_record_readback(encoded, encoded), value)

    def test_nested_key_order_uses_the_same_recursive_canonical_serializer(self):
        value = {
            "z": {"tail": 2, "head": {"omega": 4, "alpha": 3}},
            "a": [{"y": 2, "x": 1}],
        }
        encoded = canonical_operations_record_bytes(value)
        self.assertEqual(
            encoded,
            b'{"a":[{"x":1,"y":2}],"z":{"head":{"alpha":3,"omega":4},"tail":2}}\n',
        )
        self.assertEqual(verify_operations_record_readback(encoded, encoded), value)
        noncanonical = b'{"a":[{"x":1,"y":2}],"z":{"tail":2,"head":{"alpha":3,"omega":4}}}\n'
        with self.assertRaises(ValueError):
            verify_operations_record_readback(encoded, noncanonical)

    def test_missing_extra_whitespace_order_encoding_and_substitution_reject(self):
        expected = canonical_operations_record_bytes({"a": 1, "z": 2})
        attacks = (
            expected[:-1],
            expected + b"\n",
            b'{ "a":1,"z":2}\n',
            b'{"z":2,"a":1}\n',
            b"\\xef\\xbb\\xbf" + expected,
            expected.decode("utf-8").encode("utf-16"),
            b'{"a":1,"z":3}\n',
        )
        for actual in attacks:
            with self.subTest(actual=actual), self.assertRaises(ValueError):
                verify_operations_record_readback(expected, actual)

    def test_non_object_and_text_readback_reject(self):
        with self.assertRaises(ValueError):
            canonical_operations_record_bytes(["not", "a", "record"])
        with self.assertRaises(TypeError):
            verify_operations_record_readback(b'{}\n', "{}\n")


    def _repository(self, target: str) -> Path:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        workflow_path = ".github/workflows/exact-focused.yml"
        workflow = (
            "name: exact\non: workflow_dispatch\n"
            "# FOCUSED_TARGETS_BEGIN\ncases=(\n"
            f"  {target}\n)\n# FOCUSED_TARGETS_END\n"
        ).encode()
        (root / workflow_path).parent.mkdir(parents=True)
        (root / workflow_path).write_bytes(workflow)
        (root / "tests").mkdir()
        (root / "tests/__init__.py").write_text("")
        (root / "tests/test_exact.py").write_text(
            "import unittest\nclass ExactTests(unittest.TestCase):\n"
            "    def test_ok(self): pass\n"
        )
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)
        subprocess.run(["git", "config", "user.email", "test@example.invalid"], cwd=root, check=True)
        subprocess.run(["git", "config", "user.name", "Test"], cwd=root, check=True)
        subprocess.run(["git", "add", "."], cwd=root, check=True)
        subprocess.run(["git", "commit", "-qm", "sources"], cwd=root, check=True)
        blob = subprocess.check_output(
            ["git", "rev-parse", f"HEAD:{workflow_path}"], cwd=root, text=True
        ).strip()
        identity = {
            "path": workflow_path, "git_blob_sha": blob,
            "sha256": sha256(workflow).hexdigest(), "size_bytes": len(workflow),
        }
        manifest = {
            "execution_workflow": identity,
            "files": [identity],
        }
        target_path = root / "research/operations/evaluation-authority.json"
        target_path.parent.mkdir(parents=True)
        target_path.write_text(json.dumps(manifest))
        subprocess.run(["git", "add", "."], cwd=root, check=True)
        subprocess.run(["git", "commit", "-qm", "manifest"], cwd=root, check=True)
        return root

    def test_exact_repository_module_class_and_method_resolve(self):
        root = self._repository("tests.test_exact.ExactTests.test_ok")
        receipt = verify_focused_targets(root)
        self.assertEqual(len(receipt["targets"]), 1)
        self.assertEqual(receipt["targets"][0]["path"], "tests/test_exact.py")
        self.assertFalse(receipt["generic_discovery_used"])

    def test_absent_module_rejects(self):
        root = self._repository("tests.test_absent.ExactTests.test_ok")
        with self.assertRaises(ValueError):
            verify_focused_targets(root)

    def test_wrong_class_or_method_rejects(self):
        for target in (
            "tests.test_exact.MissingTests.test_ok",
            "tests.test_exact.ExactTests.test_missing",
        ):
            with self.subTest(target=target):
                with self.assertRaises((AttributeError, ValueError)):
                    verify_focused_targets(self._repository(target))

    def test_substituted_workflow_path_blob_or_bytes_rejects(self):
        for field, value in (
            ("path", ".github/workflows/other.yml"),
            ("git_blob_sha", "f" * 40),
            ("sha256", "f" * 64),
        ):
            root = self._repository("tests.test_exact.ExactTests")
            path = root / "research/operations/evaluation-authority.json"
            manifest = json.loads(path.read_text())
            manifest["execution_workflow"][field] = value
            path.write_text(json.dumps(manifest))
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            subprocess.run(["git", "commit", "-qm", "attack"], cwd=root, check=True)
            with self.subTest(field=field), self.assertRaises((ValueError, subprocess.CalledProcessError)):
                verify_focused_targets(root)

    def test_generic_discovery_and_noncanonical_targets_reject(self):
        for line in (
            "python -m unittest discover",
            "tests.test_exact.*",
            "tests.test_exact.ExactTests.test_ok\\u202e",
        ):
            with self.subTest(line=line), self.assertRaises(ValueError):
                extract_focused_targets((
                    "# FOCUSED_TARGETS_BEGIN\ncases=(\n  " + line
                    + "\n)\n# FOCUSED_TARGETS_END\n"
                ).encode())


if __name__ == "__main__":
    unittest.main()
