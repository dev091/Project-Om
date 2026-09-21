from __future__ import annotations

from pathlib import Path
import subprocess
import tempfile
import unittest
import json

from src.council.self_improvement import canonical
from src.council.operations_receipt import RECEIPT_PATH
from src.council.protected_evaluation import (
    EXPECTED_ORIGIN, OPERATIONS_BRANCH, _authenticated_remote_head, _canonical_origin,
)


class OperationsReceiptBoundaryTests(unittest.TestCase):
    def _repo(self) -> tuple[tempfile.TemporaryDirectory, Path]:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)
        subprocess.run(["git", "config", "user.email", "test@example.invalid"], cwd=root, check=True)
        subprocess.run(["git", "config", "user.name", "Test"], cwd=root, check=True)
        (root / "seed").write_text("seed\n")
        subprocess.run(["git", "add", "seed"], cwd=root, check=True)
        subprocess.run(["git", "commit", "-qm", "seed"], cwd=root, check=True)
        return temporary, root

    def test_canonical_origin_accepts_only_exact_project_repository(self):
        self.assertEqual(EXPECTED_ORIGIN, _canonical_origin("https://github.com/dev091/Project-Om.git"))
        self.assertEqual(EXPECTED_ORIGIN, _canonical_origin("git@github.com:dev091/Project-Om.git"))
        for value in (
            "https://github.com/dev091/Other.git",
            "https://evil.example/dev091/Project-Om.git",
            "https://github.com/dev091/Project-Om.git/extra",
            "file:///tmp/Project-Om.git",
            "",
        ):
            with self.subTest(value=value), self.assertRaises(ValueError):
                _canonical_origin(value)

    def test_no_remote_synthetic_repository_rejects_before_authority_load(self):
        _, root = self._repo()
        with self.assertRaisesRegex(ValueError, "exactly one origin"):
            _authenticated_remote_head(root)

    def test_foreign_multiple_and_malformed_origins_reject(self):
        cases = [
            ["https://github.com/dev091/Other.git"],
            ["not-a-url"],
            ["https://github.com/dev091/Project-Om.git",
             "https://github.com/dev091/Project-Om.git"],
        ]
        for urls in cases:
            _, root = self._repo()
            subprocess.run(["git", "remote", "add", "origin", urls[0]], cwd=root, check=True)
            for extra in urls[1:]:
                subprocess.run(["git", "config", "--add", "remote.origin.url", extra],
                               cwd=root, check=True)
            with self.subTest(urls=urls), self.assertRaises(ValueError):
                _authenticated_remote_head(root)

    def test_extra_remote_rejects_even_with_canonical_origin(self):
        _, root = self._repo()
        subprocess.run(["git", "remote", "add", "origin", EXPECTED_ORIGIN], cwd=root, check=True)
        subprocess.run(["git", "remote", "add", "shadow", EXPECTED_ORIGIN], cwd=root, check=True)
        with self.assertRaisesRegex(ValueError, "exactly one origin"):
            _authenticated_remote_head(root)

    def test_workflow_derives_identity_and_requires_two_remote_updates(self):
        root = Path(__file__).resolve().parents[1]
        workflow = (root / ".github/workflows/cycle271-workbench-evidence.yml").read_text()
        protected = workflow.split("Build protected evaluation from repository-issued identity", 1)[1]
        protected = protected.split("Atomically claim", 1)[0]
        self.assertNotIn("--run-id", protected)
        self.assertIn("git -C \"$OPS_ROOT\" push origin HEAD:om-research-operations", workflow)
        self.assertNotIn("--force", workflow)
        self.assertIn("examples.create_operations_receipt", workflow)
        self.assertIn("examples.verify_operations_receipt", workflow)
        self.assertIn(RECEIPT_PATH, workflow)
        self.assertIn("test \"$(git -C \"$OPS_ROOT\" rev-parse HEAD^)\" = \"$old_revision\"", workflow)
        self.assertIn("test \"$(git -C \"$OPS_ROOT\" rev-parse FETCH_HEAD)\" = \"$claim_commit\"", workflow)

    def test_receipt_verifier_has_no_caller_selected_run_identity(self):
        root = Path(__file__).resolve().parents[1]
        creator = (root / "examples/create_operations_receipt.py").read_text()
        verifier = (root / "examples/verify_operations_receipt.py").read_text()
        self.assertNotIn("--run-id", creator)
        self.assertNotIn("--run-id", verifier)
        self.assertIn("create_atomic_update_receipt", creator)
        self.assertIn("verify_atomic_update_receipt", verifier)

    def test_pretty_semantic_evidence_is_distinct_from_control_canonicality(self):
        from src.council.operations_receipt import (
            _semantic_record, _control_record, _LEDGER_HEAD_SCHEMA,
        )
        _, root = self._repo()
        value = {
            "schema_version": "2.0", "run_id": "run", "execution_nonce": "n" * 64,
            "source_revision": "a" * 40, "authority_id": "authority",
            "evaluation_report_sha256": "b" * 64, "previous_ledger_head": "c" * 64,
            "ledger_head": "d" * 64, "ledger_entry_sha256": "d" * 64,
            "ledger_sequence": 2,
        }
        pretty = root / "pretty.json"
        pretty.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
        self.assertEqual(value, _semantic_record(pretty, _LEDGER_HEAD_SCHEMA))
        with self.assertRaisesRegex(ValueError, "control record"):
            _control_record(pretty)
        compact = root / "compact.json"
        compact.write_text(canonical(value) + "\n")
        self.assertEqual(value, _control_record(compact))

    def test_semantic_evidence_rejects_duplicate_unknown_nonfinite_and_wrong_type(self):
        from src.council.operations_receipt import _semantic_record, _LEDGER_HEAD_SCHEMA
        _, root = self._repo()
        invalid = [
            '{"schema_version":"2.0","schema_version":"2.0"}\n',
            '{"schema_version":NaN}\n',
            '{"schema_version":"2.0","unknown":1}\n',
        ]
        for index, raw in enumerate(invalid):
            path = root / f"invalid-{index}.json"
            path.write_text(raw)
            with self.subTest(index=index), self.assertRaises(ValueError):
                _semantic_record(path, _LEDGER_HEAD_SCHEMA)


if __name__ == "__main__":
    unittest.main()
