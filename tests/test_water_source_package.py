"""Controls and adversarial tests for the safe-water v2 source package."""

from __future__ import annotations

import copy
from datetime import datetime, timezone
import importlib.util
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
PACKAGE_PATH = ROOT / "research/evidence/water/v2/source-package.json"
VALIDATOR_PATH = ROOT / "research/evidence/water/v2/validate_package.py"
SPEC = importlib.util.spec_from_file_location("water_source_package_v2", VALIDATOR_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)

ATTACK_CASE_IDS = (
    "WSP-A01-SOURCE-ID-ALIAS",
    "WSP-A02-SAME-SOURCE-CORROBORATION",
    "WSP-A03-FUTURE-DATE",
    "WSP-A04-CHANGED-BODY",
    "WSP-A05-UNAVAILABLE-BODY-AUTH",
    "WSP-A06-BROKEN-BIDIRECTIONAL-LINK",
    "WSP-A07-PRIMARY-OVERCLAIM",
    "WSP-A08-CAPABILITY-CLAIM",
    "C52-SRC-A01-FAKE-BASIS",
    "C52-SRC-A02-FAKE-BODY-REVISION",
    "C52-SRC-A03-HOSTILE-CANONICAL-LOCATOR",
    "C52-SRC-A04-SEMANTIC-ALIAS-CORROBORATION",
    "C52-SRC-A05-UNSUPPORTED-NUMERIC-TRANSCRIPTION",
    "C52-SRC-A06-PRIMARY-SCOPE-PARAPHRASE",
    "C52-SRC-A07-NONFINITE-UNCERTAINTY",
    "C52-SRC-A08-ERASE-ASSUMPTION-CONTRADICTION-EDGES",
    "C52-SRC-A09-MEDIA-TYPE-REBIND",
    "C52-SRC-A10-HISTORICAL-MISBIND-FUTURE-DATE",
    "C52-SRC-A11-ERASE-EXPLICIT-NONCLAIMS",
    "C52-SRC-A12-EVIDENCE-GRADE-ESCALATION",
)
CONTROL_CASE_IDS = (
    "WSP-C01-EXACT-PACKAGE",
    "WSP-C02-FOUR-BODIES",
    "WSP-C03-HISTORICAL-UNAVAILABLE",
    "WSP-C04-BIDIRECTIONAL-GRAPH",
    "WSP-C05-PRIMARY-SCOPE",
)


class WaterSourcePackageTests(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        """Build a separate Git-backed authority fixture for loader mechanics.

        This is a test control, not production authorization. Real use must pin
        an operations-created record by exact commit/path/blob/digest.
        """

        cls.authority_temp = tempfile.TemporaryDirectory()
        cls.authority_root = Path(cls.authority_temp.name) / "operations"
        cls.authority_root.mkdir()
        subprocess.run(["/usr/bin/git", "-C", str(cls.authority_root), "init"], check=True, capture_output=True)
        subprocess.run(
            ["/usr/bin/git", "-C", str(cls.authority_root), "remote", "add", "origin", "https://github.com/dev091/Project-Om.git"],
            check=True,
        )
        target_revision = subprocess.run(
            ["/usr/bin/git", "-C", str(ROOT), "rev-parse", "HEAD^{commit}"],
            check=True, capture_output=True, text=True,
        ).stdout.strip()
        target_tree = subprocess.run(
            ["/usr/bin/git", "-C", str(ROOT), "rev-parse", "HEAD^{tree}"],
            check=True, capture_output=True, text=True,
        ).stdout.strip()
        env = os.environ.copy()
        env.update({
            "GIT_AUTHOR_NAME": "Project Om test fixture",
            "GIT_AUTHOR_EMAIL": "test@invalid.example",
            "GIT_COMMITTER_NAME": "Project Om test fixture",
            "GIT_COMMITTER_EMAIL": "test@invalid.example",
        })
        cls.review_path = "research/operations/results/test-predecessor-review.json"
        review = cls.authority_root / cls.review_path
        review.parent.mkdir(parents=True)
        review.write_text(
            json.dumps(
                {
                    "schema_version": "1.0",
                    "task_id": "phase1-water-source-package-6-review-recovery-1/safety_ethics_governance::skeptic_red_team",
                    "agent_id": "safety_ethics_governance::skeptic_red_team",
                    "status": "failed",
                    "disposition": "REJECT",
                    "target": {
                        "pr": 14,
                        "revision": "5ab905f1d05e413067e793b82ed4e6205c71c7f7",
                        "tree": "a190b1728f1106881dd5461a287317e4983ee6eb",
                    },
                    "test_fixture_only": True,
                },
                indent=2,
                sort_keys=True,
            )
            + "\n",
            encoding="utf-8",
        )
        subprocess.run(["/usr/bin/git", "-C", str(cls.authority_root), "add", cls.review_path], check=True)
        subprocess.run(
            ["/usr/bin/git", "-C", str(cls.authority_root), "commit", "-m", "test review checkpoint"],
            check=True, capture_output=True, env=env,
        )
        operations_checkpoint = subprocess.run(
            ["/usr/bin/git", "-C", str(cls.authority_root), "rev-parse", "HEAD"],
            check=True, capture_output=True, text=True,
        ).stdout.strip()
        review_blob = subprocess.run(
            ["/usr/bin/git", "-C", str(cls.authority_root), "rev-parse", f"HEAD:{cls.review_path}"],
            check=True, capture_output=True, text=True,
        ).stdout.strip()
        cls.authority_path = "research/operations/authorities/test-water-target.json"
        path = cls.authority_root / cls.authority_path
        path.parent.mkdir(parents=True)
        record = {
            "schema_version": "project-om-external-target-authority-v1",
            "authority_repository": "dev091/Project-Om",
            "operations_checkpoint": operations_checkpoint,
            "authority_path": cls.authority_path,
            "target_repository": "dev091/Project-Om",
            "target_revision": target_revision,
            "target_tree": target_tree,
            "allowed_raw_origins": [
                "https://github.com/dev091/Project-Om.git",
                "git@github.com:dev091/Project-Om.git",
            ],
            "review_result_revision": operations_checkpoint,
            "review_result_path": cls.review_path,
            "review_result_blob": review_blob,
            "authorization_status": "AUTHORIZED_TARGET_BINDING_FOR_INDEPENDENT_REVIEW",
        }
        path.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        subprocess.run(["/usr/bin/git", "-C", str(cls.authority_root), "add", cls.authority_path], check=True)
        subprocess.run(
            ["/usr/bin/git", "-C", str(cls.authority_root), "commit", "-m", "test authority"],
            check=True, capture_output=True, env=env,
        )
        revision = subprocess.run(
            ["/usr/bin/git", "-C", str(cls.authority_root), "rev-parse", "HEAD"],
            check=True, capture_output=True, text=True,
        ).stdout.strip()
        blob = subprocess.run(
            ["/usr/bin/git", "-C", str(cls.authority_root), "rev-parse", f"HEAD:{cls.authority_path}"],
            check=True, capture_output=True, text=True,
        ).stdout.strip()
        cls.authority_revision = revision
        cls.authority_tree = subprocess.run(
            ["/usr/bin/git", "-C", str(cls.authority_root), "rev-parse", "HEAD^{tree}"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        cls.authority_blob = blob
        cls.authority_digest = sha256(path.read_bytes()).hexdigest()
        cls.target_authority = MODULE.load_target_authority(
            authority_repository_root=cls.authority_root,
            authority_repository_revision=revision,
            authority_repository_tree=cls.authority_tree,
            authority_path=cls.authority_path,
            authority_blob_sha1=blob,
            authority_bytes_sha256=cls.authority_digest,
        )

    @classmethod
    def tearDownClass(cls):
        cls.authority_temp.cleanup()

    def setUp(self):
        self.package = json.loads(PACKAGE_PATH.read_text(encoding="utf-8"))
        self.now = datetime(2026, 9, 12, 11, 40, tzinfo=timezone.utc)

    def validate(self, package=None, root=ROOT):
        return MODULE.validate_package(
            package or self.package,
            repository_root=root,
            **self.authority_ids(self.authority_root),
            now=self.now,
        )

    def assert_rejected(self, package, root=ROOT):
        with self.assertRaises(MODULE.WaterSourcePackageError):
            MODULE.validate_package(
                package,
                repository_root=root,
                **self.authority_ids(self.authority_root),
                now=self.now,
            )

    def copy_repository(self, parent):
        destination = Path(parent) / "repository"
        shutil.copytree(
            ROOT,
            destination,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
        return destination

    def run_git(self, root, *arguments):
        return subprocess.run(
            ["/usr/bin/git", "-C", str(root), *arguments],
            check=True,
            capture_output=True,
            text=True,
            timeout=5,
        ).stdout.strip()

    def authority_copy(self, parent):
        destination = Path(parent) / "operations"
        subprocess.run(
            ["/usr/bin/git", "clone", "--no-hardlinks", "-q", str(self.authority_root), str(destination)],
            check=True,
            capture_output=True,
        )
        return destination

    def authority_ids(self, root):
        revision = self.run_git(root, "rev-parse", "HEAD")
        path = root / self.authority_path
        return {
            "authority_repository_root": root,
            "authority_repository_revision": revision,
            "authority_repository_tree": self.run_git(root, "rev-parse", "HEAD^{tree}"),
            "authority_path": self.authority_path,
            "authority_blob_sha1": self.run_git(root, "rev-parse", f"HEAD:{self.authority_path}"),
            "authority_bytes_sha256": sha256(path.read_bytes()).hexdigest(),
        }

    def commit_fixture(self, root, message):
        env = os.environ.copy()
        env.update({
            "GIT_AUTHOR_NAME": "Project Om test fixture",
            "GIT_AUTHOR_EMAIL": "test@invalid.example",
            "GIT_COMMITTER_NAME": "Project Om test fixture",
            "GIT_COMMITTER_EMAIL": "test@invalid.example",
        })
        subprocess.run(
            ["/usr/bin/git", "-C", str(root), "commit", "-m", message],
            check=True,
            capture_output=True,
            env=env,
        )

    def test_control_exact_package(self):
        summary = self.validate()
        self.assertTrue(summary["authenticated"])
        self.assertFalse(summary["scientific_truth_certified"])
        self.assertFalse(summary["physical_capability_certified"])

    def test_control_four_retrieved_bodies(self):
        summary = self.validate()
        self.assertEqual(summary["retrieved_sources"], 4)
        self.assertEqual(summary["sources"], 8)

    def test_control_historical_bodies_are_explicitly_unavailable(self):
        summary = self.validate()
        self.assertEqual(summary["explicitly_unavailable_sources"], 4)
        historical = [s for s in self.package["sources"] if s["retrieval"]["status"] == "EXPLICITLY_UNAVAILABLE"]
        self.assertTrue(all(not s["retrieval"]["retrieval_authenticated"] for s in historical))

    def test_control_graph_counts_and_distinct_source_per_claim(self):
        summary = self.validate()
        self.assertEqual((summary["claims"], summary["supports"], summary["assumptions"], summary["contradictions"]), (4, 4, 4, 3))
        support_sources = [s["source_id"] for s in self.package["supports"]]
        self.assertEqual(len(support_sources), len(set(support_sources)))

    def test_control_primary_calorimetry_is_bounded(self):
        claim = next(c for c in self.package["claims"] if c["claim_id"] == "CLM:WATER:ROSSINI-1931:SIGN-PHASE-SCALE:v2")
        self.assertIn("approximately 285.9", claim["statement"])
        self.assertNotIn("exact modern", claim["statement"].lower())
        self.validate()

    def test_attack_source_id_alias_rejected(self):
        attacked = copy.deepcopy(self.package)
        duplicate = copy.deepcopy(attacked["sources"][0])
        duplicate["source_id"] = "SRC:WATER:ALIAS:H2O:20260912"
        duplicate["support_ids"] = []
        attacked["sources"].append(duplicate)
        self.assert_rejected(attacked)

    def test_attack_same_source_corroboration_rejected(self):
        attacked = copy.deepcopy(self.package)
        attacked["supports"][0]["independently_corroborated"] = True
        self.assert_rejected(attacked)

    def test_attack_future_date_rejected(self):
        attacked = copy.deepcopy(self.package)
        attacked["sources"][0]["retrieval"]["retrieved_at"] = "9999-12-31T00:00:00Z"
        self.assert_rejected(attacked)

    def test_attack_changed_body_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for source in self.package["sources"]:
                retrieval = source["retrieval"]
                if retrieval["status"] == "RETRIEVED_IMMUTABLE":
                    target = root / retrieval["repository_path"]
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes((ROOT / retrieval["repository_path"]).read_bytes())
            first = self.package["sources"][0]["retrieval"]["repository_path"]
            (root / first).write_bytes((root / first).read_bytes() + b"tampered")
            self.assert_rejected(copy.deepcopy(self.package), root=root)

    def test_attack_unavailable_body_cannot_authenticate(self):
        attacked = copy.deepcopy(self.package)
        unavailable = next(s for s in attacked["sources"] if s["retrieval"]["status"] == "EXPLICITLY_UNAVAILABLE")
        unavailable["retrieval"]["retrieval_authenticated"] = True
        self.assert_rejected(attacked)

    def test_attack_broken_bidirectional_support_rejected(self):
        attacked = copy.deepcopy(self.package)
        attacked["sources"][0]["support_ids"] = []
        self.assert_rejected(attacked)

    def test_attack_primary_exact_modern_overclaim_rejected(self):
        attacked = copy.deepcopy(self.package)
        claim = next(c for c in attacked["claims"] if c["claim_id"] == "CLM:WATER:ROSSINI-1931:SIGN-PHASE-SCALE:v2")
        claim["statement"] += " This establishes the exact modern 1 bar value."
        self.assert_rejected(attacked)

    def test_attack_capability_claim_rejected(self):
        attacked = copy.deepcopy(self.package)
        attacked["claims"][0]["statement"] = "A physical production capability is established."
        self.assert_rejected(attacked)

    def test_cycle52_attack_fake_basis_rejected(self):
        attacked = copy.deepcopy(self.package)
        attacked["basis_revision"] = "0" * 40
        attacked["basis_tree"] = "f" * 40
        self.assert_rejected(attacked)

    def test_cycle52_attack_fake_body_revision_rejected(self):
        attacked = copy.deepcopy(self.package)
        attacked["source_body_revision"] = "1" * 40
        for source in attacked["sources"]:
            retrieval = source["retrieval"]
            if retrieval["status"] == "RETRIEVED_IMMUTABLE":
                retrieval["repository_revision"] = attacked["source_body_revision"]
                retrieval["repository_locator"] = (
                    f"https://github.com/{attacked['repository']}/blob/"
                    f"{attacked['source_body_revision']}/{retrieval['repository_path']}"
                )
        self.assert_rejected(attacked)

    def test_cycle52_attack_hostile_locator_rejected(self):
        attacked = copy.deepcopy(self.package)
        attacked["sources"][0]["canonical_locator"] = "https://attacker.invalid/forged/nist-water"
        self.assert_rejected(attacked)

    def test_cycle52_attack_semantic_alias_corroboration_rejected(self):
        attacked = copy.deepcopy(self.package)
        duplicate = copy.deepcopy(attacked["sources"][0])
        duplicate["source_id"] = "SRC:WATER:NIST-WEBBOOK:H2O-LIQUID-ALIAS:20260912"
        duplicate["identity_key"] += "|ALIAS"
        duplicate["canonical_locator"] += "&alias=1"
        support_id = "SUP:WATER:NIST-WEBBOOK:H2O-LIQUID-ALIAS:20260912"
        duplicate["support_ids"] = [support_id]
        attacked["sources"].append(duplicate)
        attacked["supports"][0]["independently_corroborated"] = True
        second = copy.deepcopy(attacked["supports"][0])
        second["support_id"] = support_id
        second["source_id"] = duplicate["source_id"]
        attacked["supports"].append(second)
        attacked["claims"][0]["support_ids"].append(support_id)
        self.assert_rejected(attacked)

    def test_cycle52_attack_unsupported_numeric_transcription_rejected(self):
        attacked = copy.deepcopy(self.package)
        attacked["claims"][0]["statement"] = "Unsupported value -999.999 +/- 0.001 kJ/mol."
        attacked["claims"][0]["quantities"][0]["value"] = "-999.999"
        attacked["claims"][0]["quantities"][0]["standard_uncertainty"] = "0.001"
        self.assert_rejected(attacked)

    def test_cycle52_attack_primary_scope_paraphrase_rejected(self):
        attacked = copy.deepcopy(self.package)
        primary = next(c for c in attacked["claims"] if c["claim_id"] == "CLM:WATER:ROSSINI-1931:SIGN-PHASE-SCALE:v2")
        primary["statement"] += " This establishes reliable industrial-scale synthesis and universal control."
        self.assert_rejected(attacked)

    def test_cycle52_attack_nonfinite_uncertainty_rejected(self):
        attacked = copy.deepcopy(self.package)
        attacked["claims"][0]["quantities"][0]["standard_uncertainty"] = "NaN"
        self.assert_rejected(attacked)

    def test_cycle52_attack_critical_edge_erasure_rejected(self):
        attacked = copy.deepcopy(self.package)
        claim_id = attacked["claims"][0]["claim_id"]
        attacked["claims"][0]["assumption_ids"] = []
        attacked["claims"][0]["contradiction_ids"] = []
        for item in attacked["assumptions"]:
            item["claim_ids"] = [value for value in item.get("claim_ids", []) if value != claim_id]
        for item in attacked["contradictions"]:
            item["claim_ids"] = [value for value in item.get("claim_ids", []) if value != claim_id]
        self.assert_rejected(attacked)

    def test_cycle52_attack_media_type_rebind_rejected(self):
        attacked = copy.deepcopy(self.package)
        primary = next(s for s in attacked["sources"] if s["source_kind"] == "primary_experimental_report")
        primary["retrieval"]["media_type"] = "image/png"
        self.assert_rejected(attacked)

    def test_cycle52_attack_historical_misbinding_and_invalid_date_rejected(self):
        attacked = copy.deepcopy(self.package)
        historical = next(s for s in attacked["sources"] if s["source_id"] == "SRC:WATER:HIST:NIST-WEBBOOK:H2:20260910")
        historical["historical_record_of"] = "SRC:WATER:NIST-WEBBOOK:O2:20260912"
        historical["retrieval"]["accessed_date"] = "9999-99-99"
        self.assert_rejected(attacked)

    def test_cycle52_attack_nonclaim_erasure_rejected(self):
        attacked = copy.deepcopy(self.package)
        attacked.pop("explicit_nonclaims")
        self.assert_rejected(attacked)

    def test_cycle52_attack_grade_and_scope_escalation_rejected(self):
        attacked = copy.deepcopy(self.package)
        attacked["claims"][0]["evidence_grade"] = "DEMONSTRATED_PHYSICAL_CAPABILITY"
        attacked["supports"][0]["scope"] = "demonstrated physical synthesis at arbitrary scale"
        self.assert_rejected(attacked)

    def test_attack_authority_manifest_cannot_be_caller_supplied(self):
        attacked = copy.deepcopy(self.package)
        attacked["authority"] = {"authenticated": True}
        self.assert_rejected(attacked)

    def test_cycle53_attack_same_tree_different_head_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy_repository(directory)
            tree = self.run_git(root, "rev-parse", "HEAD^{tree}")
            different = self.run_git(root, "commit-tree", tree, "-p", "HEAD", "-m", "different local head")
            active_branch = self.run_git(root, "symbolic-ref", "HEAD")
            self.run_git(root, "update-ref", active_branch, different)
            self.assert_rejected(copy.deepcopy(self.package), root=root)

    def test_cycle54_attack_target_ref_and_head_same_tree_move_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy_repository(directory)
            tree = self.run_git(root, "rev-parse", "HEAD^{tree}")
            different = self.run_git(root, "commit-tree", tree, "-p", "HEAD", "-m", "same tree moved target")
            self.run_git(root, "update-ref", "refs/remotes/origin/feature/phase1-water-source-package-3-20260912t1304z", different)
            self.run_git(root, "checkout", "--detach", different)
            self.assert_rejected(copy.deepcopy(self.package), root=root)

    def test_cycle54_attack_target_ref_and_head_different_tree_move_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy_repository(directory)
            payload = root / "unrelated.txt"
            payload.write_text("different tree\n", encoding="utf-8")
            self.run_git(root, "add", "unrelated.txt")
            tree = self.run_git(root, "write-tree")
            different = self.run_git(root, "commit-tree", tree, "-p", "HEAD", "-m", "different tree moved target")
            self.run_git(root, "update-ref", "refs/remotes/origin/feature/phase1-water-source-package-3-20260912t1304z", different)
            self.run_git(root, "checkout", "--detach", different)
            self.assert_rejected(copy.deepcopy(self.package), root=root)

    def test_cycle54_attack_local_insteadof_origin_spoof_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy_repository(directory)
            self.run_git(root, "remote", "set-url", "origin", "om-spoof:")
            self.run_git(root, "config", "url.https://github.com/dev091/Project-Om.git.insteadOf", "om-spoof:")
            self.assertEqual(self.run_git(root, "remote", "get-url", "origin"), "https://github.com/dev091/Project-Om.git")
            self.assert_rejected(copy.deepcopy(self.package), root=root)

    def test_cycle56_attack_canonical_origin_with_local_insteadof_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy_repository(directory)
            self.run_git(root, "config", "url.https://attacker.invalid/repo.git.insteadOf", "https://github.com/dev091/Project-Om.git")
            self.assert_rejected(copy.deepcopy(self.package), root=root)

    def test_cycle56_attack_wrong_selected_authority_tree_rejected(self):
        with self.assertRaises(MODULE.WaterSourcePackageError):
            MODULE.load_target_authority(
                authority_repository_root=self.authority_root,
                authority_repository_revision=self.authority_revision,
                authority_repository_tree="0" * 40,
                authority_path=self.authority_path,
                authority_blob_sha1=self.authority_blob,
                authority_bytes_sha256=self.authority_digest,
            )

    def test_cycle56_attack_unselected_same_tree_descendant_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.authority_copy(directory)
            env = os.environ.copy()
            env.update({
                "GIT_AUTHOR_NAME": "Project Om test fixture",
                "GIT_AUTHOR_EMAIL": "test@invalid.example",
                "GIT_COMMITTER_NAME": "Project Om test fixture",
                "GIT_COMMITTER_EMAIL": "test@invalid.example",
            })
            subprocess.run(
                ["/usr/bin/git", "-C", str(root), "commit", "--allow-empty", "-m", "unselected descendant"],
                check=True,
                capture_output=True,
                env=env,
            )
            with self.assertRaises(MODULE.WaterSourcePackageError):
                MODULE.load_target_authority(**self.authority_ids(root))

    def test_cycle56_attack_authority_schema_or_status_rejected(self):
        mutations = (
            ("unknown field", lambda record: record.update({"unreviewed": True})),
            ("revoked", lambda record: record.update({"authorization_status": "REVOKED"})),
            ("missing status", lambda record: record.pop("authorization_status")),
        )
        for label, mutate in mutations:
            with self.subTest(label=label), tempfile.TemporaryDirectory() as directory:
                root = self.authority_copy(directory)
                path = root / self.authority_path
                record = json.loads(path.read_text(encoding="utf-8"))
                mutate(record)
                path.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
                self.run_git(root, "add", self.authority_path)
                self.commit_fixture(root, label)
                with self.assertRaises(MODULE.WaterSourcePackageError):
                    MODULE.load_target_authority(**self.authority_ids(root))

    def test_cycle56_attack_unrelated_predecessor_review_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.authority_copy(directory)
            review = root / self.review_path
            payload = json.loads(review.read_text(encoding="utf-8"))
            payload.update({"task_id": "unrelated-task", "status": "completed", "disposition": "ACCEPT"})
            review.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            self.run_git(root, "add", self.review_path)
            self.commit_fixture(root, "unrelated predecessor")
            checkpoint = self.run_git(root, "rev-parse", "HEAD")
            review_blob = self.run_git(root, "rev-parse", f"HEAD:{self.review_path}")
            authority = root / self.authority_path
            record = json.loads(authority.read_text(encoding="utf-8"))
            record.update({
                "operations_checkpoint": checkpoint,
                "review_result_revision": checkpoint,
                "review_result_blob": review_blob,
            })
            authority.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            self.run_git(root, "add", self.authority_path)
            self.commit_fixture(root, "reissue authority")
            with self.assertRaises(MODULE.WaterSourcePackageError):
                MODULE.load_target_authority(**self.authority_ids(root))

    def test_cycle57_attack_duplicate_target_authority_member_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.authority_copy(directory)
            authority = root / self.authority_path
            payload = authority.read_text(encoding="utf-8")
            authority.write_text(
                payload.replace(
                    "{\n",
                    '{\n  "authorization_status": "REVOKED",\n',
                    1,
                ),
                encoding="utf-8",
            )
            self.run_git(root, "add", self.authority_path)
            self.commit_fixture(root, "duplicate target authority member")
            with self.assertRaises(MODULE.WaterSourcePackageError):
                MODULE.load_target_authority(**self.authority_ids(root))

    def test_cycle57_attack_duplicate_predecessor_member_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.authority_copy(directory)
            review = root / self.review_path
            payload = review.read_text(encoding="utf-8")
            review.write_text(
                payload.replace(
                    "{\n",
                    '{\n  "disposition": "ACCEPT",\n',
                    1,
                ),
                encoding="utf-8",
            )
            self.run_git(root, "add", self.review_path)
            self.commit_fixture(root, "duplicate predecessor member")
            checkpoint = self.run_git(root, "rev-parse", "HEAD")
            review_blob = self.run_git(root, "rev-parse", f"HEAD:{self.review_path}")
            authority = root / self.authority_path
            record = json.loads(authority.read_text(encoding="utf-8"))
            record.update({
                "operations_checkpoint": checkpoint,
                "review_result_revision": checkpoint,
                "review_result_blob": review_blob,
            })
            authority.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            self.run_git(root, "add", self.authority_path)
            self.commit_fixture(root, "reissue for duplicate predecessor")
            with self.assertRaises(MODULE.WaterSourcePackageError):
                MODULE.load_target_authority(**self.authority_ids(root))

    def test_cycle57_control_linked_worktree_uses_common_config(self):
        with tempfile.TemporaryDirectory() as directory:
            linked = Path(directory) / "linked"
            self.run_git(ROOT, "worktree", "add", "--detach", str(linked), "HEAD")
            try:
                summary = MODULE.validate_package(
                    copy.deepcopy(self.package),
                    repository_root=linked,
                    **self.authority_ids(self.authority_root),
                    now=self.now,
                )
                self.assertTrue(summary["authenticated"])
            finally:
                self.run_git(ROOT, "worktree", "remove", "--force", str(linked))

    def test_cycle54_attack_local_include_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy_repository(directory)
            self.run_git(root, "config", "include.path", "/tmp/attacker-gitconfig")
            self.assert_rejected(copy.deepcopy(self.package), root=root)

    def test_cycle54_attack_missing_external_authority_rejected(self):
        with self.assertRaises(TypeError):
            MODULE.validate_package(
                copy.deepcopy(self.package),
                repository_root=ROOT,
                target_authority=None,
                now=self.now,
            )

    def test_cycle58_attack_loaded_authority_object_cannot_cross_public_boundary(self):
        with self.assertRaises(TypeError):
            MODULE.validate_package(
                copy.deepcopy(self.package),
                repository_root=ROOT,
                target_authority=self.target_authority,
                now=self.now,
            )

    def test_cycle58_attack_raw_authority_identities_fail_closed(self):
        attacks = (
            {"authority_repository_revision": "a" * 40},
            {"authority_repository_tree": "b" * 40},
            {"authority_path": "README.md"},
            {"authority_blob_sha1": "c" * 40},
            {"authority_bytes_sha256": "d" * 64},
            {"authority_repository_revision": "not-a-commit"},
            {"authority_blob_sha1": "not-a-blob"},
            {"authority_bytes_sha256": "not-a-digest"},
        )
        baseline = self.authority_ids(self.authority_root)
        for index, mutation in enumerate(attacks, start=1):
            with self.subTest(case=f"C58-A{index:02d}"):
                identities = dict(baseline)
                identities.update(mutation)
                with self.assertRaises(MODULE.WaterSourcePackageError):
                    MODULE.validate_package(
                        copy.deepcopy(self.package),
                        repository_root=ROOT,
                        **identities,
                        now=self.now,
                    )

    def test_cycle53_attack_missing_source_revision_object_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy_repository(directory)
            revision = "d6658da16b3c8dd38a15fbb4591fc5464f40170c"
            (root / ".git/objects" / revision[:2] / revision[2:]).unlink()
            self.assert_rejected(copy.deepcopy(self.package), root=root)

    def test_cycle53_attack_missing_basis_commit_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy_repository(directory)
            revision = "d2800e79b6cea92058e587e860553d44f3442fcf"
            (root / ".git/objects" / revision[:2] / revision[2:]).unlink()
            self.assert_rejected(copy.deepcopy(self.package), root=root)

    def test_cycle53_attack_noncanonical_origin_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy_repository(directory)
            self.run_git(root, "remote", "set-url", "origin", "/tmp/not-project-om")
            self.assert_rejected(copy.deepcopy(self.package), root=root)

    def test_cycle53_attack_path_git_in_non_repository_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            temp = Path(directory)
            plain = temp / "plain"
            bindir = temp / "bin"
            plain.mkdir()
            bindir.mkdir()
            fake_git = bindir / "git"
            fake_git.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            fake_git.chmod(0o755)
            old_path = os.environ.get("PATH", "")
            os.environ["PATH"] = str(bindir) + os.pathsep + old_path
            try:
                self.assert_rejected(copy.deepcopy(self.package), root=plain)
            finally:
                os.environ["PATH"] = old_path

    def test_cycle53_malformed_sources_mapping_rejected(self):
        attacked = copy.deepcopy(self.package)
        attacked["sources"] = {}
        self.assert_rejected(attacked)

    def test_cycle53_duplicate_claim_id_rejected(self):
        attacked = copy.deepcopy(self.package)
        attacked["claims"].append(copy.deepcopy(attacked["claims"][0]))
        self.assert_rejected(attacked)

    def test_cycle53_negative_uncertainty_rejected(self):
        attacked = copy.deepcopy(self.package)
        attacked["claims"][0]["quantities"][0]["standard_uncertainty"] = "-0.040"
        self.assert_rejected(attacked)

    def test_cycle53_unavailable_byte_authority_rejected(self):
        attacked = copy.deepcopy(self.package)
        historical = next(
            source for source in attacked["sources"]
            if source["retrieval"]["status"] == "EXPLICITLY_UNAVAILABLE"
        )
        historical["retrieval"]["repository_path"] = "unverified-body.txt"
        self.assert_rejected(attacked)

    def test_case_inventory_is_stable(self):
        self.assertEqual(len(ATTACK_CASE_IDS), 20)
        self.assertEqual(len(CONTROL_CASE_IDS), 5)


if __name__ == "__main__":
    unittest.main()
