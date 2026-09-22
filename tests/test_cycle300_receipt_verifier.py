import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from scripts.cycle300_receipt_verifier import verify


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
        receipt = {
            "schema_version": 1, "repository": "dev091/Project-Om",
            "remote": "https://github.com/dev091/Project-Om.git",
            "main": self.workflow, "operations": self.operations,
            "candidate_revision": self.revision,
            "candidate_branch": "refs/heads/candidate",
            "candidate_branch_head": self.revision,
            "semantics": "run-start-snapshot; later branch moves permitted",
        }
        self.write(self.snapshot, "remote-ref-receipt.json", receipt)
        self.write(self.evidence, "remote-ref-receipt.json", receipt)
        (self.evidence / "requested-revision.txt").write_text(self.revision + "\n")
        (self.evidence / "operations-head.txt").write_text(self.operations + "\n")
        self.write(self.evidence, "finalization.json", {"verdict": "PASS"})
        self.rehash()

    @staticmethod
    def write(root, name, payload):
        (root / name).write_text(json.dumps(payload, sort_keys=True) + "\n")

    def rehash(self):
        names = ("remote-ref-receipt.json", "requested-revision.txt", "operations-head.txt", "finalization.json")
        self.write(self.evidence, "checksums.json", {
            name: hashlib.sha256((self.evidence / name).read_bytes()).hexdigest() for name in names
        })

    def check(self):
        return verify(self.snapshot, self.evidence, repository="dev091/Project-Om",
                      revision=self.revision, workflow_sha=self.workflow)

    def test_original_snapshot_passes(self):
        self.assertEqual(self.check()["verdict"], "PASS_ISOLATED_RECEIPT")

    def test_candidate_forges_both_runner_local_receipts_and_checksums(self):
        receipt = json.loads((self.evidence / "remote-ref-receipt.json").read_text())
        receipt["operations"] = "d" * 40
        self.write(self.evidence, "remote-ref-receipt.json", receipt)
        (self.evidence / "operations-head.txt").write_text("d" * 40 + "\n")
        self.rehash()
        with self.assertRaisesRegex(ValueError, "differs from isolated"):
            self.check()

    def test_wrong_workflow_identity_rejects(self):
        with self.assertRaisesRegex(ValueError, "invalid snapshot identity"):
            verify(self.snapshot, self.evidence, repository="dev091/Project-Om",
                   revision=self.revision, workflow_sha="e" * 40)


if __name__ == "__main__":
    unittest.main()
