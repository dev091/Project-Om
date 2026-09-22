import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts.cycle300_receipt_verifier import EXACT_EVIDENCE_MEMBERS, verify


class IsolatedReceiptTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.snapshot = self.root / "snapshot"
        self.evidence = self.root / "evidence"
        self.snapshot.mkdir()
        self.evidence.mkdir()
        self.revision = "a" * 40
        self.workflow = "b" * 40
        self.operations = "c" * 40
        self.receipt = {
            "schema_version": 1, "repository": "dev091/Project-Om",
            "remote": "https://github.com/dev091/Project-Om.git",
            "main": self.workflow, "operations": self.operations,
            "candidate_revision": self.revision,
            "candidate_branch": "refs/heads/candidate",
            "candidate_branch_head": self.revision,
            "semantics": "run-start-snapshot; later branch moves permitted",
        }
        self.write(self.snapshot, "remote-ref-receipt.json", self.receipt)

    @staticmethod
    def write(root, name, payload):
        (root / name).write_text(json.dumps(payload, sort_keys=True) + "\n")

    def complete_fixture(self):
        for name in EXACT_EVIDENCE_MEMBERS - {"checksums.json"}:
            (self.evidence / name).write_bytes((name + "\n").encode())
        self.write(self.evidence, "remote-ref-receipt.json", self.receipt)
        (self.evidence / "requested-revision.txt").write_text(self.revision + "\n")
        (self.evidence / "operations-head.txt").write_text(self.operations + "\n")
        self.write(self.evidence, "finalization.json", {
            "schema_version": 2, "verdict": "PASS", "prior_status": "success",
            "dirty": False, "missing": [], "evidence_graph_sha256": "d" * 64,
        })
        self.rehash()

    def minimal_five_file_fixture(self):
        self.write(self.evidence, "remote-ref-receipt.json", self.receipt)
        (self.evidence / "requested-revision.txt").write_text(self.revision + "\n")
        (self.evidence / "operations-head.txt").write_text(self.operations + "\n")
        self.write(self.evidence, "finalization.json", {"verdict": "PASS"})
        self.rehash()

    def rehash(self):
        names = {path.name for path in self.evidence.iterdir() if path.name != "checksums.json"}
        self.write(self.evidence, "checksums.json", {
            name: hashlib.sha256((self.evidence / name).read_bytes()).hexdigest()
            for name in sorted(names)
        })

    def check(self):
        return verify(self.snapshot, self.evidence, repository="dev091/Project-Om",
                      revision=self.revision, workflow_sha=self.workflow)

    def test_complete_artifact_requires_trusted_semantic_reauthentication(self):
        self.complete_fixture()
        with patch("scripts.cycle300_receipt_verifier._trusted_finalizer_verify", return_value=True):
            self.assertEqual(self.check()["verdict"], "PASS_COMPLETE_EVIDENCE")

    def test_cycle301_minimal_five_file_false_accept_is_rejected(self):
        self.minimal_five_file_fixture()
        with self.assertRaisesRegex(ValueError, "member set mismatch"):
            self.check()

    def test_candidate_forges_both_runner_local_receipts_and_checksums(self):
        self.complete_fixture()
        receipt = dict(self.receipt)
        receipt["operations"] = "e" * 40
        self.write(self.evidence, "remote-ref-receipt.json", receipt)
        (self.evidence / "operations-head.txt").write_text("e" * 40 + "\n")
        self.rehash()
        with self.assertRaisesRegex(ValueError, "differs from isolated"):
            self.check()

    def test_extra_artifact_member_rejects(self):
        self.complete_fixture()
        (self.evidence / "candidate-controlled.txt").write_text("x")
        self.rehash()
        with self.assertRaisesRegex(ValueError, "member set mismatch"):
            self.check()

    def test_checksum_set_must_equal_exact_artifact_closure(self):
        self.complete_fixture()
        checksums = json.loads((self.evidence / "checksums.json").read_text())
        checksums.pop("full-suite.log")
        self.write(self.evidence, "checksums.json", checksums)
        with self.assertRaisesRegex(ValueError, "checksum set mismatch"):
            self.check()

    def test_strict_finalization_schema_rejects_extra_key(self):
        self.complete_fixture()
        final = json.loads((self.evidence / "finalization.json").read_text())
        final["accepted"] = True
        self.write(self.evidence, "finalization.json", final)
        self.rehash()
        with self.assertRaisesRegex(ValueError, "finalization schema mismatch"):
            self.check()

    def test_trusted_semantic_reauthentication_failure_rejects(self):
        self.complete_fixture()
        with patch("scripts.cycle300_receipt_verifier._trusted_finalizer_verify", return_value=False):
            with self.assertRaisesRegex(ValueError, "reauthentication failed"):
                self.check()

    def test_wrong_workflow_identity_rejects(self):
        self.complete_fixture()
        with self.assertRaisesRegex(ValueError, "invalid snapshot identity"):
            verify(self.snapshot, self.evidence, repository="dev091/Project-Om",
                   revision=self.revision, workflow_sha="e" * 40)


if __name__ == "__main__":
    unittest.main()
