from __future__ import annotations
from hashlib import sha256
from pathlib import Path
import json
import subprocess
import tempfile
import unittest
from unittest import mock

from src.council.repository_trust import load_repository_authority
from src.council.workbench import (
    _hash,
    build_operations_diagnostic_index, build_operations_evidence_candidate,
)


class CandidateOnlyEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(__file__).resolve().parents[1]
        # Unit-test construction is repository-derived but never an external
        # authentication claim.  Production candidate indexing still invokes
        # the operations readiness loader; each call below patches only its
        # already-validated return so unpublished candidates can test attacks.
        self.authority = load_repository_authority(self.root, revision="HEAD")
        self.source = {
            "candidate_tree_sha": subprocess.check_output(
                ["git", "rev-parse", "HEAD^{tree}"], cwd=self.root, text=True,
            ).strip(),
        }

    def candidate_index(self, root):
        with mock.patch(
            "src.council.workbench._load_operations_source_authority",
            return_value=(self.authority, self.source, {}),
        ):
            return build_operations_evidence_candidate(root)

    def transcript(self, *, foreign=False, empty=False):
        revision = ("f" * 40) if foreign else self.authority.source_revision
        schedule = [] if empty else [{
            "pair_index": 0,
            "observation_indices": [0, 1],
            "sample_ids": ["3" * 64, "4" * 64],
            "event_hashes": ["5" * 64, "6" * 64],
            "outcome": "stable",
        }]
        value = {
            "schema_version": "1.0",
            "source_revision": revision,
            "source_tree_sha": self.source["candidate_tree_sha"],
            "manifest_git_blob_sha": self.authority.manifest_git_blob_sha,
            "manifest_sha256": self.authority.manifest_sha256,
            "task_id_sha256": "2" * 64,
            "observation_count": len(schedule) * 2,
            "pair_count": len(schedule),
            "expected_pair_schedule": schedule,
            "descriptor_event_count": 0 if empty else 2,
            "descriptor_event_terminal_sha256": None if empty else "6" * 64,
        }
        value["transcript_sha256"] = _hash(value)
        return value

    @staticmethod
    def write(path, value):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n")

    def test_exact_candidate_only_index_and_diagnostic_segregation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write(root / "candidate-task-cache/prod.transcript.json", self.transcript())
            self.write(root / "diagnostic-task-cache/fixture.transcript.json", self.transcript(foreign=True))
            with self.assertRaises(ValueError):
                self.candidate_index(root)
            diagnostic = build_operations_diagnostic_index(root)
            self.assertEqual(diagnostic["authentication_status"], "NON_AUTHENTICATING")
            self.assertEqual(diagnostic["record_count"], 1)

    def test_foreign_revision_tree_or_manifest_in_candidate_index_rejects(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "diagnostic-task-cache").mkdir()
            base = self.transcript()
            variants = []
            for key, value in (
                ("source_revision", "a" * 40),
                ("source_tree_sha", "b" * 40),
                ("manifest_git_blob_sha", "c" * 40),
                ("manifest_sha256", "d" * 64),
            ):
                row = json.loads(json.dumps(base)); row[key] = value
                row["transcript_sha256"] = _hash({k:v for k,v in row.items() if k != "transcript_sha256"})
                variants.append(row)
            for index, row in enumerate(variants):
                path = root / f"candidate-task-cache/{index}.transcript.json"
                self.write(path, row)
                with self.subTest(key=index), self.assertRaises(ValueError):
                    self.candidate_index(root)
                path.unlink()

    def test_zero_candidate_transcripts_is_explicitly_unverified(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "candidate-task-cache").mkdir()
            (root / "diagnostic-task-cache").mkdir()
            candidate = self.candidate_index(root)
            self.assertEqual(candidate["authentication_status"], "UNVERIFIED")
            self.assertEqual(candidate["record_count"], 0)

    def test_empty_or_rehashed_candidate_transcript_cannot_bypass(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "diagnostic-task-cache").mkdir()
            self.write(root / "candidate-task-cache/empty.transcript.json", self.transcript(empty=True))
            with self.assertRaises(ValueError):
                self.candidate_index(root)

    def test_mixed_corpus_and_caller_flags_never_authenticate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); (root / "diagnostic-task-cache").mkdir()
            exact = self.transcript(); foreign = self.transcript(foreign=True)
            self.write(root / "candidate-task-cache/exact.transcript.json", exact)
            self.write(root / "candidate-task-cache/foreign.transcript.json", foreign)
            with self.assertRaises(ValueError):
                self.candidate_index(root)
            (root / "candidate-task-cache/foreign.transcript.json").unlink()
            for key, value in (("authenticated", True), ("caller_selected_authority", "trusted"), ("local_positive_control", True)):
                trial = dict(exact); trial[key] = value
                trial["transcript_sha256"] = _hash({k: v for k, v in trial.items() if k != "transcript_sha256"})
                self.write(root / "candidate-task-cache/exact.transcript.json", trial)
                with self.subTest(key=key), self.assertRaises(ValueError):
                    self.candidate_index(root)

    def test_diagnostic_exact_identity_remains_non_authenticating(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); (root / "candidate-task-cache").mkdir()
            self.write(root / "diagnostic-task-cache/exact.transcript.json", self.transcript())
            diagnostic = build_operations_diagnostic_index(root)
            candidate = self.candidate_index(root)
            self.assertEqual(diagnostic["authentication_status"], "NON_AUTHENTICATING")
            self.assertEqual(candidate["authentication_status"], "UNVERIFIED")
            self.assertEqual(candidate["record_count"], 0)


if __name__ == "__main__":
    unittest.main()
