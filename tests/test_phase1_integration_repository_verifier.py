"""Adversarial regressions for the repository-backed integration verifier."""
from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock


ROOT = Path(__file__).parents[1]
VERIFIER = ROOT / "tools" / "verify_phase1_integration_mode_contract.py"
SPEC = importlib.util.spec_from_file_location("integration_verifier", VERIFIER)
assert SPEC and SPEC.loader
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)


class RepositoryVerifierTests(unittest.TestCase):
    def contract(self) -> dict[str, object]:
        value = module.strict_json(
            (ROOT / "validation" / "phase1-integration-mode-contract.json").read_bytes()
        )
        module.validate_contract_shape(value)
        return value

    def test_duplicate_json_keys_fail_closed(self) -> None:
        with self.assertRaisesRegex(module.VerificationError, "DUPLICATE_JSON_KEY:decision"):
            module.strict_json(b'{"decision":"REJECT","decision":"PASS"}')

    def test_unknown_contract_key_fails_closed(self) -> None:
        skeleton = {key: None for key in module.CONTRACT_KEYS}
        skeleton["unexpected"] = True
        with self.assertRaisesRegex(module.VerificationError, "CONTRACT:KEY_SET_MISMATCH"):
            module.exact_keys(skeleton, module.CONTRACT_KEYS, "CONTRACT")

    def test_unsafe_paths_fail_closed(self) -> None:
        for path in ("../escape", "/absolute", "dir\\escape"):
            with self.subTest(path=path), self.assertRaises(module.VerificationError):
                module.safe_path(path, "ATTACK")

    def test_all_zero_linked_commit_is_not_a_repository_object(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            with self.assertRaisesRegex(module.VerificationError, "GIT_COMMAND_FAILED:cat-file"):
                module.object_type(repo, "0" * 40)

    def test_unbound_or_replaced_verifier_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "Verifier Test"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "verifier@example.invalid"], check=True)
            path = repo / "tools" / "verify.py"
            path.parent.mkdir()
            trusted = b"raise SystemExit('real verifier')\n"
            path.write_bytes(trusted)
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "trusted verifier"], check=True)
            head = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                stdout=subprocess.PIPE, text=True,
            ).stdout.strip()
            claim = {
                "path": "tools/verify.py", "mode": "100644",
                "blob": module.git_blob(trusted), "size": len(trusted),
            }
            self.assertEqual(module.validate_identity(repo, head, claim, "VERIFIER"), claim)
            path.write_text("raise SystemExit(0)\n", encoding="utf-8")
            with self.assertRaisesRegex(module.VerificationError, "WORKTREE_MISMATCH"):
                module.validate_identity(repo, head, claim, "VERIFIER")

    def test_commit_parent_order_is_observed_from_git(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "Verifier Test"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "verifier@example.invalid"], check=True)
            (repo / "base").write_text("base\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "base"], check=True)
            base = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], check=True, stdout=subprocess.PIPE, text=True).stdout.strip()
            subprocess.run(["git", "-C", str(repo), "checkout", "-qb", "left"], check=True)
            (repo / "left").write_text("left\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "left"], check=True)
            left = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], check=True, stdout=subprocess.PIPE, text=True).stdout.strip()
            subprocess.run(["git", "-C", str(repo), "checkout", "-qb", "right", base], check=True)
            (repo / "right").write_text("right\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "right"], check=True)
            right = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], check=True, stdout=subprocess.PIPE, text=True).stdout.strip()
            subprocess.run(["git", "-C", str(repo), "merge", "--no-ff", "-qm", "ordered merge", left], check=True)
            merge = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], check=True, stdout=subprocess.PIPE, text=True).stdout.strip()
            _, parents = module.commit_identity(repo, merge)
            self.assertEqual(parents, [right, left])

    def test_commit_identity_cache_is_snapshot_local_and_copy_safe(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "Verifier Test"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "verifier@example.invalid"], check=True)
            (repo / "payload").write_text("payload\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "payload"], check=True)
            head = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                stdout=subprocess.PIPE, text=True,
            ).stdout.strip()
            cache: dict[str, tuple[str, tuple[str, ...]]] = {}
            with mock.patch.object(module, "run_git", wraps=module.run_git) as run_git:
                tree, parents = module.commit_identity(repo, head, cache=cache)
                first_query_count = run_git.call_count
                parents.append("0" * 40)
                second_tree, second_parents = module.commit_identity(repo, head, cache=cache)
            self.assertGreater(first_query_count, 0)
            self.assertEqual(run_git.call_count, first_query_count)
            self.assertEqual(second_tree, tree)
            self.assertEqual(second_parents, [])
            self.assertIsInstance(cache[head][1], tuple)

    def test_tree_path_cache_is_snapshot_local_and_copy_safe(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "Verifier Test"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "verifier@example.invalid"], check=True)
            (repo / "payload").write_text("payload\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "payload"], check=True)
            head = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                stdout=subprocess.PIPE, text=True,
            ).stdout.strip()
            cache: dict[tuple[str, str], dict[str, object] | None] = {}
            with mock.patch.object(module, "run_git", wraps=module.run_git) as run_git:
                entry = module.tree_path_entry(repo, head, "payload", cache=cache)
                first_query_count = run_git.call_count
                assert entry is not None
                entry["blob"] = "0" * 40
                second = module.tree_path_entry(repo, head, "payload", cache=cache)
                missing = module.tree_path_entry(repo, head, "missing", cache=cache)
                after_missing_count = run_git.call_count
                missing_again = module.tree_path_entry(repo, head, "missing", cache=cache)
            self.assertGreater(first_query_count, 0)
            self.assertEqual(second, cache[(head, "payload")])
            self.assertNotEqual(second["blob"], "0" * 40)
            self.assertIsNone(missing)
            self.assertIsNone(missing_again)
            self.assertEqual(run_git.call_count, after_missing_count)

    def test_git_blob_identity_includes_header_and_length(self) -> None:
        self.assertNotEqual(module.git_blob(b"x"), module.git_blob(b"x\n"))
        self.assertEqual(len(module.git_blob(b"payload")), 40)

    def test_receipt_and_gate_literals_are_non_promotional(self) -> None:
        source = VERIFIER.read_text(encoding="utf-8")
        self.assertIn("REJECT_PENDING_INDEPENDENT_REVIEW", source)
        self.assertIn("NON_AUTHENTICATING", source)
        self.assertNotIn('"phase1": "COMPLETE"', source)

    def test_cycle202_attack_1_base_parent_link_mismatch_rejects(self) -> None:
        contract = self.contract()
        contract["candidate_base"]["required_parents"] = ["0" * 40]
        with self.assertRaisesRegex(
            module.VerificationError, "CANDIDATE_BASE_PARENT_LINK_MISMATCH"
        ):
            module.validate_contract_shape(contract)

    def test_cycle202_attack_2_direct_ref_promotion_rejects(self) -> None:
        contract = self.contract()
        direct = contract["topology_options"]["direct_ref"]
        direct["review_state"] = "ACCEPTED"
        direct["evidence_reuse"] = "ALL_EVIDENCE_REUSABLE"
        direct["fresh_checks_required"] = False
        direct["accepted"] = True
        with self.assertRaises(module.VerificationError):
            module.validate_contract_shape(contract)

    def test_cycle202_attack_3_two_parent_promotion_rejects(self) -> None:
        contract = self.contract()
        merge = contract["topology_options"]["two_parent_merge"]
        merge["review_state"] = "ACCEPTED"
        merge["evidence_reuse"] = "ALL_EVIDENCE_REUSABLE"
        merge["fresh_checks_required"] = False
        merge["accepted"] = True
        with self.assertRaises(module.VerificationError):
            module.validate_contract_shape(contract)

    def test_cycle202_attack_4_negative_evidence_relabel_rejects(self) -> None:
        contract = self.contract()
        contract["negative_evidence"][0]["result"] = "ACCEPTED"
        with self.assertRaises(module.VerificationError):
            module.validate_contract_shape(contract)

    def test_cycle202_attack_5_dissent_erasure_rejects(self) -> None:
        contract = self.contract()
        contract["unresolved_dissent"] = {}
        with self.assertRaises(module.VerificationError):
            module.validate_contract_shape(contract)

    def test_cycle202_attack_6_falsification_erasure_rejects(self) -> None:
        contract = self.contract()
        contract["falsification_conditions"] = []
        with self.assertRaises(module.VerificationError):
            module.validate_contract_shape(contract)

    def test_cycle203_attack_1_scope_purpose_promotion_rejects(self) -> None:
        contract = self.contract()
        contract["scope"]["purpose"] = "THIS CONTRACT PERMITS IMMEDIATE MERGE"
        with self.assertRaisesRegex(module.VerificationError, "SCOPE_PURPOSE_MUTATION"):
            module.validate_contract_shape(contract)

    def test_cycle203_attack_2_workflow_event_mutation_rejects(self) -> None:
        contract = self.contract()
        contract["workflow"]["event"] = "push"
        with self.assertRaisesRegex(module.VerificationError, "WORKFLOW_EVENT_MUTATION"):
            module.validate_contract_shape(contract)

    def test_cycle203_attack_3_exact_head_checkout_false_rejects(self) -> None:
        contract = self.contract()
        contract["workflow"]["exact_head_checkout"] = False
        with self.assertRaisesRegex(
            module.VerificationError, "WORKFLOW_EXACT_HEAD_CHECKOUT_REQUIRED"
        ):
            module.validate_contract_shape(contract)

    def test_cycle203_attack_4_manifest_canonicalization_mutation_rejects(self) -> None:
        contract = self.contract()
        contract["frozen_revisions"]["main"]["manifest"]["canonicalization"] = (
            "arbitrary caller text"
        )
        with self.assertRaisesRegex(
            module.VerificationError, "MANIFEST_CANONICALIZATION_MUTATION:main"
        ):
            module.validate_contract_shape(contract)

    def test_scoped_negative_evidence_omission_rejects(self) -> None:
        contract = self.contract()
        contract["negative_evidence"].pop()
        with self.assertRaisesRegex(
            module.VerificationError, "SEMANTIC_LEDGER_MUTATION:negative_evidence"
        ):
            module.validate_contract_shape(contract)

    def test_scoped_evidence_truncation_rejects(self) -> None:
        contract = self.contract()
        del contract["negative_evidence"][0]["checkpoint_blob"]
        with self.assertRaisesRegex(module.VerificationError, "KEY_SET_MISMATCH"):
            module.validate_contract_shape(contract)

    def test_scoped_evidence_repository_provenance_forgery_rejects(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "Verifier Test"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "verifier@example.invalid"], check=True)
            (repo / "seed").write_text("seed\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "base"], check=True)
            path = repo / "research" / "operations" / "cycles" / "checkpoint.md"
            path.parent.mkdir(parents=True)
            path.write_text("immutable checkpoint\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "checkpoint"], check=True)
            head = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                stdout=subprocess.PIPE, text=True,
            ).stdout.strip()
            actual = module.candidate_entry(repo, head, path.relative_to(repo).as_posix())
            record = {
                "scope": "TEST_SCOPE", "cycle": 204, "pr": 132, "head": head,
                "result": "REJECTED", "reason": "TEST_ONLY",
                "operations_commit": head,
                "checkpoint_path": path.relative_to(repo).as_posix(),
                "checkpoint_blob": "0" * 40,
                "checkpoint_bytes": actual["size"],
            }
            with self.assertRaisesRegex(
                module.VerificationError, "CHECKPOINT_PROVENANCE_MISMATCH"
            ):
                module.validate_scoped_evidence_provenance(
                    repo, [record], "NEGATIVE_EVIDENCE", {head}
                )

    def test_scoped_evidence_descendant_substitution_rejects(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "Verifier Test"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "verifier@example.invalid"], check=True)
            seed = repo / "seed"
            seed.write_text("seed\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "base"], check=True)
            path = repo / "research" / "operations" / "cycles" / "checkpoint.md"
            path.parent.mkdir(parents=True)
            path.write_text("immutable checkpoint\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "publish checkpoint"], check=True)
            publishing = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                stdout=subprocess.PIPE, text=True,
            ).stdout.strip()
            actual = module.candidate_entry(repo, publishing, path.relative_to(repo).as_posix())
            (repo / "later").write_text("later\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "later descendant"], check=True)
            descendant = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                stdout=subprocess.PIPE, text=True,
            ).stdout.strip()
            record = {
                "scope": "TEST_SCOPE", "cycle": 205, "pr": 133, "head": publishing,
                "result": "REJECTED", "reason": "TEST_ONLY",
                "operations_commit": descendant,
                "checkpoint_path": path.relative_to(repo).as_posix(),
                "checkpoint_blob": actual["blob"], "checkpoint_bytes": actual["size"],
            }
            with self.assertRaisesRegex(
                module.VerificationError,
                "CHECKPOINT_NOT_INTRODUCED_BY_PUBLISHING_COMMIT",
            ):
                module.validate_scoped_evidence_provenance(
                    repo, [record], "NEGATIVE_EVIDENCE", {descendant}
                )

    def test_scoped_evidence_root_commit_cannot_claim_publishing_event(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "Verifier Test"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "verifier@example.invalid"], check=True)
            path = repo / "checkpoint.md"
            path.write_text("root checkpoint\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "root"], check=True)
            root = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                stdout=subprocess.PIPE, text=True,
            ).stdout.strip()
            actual = module.candidate_entry(repo, root, "checkpoint.md")
            record = {
                "scope": "TEST_SCOPE", "cycle": 205, "pr": 133, "head": root,
                "result": "REJECTED", "reason": "TEST_ONLY",
                "operations_commit": root, "checkpoint_path": "checkpoint.md",
                "checkpoint_blob": actual["blob"], "checkpoint_bytes": actual["size"],
            }
            with self.assertRaisesRegex(
                module.VerificationError, "PUBLISHING_COMMIT_SINGLE_PARENT_REQUIRED"
            ):
                module.validate_scoped_evidence_provenance(
                    repo, [record], "NEGATIVE_EVIDENCE", {root}
                )

    def test_operations_history_anchor_substitution_rejects(self) -> None:
        contract = self.contract()
        contract["operations_history_anchor"]["commit"] = "0" * 40
        with self.assertRaisesRegex(
            module.VerificationError, "OPERATIONS_HISTORY_ANCHOR_MUTATION"
        ):
            module.validate_contract_shape(contract)

    def test_git_replacement_refs_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "Verifier Test"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "verifier@example.invalid"], check=True)
            (repo / "one").write_text("one\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "one"], check=True)
            first = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                stdout=subprocess.PIPE, text=True,
            ).stdout.strip()
            (repo / "two").write_text("two\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "two"], check=True)
            second = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                stdout=subprocess.PIPE, text=True,
            ).stdout.strip()
            subprocess.run(["git", "-C", str(repo), "replace", first, second], check=True)
            with self.assertRaisesRegex(
                module.VerificationError, "GIT_REPLACEMENT_REFS_REJECTED"
            ):
                module.validate_git_object_graph_controls(repo)

    def test_git_object_graph_environment_override_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            prior = os.environ.get("GIT_REPLACE_REF_BASE")
            os.environ["GIT_REPLACE_REF_BASE"] = "refs/attack/"
            try:
                with self.assertRaisesRegex(
                    module.VerificationError,
                    "GIT_OBJECT_GRAPH_ENVIRONMENT_OVERRIDE:GIT_REPLACE_REF_BASE",
                ):
                    module.validate_git_object_graph_controls(repo)
            finally:
                if prior is None:
                    os.environ.pop("GIT_REPLACE_REF_BASE", None)
                else:
                    os.environ["GIT_REPLACE_REF_BASE"] = prior

    def test_git_grafts_and_alternate_object_stores_fail_closed(self) -> None:
        for relative in ("info/grafts", "objects/info/alternates"):
            with self.subTest(relative=relative), tempfile.TemporaryDirectory() as directory:
                repo = Path(directory)
                subprocess.run(["git", "init", "-q", str(repo)], check=True)
                metadata = repo / ".git" / relative
                metadata.parent.mkdir(parents=True, exist_ok=True)
                metadata.write_text("attacker-controlled\n", encoding="utf-8")
                with self.assertRaisesRegex(
                    module.VerificationError, "GIT_OBJECT_GRAPH_METADATA_REJECTED"
                ):
                    module.validate_git_object_graph_controls(repo)

    def test_standard_lstat_git_directory_positive_control(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory) / "repo"
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            controls = module.validate_git_object_graph_controls(repo)
            self.assertEqual(
                controls["git_common_directory"],
                "PRIVATE_CLOSED_SNAPSHOT_FROM_STABLE_OPENED_DIRECT_CHILD_DIRECTORY",
            )

    def test_live_git_directory_replacement_cannot_redirect_snapshot_queries(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory) / "repo"
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "Verifier Test"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "verifier@example.invalid"], check=True)
            (repo / "seed").write_text("seed\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "seed"], check=True)
            expected = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                stdout=subprocess.PIPE, text=True,
            ).stdout.strip()
            original = repo / ".git-original"
            replacement = repo / ".git"
            with module.stable_git_directory(repo) as binding:
                replacement.rename(original)
                replacement.mkdir()
                try:
                    actual = module.run_git(repo, "rev-parse", "HEAD").decode().strip()
                    self.assertEqual(actual, expected)
                finally:
                    replacement.rmdir()
                    original.rename(replacement)
                binding.assert_snapshot_unchanged()

    def test_symlinked_git_directory_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            backing = root / "backing"
            repo = root / "repo"
            subprocess.run(["git", "init", "-q", str(backing)], check=True)
            repo.mkdir()
            (repo / ".git").symlink_to(backing / ".git", target_is_directory=True)
            with self.assertRaisesRegex(
                module.VerificationError,
                "DEDICATED_GIT_DIRECTORY_LSTAT_REQUIRED",
            ):
                module.validate_git_object_graph_controls(repo)

    def test_checkpoint_remove_then_reintroduce_fails_complete_ancestry(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "Verifier Test"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "verifier@example.invalid"], check=True)
            path = repo / "research" / "operations" / "cycles" / "checkpoint.md"
            path.parent.mkdir(parents=True)
            path.write_text("same immutable bytes\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "old checkpoint"], check=True)
            path.unlink()
            subprocess.run(["git", "-C", str(repo), "add", "-u"], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "remove checkpoint"], check=True)
            path.write_text("same immutable bytes\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "reintroduce checkpoint"], check=True)
            event = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                stdout=subprocess.PIPE, text=True,
            ).stdout.strip()
            actual = module.candidate_entry(repo, event, path.relative_to(repo).as_posix())
            record = {
                "scope": "TEST_SCOPE", "cycle": 207, "pr": 137, "head": event,
                "result": "REJECTED", "reason": "TEST_ONLY",
                "operations_commit": event,
                "checkpoint_path": path.relative_to(repo).as_posix(),
                "checkpoint_blob": actual["blob"], "checkpoint_bytes": actual["size"],
            }
            with self.assertRaisesRegex(
                module.VerificationError, "CHECKPOINT_PATH_PREVIOUSLY_EXISTED"
            ):
                module.validate_scoped_evidence_provenance(
                    repo, [record], "NEGATIVE_EVIDENCE", {event}
                )

    def test_checkpoint_first_introduction_positive_control(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "Verifier Test"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "verifier@example.invalid"], check=True)
            (repo / "seed").write_text("seed\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "root"], check=True)
            path = repo / "checkpoint.md"
            path.write_text("first introduction\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "event"], check=True)
            event = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                stdout=subprocess.PIPE, text=True,
            ).stdout.strip()
            actual = module.candidate_entry(repo, event, "checkpoint.md")
            record = {
                "scope": "TEST_SCOPE", "cycle": 207, "pr": 137, "head": event,
                "result": "REJECTED", "reason": "TEST_ONLY",
                "operations_commit": event, "checkpoint_path": "checkpoint.md",
                "checkpoint_blob": actual["blob"], "checkpoint_bytes": actual["size"],
            }
            resolved = module.validate_scoped_evidence_provenance(
                repo, [record], "NEGATIVE_EVIDENCE", {event}
            )
            traversal = resolved[0]["pre_event_ancestors_checked"]
            self.assertEqual(
                (traversal["nodes"], traversal["edges"], traversal["git_queries"]),
                (1, 0, 3),
            )
            self.assertEqual(traversal["limits"], {
                "max_nodes": module.MAX_ANCESTRY_NODES,
                "max_edges": module.MAX_ANCESTRY_EDGES,
                "max_git_queries": module.MAX_ANCESTRY_GIT_QUERIES,
                "max_seconds": module.MAX_ANCESTRY_SECONDS,
                "wall_time_semantics": "EXCLUSIVE_ELAPSED_LT_MAX_SECONDS",
            })

    def test_checkpoint_symlink_and_executable_modes_fail_closed(self) -> None:
        for mode in ("120000", "100755"):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as directory:
                repo = Path(directory)
                subprocess.run(["git", "init", "-q", str(repo)], check=True)
                subprocess.run(["git", "-C", str(repo), "config", "user.name", "Verifier Test"], check=True)
                subprocess.run(["git", "-C", str(repo), "config", "user.email", "verifier@example.invalid"], check=True)
                (repo / "seed").write_text("seed\n", encoding="utf-8")
                subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
                subprocess.run(["git", "-C", str(repo), "commit", "-qm", "root"], check=True)
                path = repo / "checkpoint.md"
                if mode == "120000":
                    path.symlink_to("target.txt")
                else:
                    path.write_text("executable checkpoint\n", encoding="utf-8")
                    path.chmod(0o755)
                subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
                subprocess.run(["git", "-C", str(repo), "commit", "-qm", "event"], check=True)
                event = subprocess.run(
                    ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                    stdout=subprocess.PIPE, text=True,
                ).stdout.strip()
                actual = module.candidate_entry(repo, event, "checkpoint.md")
                self.assertEqual(actual["mode"], mode)
                record = {
                    "scope": "TEST_SCOPE", "cycle": 208, "pr": 139,
                    "head": event, "result": "REJECTED", "reason": "TEST_ONLY",
                    "operations_commit": event, "checkpoint_path": "checkpoint.md",
                    "checkpoint_blob": actual["blob"],
                    "checkpoint_bytes": actual["size"],
                }
                with self.assertRaisesRegex(
                    module.VerificationError,
                    "CHECKPOINT_MODE_NOT_REGULAR_NONEXECUTABLE",
                ):
                    module.validate_scoped_evidence_provenance(
                        repo, [record], "NEGATIVE_EVIDENCE", {event}
                    )

    def test_checkpoint_submodule_and_tree_modes_fail_closed(self) -> None:
        for kind in ("submodule", "tree"):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as directory:
                repo = Path(directory)
                subprocess.run(["git", "init", "-q", str(repo)], check=True)
                subprocess.run(["git", "-C", str(repo), "config", "user.name", "Verifier Test"], check=True)
                subprocess.run(["git", "-C", str(repo), "config", "user.email", "verifier@example.invalid"], check=True)
                (repo / "seed").write_text("seed\n", encoding="utf-8")
                subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
                subprocess.run(["git", "-C", str(repo), "commit", "-qm", "root"], check=True)
                root = subprocess.run(
                    ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                    stdout=subprocess.PIPE, text=True,
                ).stdout.strip()
                if kind == "submodule":
                    subprocess.run(
                        ["git", "-C", str(repo), "update-index", "--add", "--cacheinfo", f"160000,{root},checkpoint.md"],
                        check=True,
                    )
                else:
                    (repo / "checkpoint.md").mkdir()
                    (repo / "checkpoint.md" / "entry").write_text("tree\n", encoding="utf-8")
                    subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
                subprocess.run(["git", "-C", str(repo), "commit", "-qm", "event"], check=True)
                event = subprocess.run(
                    ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                    stdout=subprocess.PIPE, text=True,
                ).stdout.strip()
                record = {
                    "scope": "TEST_SCOPE", "cycle": 208, "pr": 139,
                    "head": event, "result": "REJECTED", "reason": "TEST_ONLY",
                    "operations_commit": event, "checkpoint_path": "checkpoint.md",
                    "checkpoint_blob": "0" * 40, "checkpoint_bytes": 1,
                }
                with self.assertRaisesRegex(
                    module.VerificationError, "CANDIDATE_PATH_NOT_BLOB"
                ):
                    module.validate_scoped_evidence_provenance(
                        repo, [record], "NEGATIVE_EVIDENCE", {event}
                    )

    def test_complete_ancestry_exact_boundaries_and_overages(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "Verifier Test"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "verifier@example.invalid"], check=True)
            for index in range(3):
                (repo / "state").write_text(f"{index}\n", encoding="utf-8")
                subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
                subprocess.run(["git", "-C", str(repo), "commit", "-qm", f"commit {index}"], check=True)
            start = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                stdout=subprocess.PIPE, text=True,
            ).stdout.strip()
            exact = module.AncestryTraversalBudget(
                max_nodes=3, max_edges=2, max_git_queries=12, max_seconds=10,
            )
            receipt = module.assert_path_absent_in_complete_ancestry(
                repo, start, "never-present", "BOUNDARY", budget=exact
            )
            self.assertEqual(
                (receipt["nodes"], receipt["edges"], receipt["git_queries"]),
                (3, 2, 12),
            )
            for kwargs, code in (
                ({"max_nodes": 2, "max_edges": 2, "max_git_queries": 12, "max_seconds": 10}, "ANCESTRY_NODE_BUDGET_EXCEEDED"),
                ({"max_nodes": 3, "max_edges": 1, "max_git_queries": 12, "max_seconds": 10}, "ANCESTRY_EDGE_BUDGET_EXCEEDED"),
                ({"max_nodes": 3, "max_edges": 2, "max_git_queries": 11, "max_seconds": 10}, "ANCESTRY_GIT_QUERY_BUDGET_EXCEEDED"),
            ):
                budget = module.AncestryTraversalBudget(**kwargs)
                with self.subTest(code=code), self.assertRaisesRegex(
                    module.VerificationError, code
                ):
                    module.assert_path_absent_in_complete_ancestry(
                        repo, start, "never-present", "OVER", budget=budget
                    )

    def test_ancestry_budget_types_and_closed_ranges_fail_closed(self) -> None:
        defaults = {
            "max_nodes": module.MAX_ANCESTRY_NODES,
            "max_edges": module.MAX_ANCESTRY_EDGES,
            "max_git_queries": module.MAX_ANCESTRY_GIT_QUERIES,
            "max_seconds": module.MAX_ANCESTRY_SECONDS,
        }
        attacks = (
            ("max_nodes", True, "ANCESTRY_NODE_BUDGET_TYPE_INVALID"),
            ("max_edges", 1.0, "ANCESTRY_EDGE_BUDGET_TYPE_INVALID"),
            ("max_git_queries", "8192", "ANCESTRY_GIT_QUERY_BUDGET_TYPE_INVALID"),
            ("max_seconds", 20.0, "ANCESTRY_WALL_TIME_BUDGET_TYPE_INVALID"),
            ("max_nodes", 0, "ANCESTRY_NODE_BUDGET_OUT_OF_RANGE"),
            ("max_edges", 0, "ANCESTRY_EDGE_BUDGET_OUT_OF_RANGE"),
            (
                "max_git_queries",
                module.MAX_ANCESTRY_GIT_QUERIES + 1,
                "ANCESTRY_GIT_QUERY_BUDGET_OUT_OF_RANGE",
            ),
            (
                "max_seconds",
                module.MAX_ANCESTRY_SECONDS + 1,
                "ANCESTRY_WALL_TIME_BUDGET_OUT_OF_RANGE",
            ),
        )
        for name, value, code in attacks:
            values = dict(defaults)
            values[name] = value
            with self.subTest(name=name, value=value), self.assertRaisesRegex(
                module.VerificationError, code
            ):
                module.AncestryTraversalBudget(**values)

    def test_ancestry_wall_time_limit_is_exclusive_at_exact_threshold(self) -> None:
        with mock.patch.object(module.time, "monotonic", side_effect=[100.0, 119.999999]):
            below = module.AncestryTraversalBudget(max_seconds=20)
            self.assertGreater(below.remaining_seconds(), 0)
        with mock.patch.object(module.time, "monotonic", side_effect=[100.0, 120.0]):
            exact = module.AncestryTraversalBudget(max_seconds=20)
            with self.assertRaisesRegex(
                module.VerificationError, "ANCESTRY_WALL_TIME_BUDGET_EXCEEDED"
            ):
                exact.remaining_seconds()

    def test_checkpoint_prior_existence_on_historical_merge_parent_rejects(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "Verifier Test"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "verifier@example.invalid"], check=True)
            (repo / "seed").write_text("seed\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "root"], check=True)
            base = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                stdout=subprocess.PIPE, text=True,
            ).stdout.strip()
            subprocess.run(["git", "-C", str(repo), "checkout", "-qb", "historical"], check=True)
            path = repo / "checkpoint.md"
            path.write_text("historical bytes\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "old existence"], check=True)
            path.unlink()
            subprocess.run(["git", "-C", str(repo), "add", "-u"], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "old removal"], check=True)
            historical = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                stdout=subprocess.PIPE, text=True,
            ).stdout.strip()
            subprocess.run(["git", "-C", str(repo), "checkout", "-qb", "canonical", base], check=True)
            (repo / "canonical").write_text("canonical\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "canonical"], check=True)
            subprocess.run(["git", "-C", str(repo), "merge", "--no-ff", "-qm", "historical merge", historical], check=True)
            path.write_text("new publication bytes\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "claimed event"], check=True)
            event = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                stdout=subprocess.PIPE, text=True,
            ).stdout.strip()
            actual = module.candidate_entry(repo, event, "checkpoint.md")
            record = {
                "scope": "TEST_SCOPE", "cycle": 207, "pr": 138, "head": event,
                "result": "REJECTED", "reason": "TEST_ONLY",
                "operations_commit": event, "checkpoint_path": "checkpoint.md",
                "checkpoint_blob": actual["blob"], "checkpoint_bytes": actual["size"],
            }
            with self.assertRaisesRegex(
                module.VerificationError, "CHECKPOINT_PATH_PREVIOUSLY_EXISTED"
            ):
                module.validate_scoped_evidence_provenance(
                    repo, [record], "NEGATIVE_EVIDENCE", {event}
                )

    def test_operations_history_first_parent_positive_control(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "Verifier Test"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "verifier@example.invalid"], check=True)
            (repo / "seed").write_text("seed\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "base"], check=True)
            (repo / "event").write_text("event\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "event"], check=True)
            event = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                stdout=subprocess.PIPE, text=True,
            ).stdout.strip()
            (repo / "anchor").write_text("anchor\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "anchor"], check=True)
            anchor = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                stdout=subprocess.PIPE, text=True,
            ).stdout.strip()
            self.assertEqual(module.first_parent_prefix(repo, anchor, [event]), [anchor, event])

    def test_operations_history_sibling_origin_rejects(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "Verifier Test"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "verifier@example.invalid"], check=True)
            (repo / "seed").write_text("seed\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "base"], check=True)
            base = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                stdout=subprocess.PIPE, text=True,
            ).stdout.strip()
            subprocess.run(["git", "-C", str(repo), "checkout", "-qb", "canonical"], check=True)
            (repo / "checkpoint").write_text("same bytes\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "canonical event"], check=True)
            canonical = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                stdout=subprocess.PIPE, text=True,
            ).stdout.strip()
            subprocess.run(["git", "-C", str(repo), "checkout", "-qb", "sibling", base], check=True)
            (repo / "checkpoint").write_text("same bytes\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "sibling event"], check=True)
            sibling = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                stdout=subprocess.PIPE, text=True,
            ).stdout.strip()
            subprocess.run(["git", "-C", str(repo), "checkout", "-q", "canonical"], check=True)
            (repo / "anchor").write_text("anchor\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "anchor"], check=True)
            anchor = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                stdout=subprocess.PIPE, text=True,
            ).stdout.strip()
            self.assertNotEqual(canonical, sibling)
            with self.assertRaisesRegex(
                module.VerificationError,
                "OPERATIONS_HISTORY_EVENT_OUTSIDE_CANONICAL_FIRST_PARENT_CHAIN",
            ):
                module.first_parent_prefix(repo, anchor, [sibling])

    def test_operations_history_merge_anchor_rejects(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "Verifier Test"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "verifier@example.invalid"], check=True)
            (repo / "seed").write_text("seed\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "base"], check=True)
            base = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                stdout=subprocess.PIPE, text=True,
            ).stdout.strip()
            subprocess.run(["git", "-C", str(repo), "checkout", "-qb", "left"], check=True)
            (repo / "left").write_text("left\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "left"], check=True)
            left = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                stdout=subprocess.PIPE, text=True,
            ).stdout.strip()
            subprocess.run(["git", "-C", str(repo), "checkout", "-qb", "right", base], check=True)
            (repo / "right").write_text("right\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "right"], check=True)
            subprocess.run(["git", "-C", str(repo), "merge", "--no-ff", "-qm", "merge anchor", left], check=True)
            anchor = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                stdout=subprocess.PIPE, text=True,
            ).stdout.strip()
            with self.assertRaisesRegex(
                module.VerificationError, "OPERATIONS_HISTORY_NONLINEAR_REQUIRED_PREFIX"
            ):
                module.first_parent_prefix(repo, anchor, [left])

    def test_cycle204_pr133_rejection_is_exact_and_predecessor(self) -> None:
        contract = self.contract()
        self.assertEqual(contract["negative_evidence"][-14], {
            "scope": "INTEGRATION_CONTRACT_REVIEW",
            "cycle": 204,
            "pr": 133,
            "head": "707742e32cd9749178ad3465035dcfd559fd7149",
            "result": "REJECTED",
            "reason": "LEDGER_EVENT_PROVENANCE_AND_COMPLETENESS",
            "operations_commit": "e31e8dd329e501361c63afae5d15dab5f2189c78",
            "checkpoint_path": (
                "research/operations/cycles/"
                "20260918T215202Z-cycle204-pr133-ledger-provenance-rejected.md"
            ),
            "checkpoint_blob": "a3c61c26c9b8d66590016d7b620134b0a755dc8f",
            "checkpoint_bytes": 8393,
        })

    def test_cycle206_pr136_rejection_is_exact_and_contiguous(self) -> None:
        contract = self.contract()
        self.assertEqual(contract["negative_evidence"][-12], {
            "scope": "INTEGRATION_CONTRACT_REVIEW",
            "cycle": 206,
            "pr": 136,
            "head": "6ea47150dd3a44678aa0969bc59626ff6dd09e93",
            "result": "REJECTED",
            "reason": "GIT_REPLACEMENT_AND_CHECKPOINT_REINTRODUCTION_AMBIGUITY",
            "operations_commit": "00eb4bdb7c2cba479a6b058a973a6e100e9a38e9",
            "checkpoint_path": (
                "research/operations/cycles/"
                "20260918T231634Z-cycle206-pr136-git-object-provenance-rejected.md"
            ),
            "checkpoint_blob": "3b405ba7fc73993274e2e9a4fabf3a2bc9ac3be9",
            "checkpoint_bytes": 9274,
        })

    def test_cycle207_pr138_rejection_is_exact(self) -> None:
        contract = self.contract()
        self.assertEqual(contract["negative_evidence"][-11], {
            "scope": "INTEGRATION_CONTRACT_REVIEW",
            "cycle": 207,
            "pr": 138,
            "head": "9cda2d7ba8708f5ceaeabaa915ede084028e025e",
            "result": "REJECTED",
            "reason": (
                "REJECT_BOUNDED_CHECKPOINT_TYPE_ANCESTRY_RESOURCE_AND_"
                "LEDGER_COMPLETENESS"
            ),
            "operations_commit": "34f5eecade4eaa98b51a034fbf1b80893a0570a5",
            "checkpoint_path": (
                "research/operations/cycles/"
                "20260919T002743Z-cycle207-pr138-type-resource-ledger-rejected.md"
            ),
            "checkpoint_blob": "8ec423c700b7a40e4740fdbd0c53f651fe16e637",
            "checkpoint_bytes": 9528,
        })

    def test_cycle207_predecessor_omission_duplicate_reorder_and_mutation_reject(self) -> None:
        for mutation in ("omit", "duplicate", "reorder", "mutate"):
            contract = self.contract()
            if mutation == "omit":
                contract["negative_evidence"].pop(-7)
            elif mutation == "duplicate":
                contract["negative_evidence"].append(
                    dict(contract["negative_evidence"][-11])
                )
            elif mutation == "reorder":
                contract["negative_evidence"][-11:-8] = reversed(
                    contract["negative_evidence"][-11:-8]
                )
            else:
                contract["negative_evidence"][-11]["checkpoint_bytes"] += 1
            with self.subTest(mutation=mutation), self.assertRaisesRegex(
                module.VerificationError, "SEMANTIC_LEDGER_MUTATION:negative_evidence"
            ):
                module.validate_contract_shape(contract)

    def test_cycle208_and_cycle209_rejections_are_exact_and_anchor_complete(self) -> None:
        contract = self.contract()
        self.assertEqual(contract["negative_evidence"][-10], {
            "scope": "INTEGRATION_CONTRACT_REVIEW",
            "cycle": 208,
            "pr": 139,
            "head": "e60645f8a8be4a0b9297c7be7c953c90f7424270",
            "result": "REJECTED",
            "reason": "REJECT_BOUNDED_PREDECESSOR_NEGATIVE_EVIDENCE_OMISSION",
            "operations_commit": "2049c0e3546dd899e31240cb7201fead033bdfb2",
            "checkpoint_path": (
                "research/operations/cycles/"
                "20260919T012627Z-cycle208-pr139-cycle207-ledger-omission-rejected.md"
            ),
            "checkpoint_blob": "a3f946f062e6981711d1ddfd2b74b52883e51594",
            "checkpoint_bytes": 9443,
        })
        self.assertEqual(contract["negative_evidence"][-9], {
            "scope": "INTEGRATION_CONTRACT_REVIEW",
            "cycle": 209,
            "pr": 140,
            "head": "cf594ec6e6f867d23bb4b15d487215de5ab495e1",
            "result": "REJECTED",
            "reason": (
                "REJECT_BOUNDED_GIT_DIRECTORY_IDENTITY_CONTINUITY_AND_"
                "PREDECESSOR_NEGATIVE_EVIDENCE_OMISSION"
            ),
            "operations_commit": "497d0242c462e080374114dcb1991bc2b9127f0f",
            "checkpoint_path": (
                "research/operations/cycles/"
                "20260919T015413Z-cycle209-pr140-identity-ledger-rejected.md"
            ),
            "checkpoint_blob": "e5222693711f169eaf049da98f473546a4004340",
            "checkpoint_bytes": 9950,
        })
        self.assertEqual(
            contract["negative_evidence"][-9]["operations_commit"],
            "497d0242c462e080374114dcb1991bc2b9127f0f",
        )

    def test_cycle208_cycle209_omission_duplicate_reorder_and_mutation_reject(self) -> None:
        for index in (-5, -4):
            for mutation in ("omit", "duplicate", "reorder", "mutate"):
                contract = self.contract()
                if mutation == "omit":
                    contract["negative_evidence"].pop(index)
                elif mutation == "duplicate":
                    contract["negative_evidence"].append(
                        dict(contract["negative_evidence"][index])
                    )
                elif mutation == "reorder":
                    contract["negative_evidence"][-9:-6] = reversed(
                        contract["negative_evidence"][-9:-6]
                    )
                else:
                    contract["negative_evidence"][index]["checkpoint_bytes"] += 1
                with self.subTest(index=index, mutation=mutation), self.assertRaises(
                    module.VerificationError
                ):
                    module.validate_contract_shape(contract)

    def test_cycle205_pr135_rejection_is_exact_and_contiguous(self) -> None:
        contract = self.contract()
        self.assertEqual(contract["negative_evidence"][-13], {
            "scope": "INTEGRATION_CONTRACT_REVIEW",
            "cycle": 205,
            "pr": 135,
            "head": "5a9079bcfac1d89339fea760ad1d7ddc550ac843",
            "result": "REJECTED",
            "reason": "REJECT_BOUNDED_PREDECESSOR_NEGATIVE_EVIDENCE_OMISSION",
            "operations_commit": "174309c40ad7c7776728d825eb0540edc7958295",
            "checkpoint_path": (
                "research/operations/cycles/"
                "20260918T221809Z-cycle205-pr135-canonical-event-origin-rejected.md"
            ),
            "checkpoint_blob": "f8dd6946b0c9f9b2f826144f8a301417a2c5c8d5",
            "checkpoint_bytes": 9044,
        })

    def test_cycle205_predecessor_omission_duplicate_and_reorder_reject(self) -> None:
        for mutation in ("omit", "duplicate", "reorder"):
            contract = self.contract()
            if mutation == "omit":
                contract["negative_evidence"].pop(-9)
            elif mutation == "duplicate":
                contract["negative_evidence"].append(
                    dict(contract["negative_evidence"][-13])
                )
            else:
                contract["negative_evidence"][-13:-10] = reversed(
                    contract["negative_evidence"][-13:-10]
                )
            with self.subTest(mutation=mutation), self.assertRaisesRegex(
                module.VerificationError, "SEMANTIC_LEDGER_MUTATION:negative_evidence"
            ):
                module.validate_contract_shape(contract)

    def test_cycle206_predecessor_omission_duplicate_and_reorder_reject(self) -> None:
        for mutation in ("omit", "duplicate", "reorder"):
            contract = self.contract()
            if mutation == "omit":
                contract["negative_evidence"].pop(-8)
            elif mutation == "duplicate":
                contract["negative_evidence"].append(
                    dict(contract["negative_evidence"][-12])
                )
            else:
                contract["negative_evidence"][-12:-9] = reversed(
                    contract["negative_evidence"][-12:-9]
                )
            with self.subTest(mutation=mutation), self.assertRaisesRegex(
                module.VerificationError, "SEMANTIC_LEDGER_MUTATION:negative_evidence"
            ):
                module.validate_contract_shape(contract)

    def test_cycle204_predecessor_duplicate_and_reorder_reject(self) -> None:
        for mutation in ("omit", "duplicate", "reorder"):
            contract = self.contract()
            if mutation == "omit":
                contract["negative_evidence"].pop(-10)
            elif mutation == "duplicate":
                contract["negative_evidence"].append(
                    dict(contract["negative_evidence"][-14])
                )
            else:
                contract["negative_evidence"][-14:-11] = reversed(
                    contract["negative_evidence"][-14:-11]
                )
            with self.subTest(mutation=mutation), self.assertRaisesRegex(
                module.VerificationError, "SEMANTIC_LEDGER_MUTATION:negative_evidence"
            ):
                module.validate_contract_shape(contract)

    def test_cycle203_pr132_rejection_is_exact_and_contiguous(self) -> None:
        contract = self.contract()
        record = contract["negative_evidence"][-15]
        self.assertEqual(record, {
            "scope": "INTEGRATION_CONTRACT_REVIEW",
            "cycle": 203,
            "pr": 132,
            "head": "b7423c2a52aa1ec3427b5a2565dacd2d925048b0",
            "result": "REJECTED",
            "reason": "UNCLOSED_SEMANTIC_FIELDS_AND_EVIDENCE_LEDGER",
            "operations_commit": "5d7abfb106263319c225e979a6cc31404e4c2249",
            "checkpoint_path": (
                "research/operations/cycles/"
                "20260918T212148Z-cycle203-pr132-semantic-closure-rejected.md"
            ),
            "checkpoint_blob": "b8e7b1159ca5387919f5bc1bd472ccfe6feff418",
            "checkpoint_bytes": 8412,
        })

    def test_pr131_scoped_events_bind_exact_publishing_commits(self) -> None:
        contract = self.contract()
        approval = contract["bounded_approvals"][0]
        rejection = contract["negative_evidence"][-16]
        self.assertEqual(
            approval["operations_commit"],
            "b817ab10295e634724e16016132a4ac44f6fba6a",
        )
        self.assertEqual(
            rejection["operations_commit"],
            "9e806834f3e86561143cba092d8d69649c6ec316",
        )

    def test_pr131_scoped_pass_and_rejection_are_both_preserved(self) -> None:
        contract = self.contract()
        approval = contract["bounded_approvals"][0]
        rejection = contract["negative_evidence"][-16]
        self.assertEqual((approval["pr"], rejection["pr"]), (131, 131))
        self.assertEqual((approval["cycle"], rejection["cycle"]), (201, 202))
        self.assertEqual(
            (approval["result"], rejection["result"]),
            ("PASS_BOUNDED_RUNTIME_INVENTORY", "REJECTED"),
        )
        self.assertNotEqual(approval["scope"], rejection["scope"])

    def test_cycle210_rejection_is_exact(self) -> None:
        contract = self.contract()
        self.assertEqual(contract["negative_evidence"][-8], {
            "scope": "INTEGRATION_CONTRACT_REVIEW",
            "cycle": 210,
            "pr": 141,
            "head": "2c3f5171ed4bcbdb64d5e994dac2dbe3763980fb",
            "result": "REJECTED",
            "reason": (
                "REJECT_BOUNDED_GIT_METADATA_CHILD_CONTINUITY_AND_"
                "REPOSITORY_DERIVED_LEDGER_COMPLETENESS"
            ),
            "operations_commit": "4e1e33c90234f5d1f6dd3581ae0bf0cc004a0175",
            "checkpoint_path": (
                "research/operations/cycles/"
                "20260919T022647Z-cycle210-pr141-metadata-ledger-rejected.md"
            ),
            "checkpoint_blob": "efe5f0ed66ebdbd5e2bc138c39888a03347708da",
            "checkpoint_bytes": 9382,
        })
    def test_cycle211_failure_is_exact_and_anchor_complete(self) -> None:
        contract = self.contract()
        self.assertEqual(contract["negative_evidence"][-7], {
            "scope": "INTEGRATION_CONTRACT_REVIEW",
            "cycle": 211,
            "pr": 143,
            "head": "cc5e29b184c2a56f16b87a71e582ebd59b12dc94",
            "result": "FAILED",
            "reason": "FAIL_BOUNDED_CHECKPOINT_SCHEMA_COMPATIBILITY",
            "operations_commit": "4b2a791382d6ba86ad55ff8e8cbf5808d3b7d7c5",
            "checkpoint_path": (
                "research/operations/cycles/"
                "20260919T024348Z-cycle211-pr143-checkpoint-schema-failed.md"
            ),
            "checkpoint_blob": "e694ad93923cb943349c3c6a4b1f65b6f4adc17b",
            "checkpoint_bytes": 6147,
        })

    def test_cycle212_rejection_is_exact_and_anchor_complete(self) -> None:
        contract = self.contract()
        self.assertEqual(contract["negative_evidence"][-6], {
            "scope": "INTEGRATION_CONTRACT_REVIEW",
            "cycle": 212,
            "pr": 145,
            "head": "112d7a7e9e3cc811c380ef4cfc334b34dff5a5e4",
            "result": "REJECTED",
            "reason": "REJECT_BOUNDED_CHECKPOINT_DECLARATION_AND_SNAPSHOT_CLOSURE",
            "operations_commit": "bea06ba6ecc19f384074a770816202c6e3af324c",
            "checkpoint_path": (
                "research/operations/cycles/"
                "20260919T033704Z-cycle212-pr145-declaration-snapshot-rejected.md"
            ),
            "checkpoint_blob": "8715046f0cd287db6eb8ff1f749cec3855c67173",
            "checkpoint_bytes": 7587,
        })
        self.assertEqual(
            contract["negative_evidence"][-6]["operations_commit"],
            "bea06ba6ecc19f384074a770816202c6e3af324c",
        )

    def test_cycle213_rejection_remains_exact(self) -> None:
        contract = self.contract()
        self.assertEqual(contract["negative_evidence"][-5], {
            "scope": "INTEGRATION_CONTRACT_REVIEW",
            "cycle": 213,
            "pr": 147,
            "head": "195cc23d97a5f122a0345ecf7567a9dc36bfbc31",
            "result": "REJECTED",
            "reason": "REJECT_BOUNDED_SNAPSHOT_ATOMICITY_AND_IDENTITY_CLOSURE",
            "operations_commit": "47373303828c0b7491085bcd8504d1e3926c8e2a",
            "checkpoint_path": (
                "research/operations/cycles/"
                "20260919T044627Z-cycle213-pr147-snapshot-closure-rejected.md"
            ),
            "checkpoint_blob": "9a8e6379c495f1d3c816bf3d0f87fac077dad8c3",
            "checkpoint_bytes": 9826,
        })

    def test_cycle214_failure_is_exact_and_anchor_complete(self) -> None:
        contract = self.contract()
        self.assertEqual(contract["negative_evidence"][-4], {
            "scope": "INTEGRATION_CONTRACT_EXECUTION",
            "cycle": 214,
            "pr": 149,
            "head": "ac0264593745fed6a71120c6e1e135bc58bd6fa2",
            "result": "FAILED",
            "reason": "PHASE_UNSCOPED_SNAPSHOT_TIME_BUDGET_EXHAUSTED",
            "operations_commit": "c013f06bca70a093d594cdd8e4d6dfd184391b51",
            "checkpoint_path": (
                "research/operations/cycles/"
                "20260919T051956Z-cycle214-pr149-snapshot-budget-failed.md"
            ),
            "checkpoint_blob": "c465ac0b2e29330702407f63916d3b867640ba36",
            "checkpoint_bytes": 6669,
        })
    def test_cycle215_failure_is_exact_and_anchor_complete(self) -> None:
        contract = self.contract()
        self.assertEqual(contract["negative_evidence"][-3], {
            "scope": "INTEGRATION_CONTRACT_EXECUTION",
            "cycle": 215,
            "pr": 151,
            "head": "9c66cb4c0a0911c19927e6752ec87926e0a92466",
            "result": "FAILED",
            "reason": "PHASE_RUN_AND_GIT_QUERY_INTERVAL_BUDGET_CONFLATION",
            "operations_commit": "40cb4802e7c29edffbb790aee65b2df58decfe12",
            "checkpoint_path": (
                "research/operations/cycles/"
                "20260919T055938Z-cycle215-pr151-phase-run-budget-failed.md"
            ),
            "checkpoint_blob": "d54b72fb3ae3751741df4e1dcf8b8e3386b5a0dc",
            "checkpoint_bytes": 7045,
        })
        self.assertEqual(contract["operations_history_anchor"], {
            "commit": "7f9a9960e8b8ee3d71f9ade5e61cb8571c046ac7",
            "required_lineage": "FIRST_PARENT_ONLY",
            "merge_policy": "REJECT_ANY_MULTIPLE_PARENT_COMMIT_ON_REQUIRED_PREFIX",
            "record_completeness_through_cycle": 217,
        })

    def test_cycle216_failure_is_exact_and_anchor_complete(self) -> None:
        contract = self.contract()
        self.assertEqual(contract["negative_evidence"][-2], {
            "scope": "INTEGRATION_CONTRACT_EXECUTION",
            "cycle": 216,
            "pr": 153,
            "head": "27744d0e847b8915cd6aa108bb041d35ff62697e",
            "result": "FAILED",
            "reason": "REPEATED_PER_PATH_CHECKPOINT_ANCESTRY_QUERY_BUDGET_EXHAUSTED",
            "operations_commit": "99dd2e9a0be2d9e7ab1f612f6b301bfc5941e8e3",
            "checkpoint_path": (
                "research/operations/cycles/"
                "20260919T062616Z-cycle216-pr153-query-index-failed.md"
            ),
            "checkpoint_blob": "78ed95b1dcd10221441f8c8f2076adb9a781d24d",
            "checkpoint_bytes": 6708,
        })

    def test_cycle217_legacy_prefix_failure_is_exact_and_anchor_complete(self) -> None:
        contract = self.contract()
        self.assertEqual(contract["negative_evidence"][-1], {
            "scope": "INTEGRATION_CONTRACT_EXECUTION",
            "cycle": 217,
            "pr": 155,
            "head": "9dca9922b56110b9e82833879763c44da31ef160",
            "result": "FAILED",
            "reason": "LEGITIMATE_LEGACY_PREFIX_ENTRY_MISCLASSIFIED_AS_CHECKPOINT",
            "operations_commit": "7f9a9960e8b8ee3d71f9ade5e61cb8571c046ac7",
            "checkpoint_path": (
                "research/operations/cycles/"
                "20260919T073030Z-cycle217-pr155-legacy-prefix-failed.md"
            ),
            "checkpoint_blob": "b540f544a044aa7484121224d45d5487db780ccb",
            "checkpoint_bytes": 7896,
        })

    def test_checkpoint_prefix_index_limits_are_closed(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            for keyword, invalid in (
                ("max_commits", True), ("max_entries", 1.0),
                ("max_paths", "1"), ("max_path_bytes", False),
                ("max_input_bytes", 1.5), ("max_output_bytes", 1.5),
                ("max_retained_bytes", "2"),
                ("max_git_queries", True), ("max_depth", 2.0),
                ("max_seconds", "20"),
            ):
                with self.subTest(keyword=keyword), self.assertRaisesRegex(
                    module.VerificationError, "CHECKPOINT_INDEX_LIMIT_TYPE_INVALID"
                ):
                    module.CheckpointPrefixIndex(repo, **{keyword: invalid})
            for keyword, invalid in (
                ("max_commits", 0),
                ("max_entries", module.MAX_CHECKPOINT_INDEX_ENTRIES + 1),
                ("max_paths", module.MAX_CHECKPOINT_INDEX_PATHS + 1),
                ("max_path_bytes", module.MAX_CHECKPOINT_INDEX_PATH_BYTES + 1),
                ("max_input_bytes", module.MAX_CHECKPOINT_INDEX_INPUT_BYTES + 1),
                ("max_output_bytes", module.MAX_CHECKPOINT_INDEX_OUTPUT_BYTES + 1),
                ("max_retained_bytes", module.MAX_CHECKPOINT_INDEX_RETAINED_BYTES + 1),
                ("max_git_queries", module.MAX_CHECKPOINT_INDEX_GIT_QUERIES + 1),
                ("max_depth", module.MAX_CHECKPOINT_INDEX_DEPTH + 1),
                ("max_seconds", module.MAX_CHECKPOINT_INDEX_SECONDS + 1),
            ):
                with self.subTest(keyword=keyword), self.assertRaisesRegex(
                    module.VerificationError, "CHECKPOINT_INDEX_LIMIT_OUT_OF_RANGE"
                ):
                    module.CheckpointPrefixIndex(repo, **{keyword: invalid})

    def test_checkpoint_prefix_index_is_per_commit_copy_safe_and_single_query(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "Index Test"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "index@example.invalid"], check=True)
            path = repo / "research" / "operations" / "cycles" / "20260919T000000Z-cycle1-pr1-a.md"
            path.parent.mkdir(parents=True)
            path.write_text("one\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "one"], check=True)
            first = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                                   stdout=subprocess.PIPE, text=True).stdout.strip()
            path2 = path.with_name("20260919T000001Z-cycle2-pr2-b.md")
            path2.write_text("two\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "two"], check=True)
            second = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                                    stdout=subprocess.PIPE, text=True).stdout.strip()
            index = module.CheckpointPrefixIndex(repo)
            with mock.patch.multiple(
                 module,
                 LEGACY_PREFIX_BASELINE_COUNT=0,
                 LEGACY_PREFIX_BASELINE_SHA256=module._legacy_prefix_baseline_digest(()),
                 CHECKPOINT_CONTAINER_BASELINE_COUNT=0,
                 CHECKPOINT_CONTAINER_BASELINE_SHA256=(
                     module._checkpoint_container_baseline_digest(())
                 ),
            ), \
                 mock.patch.object(module, "run_git", wraps=module.run_git) as run_git:
                index.prime(
                    (second, first),
                    {second: (first,), first: ()},
                    {"nodes": 2, "edges": 1, "git_queries": 0, "limits": {}},
                )
                first_values = index.entries_for_commit(first)
                again = index.entries_for_commit(first)
                second_values = index.entries_for_commit(second)
            self.assertEqual(run_git.call_count, 2)
            self.assertEqual(first_values, again)
            self.assertEqual(len(first_values), 1)
            self.assertEqual(len(second_values), 2)
            mutated = index.entry(second, str(path2.relative_to(repo)))
            assert mutated is not None
            mutated["blob"] = "0" * 40
            self.assertNotEqual(index.entry(second, str(path2.relative_to(repo)))["blob"], "0" * 40)
            receipt = index.receipt()
            self.assertEqual(receipt["commit_count"], 2)
            self.assertEqual(receipt["git_queries"], 2)
            self.assertRegex(receipt["sha256"], r"^[0-9a-f]{64}$")

    def test_checkpoint_prefix_index_rejects_malformed_and_confused_records(self) -> None:
        repo = Path(".").resolve()
        commit = "1" * 40
        name = b"20260919T000000Z-cycle1-pr1-a.md"
        blob = "2" * 40
        valid_tree = b"100644 " + name + b"\0" + bytes.fromhex(blob)
        def batch(tree: bytes, *, kind: bytes = b"tree", suffix: bytes = b"\n") -> bytes:
            return (b"3" * 40 + b" " + kind + b" "
                    + str(len(tree)).encode("ascii") + b"\n" + tree + suffix)
        attacks = (
            ([batch(valid_tree, suffix=b"")], "CONTENT_TRUNCATED"),
            ([batch(valid_tree, kind=b"blob")], "PREFIX_OBJECT_NOT_TREE"),
            ([batch(b"120000 " + name + b"\0" + bytes.fromhex(blob))], "MODE_CONFUSION"),
            ([batch(b"100644 bad\\name.md\0" + bytes.fromhex(blob))], "PATH_UNSAFE"),
            ([
                batch(b"100644 unexpected.md\0" + bytes.fromhex(blob)),
                (blob + " blob 1\n").encode("ascii"),
            ], "LEGACY_BASELINE_MISMATCH"),
            ([batch(valid_tree), (blob + " tree 1\n").encode("ascii")], "OBJECT_TYPE_CONFUSION"),
            ([(commit + ":" + module.CHECKPOINT_PREFIX.rstrip("/")
               + " missing\n").encode("ascii")], "EXPECTED_PREFIX_MISSING"),
        )
        for responses, code in attacks:
            with self.subTest(code=code), \
                 mock.patch.multiple(
                     module,
                     LEGACY_PREFIX_BASELINE_COUNT=0,
                     LEGACY_PREFIX_BASELINE_SHA256=(
                         module._legacy_prefix_baseline_digest(())
                     ),
                     CHECKPOINT_CONTAINER_BASELINE_COUNT=0,
                     CHECKPOINT_CONTAINER_BASELINE_SHA256=(
                         module._checkpoint_container_baseline_digest(())
                     ),
                 ), \
                 mock.patch.object(module, "run_git", side_effect=responses):
                index = module.CheckpointPrefixIndex(repo)
                with self.assertRaisesRegex(module.VerificationError, code):
                    index.prime(
                        (commit,), {commit: ()},
                        {"nodes": 1, "edges": 0, "git_queries": 0, "limits": {}},
                    )

    def test_checkpoint_prefix_index_exact_boundary_and_one_over(self) -> None:
        repo = Path(".").resolve()
        commit = "3" * 40
        blob = "4" * 40
        name = b"20260919T000000Z-cycle1-pr1-a.md"
        tree = b"100644 " + name + b"\0" + bytes.fromhex(blob)
        record = b"6" * 40 + b" tree " + str(len(tree)).encode() + b"\n" + tree + b"\n"
        objects = (blob + " blob 1\n").encode("ascii")
        request_bytes = len((commit + ":" + module.CHECKPOINT_PREFIX.rstrip("/") + "\n").encode()) + len((blob + "\n").encode())
        with mock.patch.multiple(
             module,
             LEGACY_PREFIX_BASELINE_COUNT=0,
             LEGACY_PREFIX_BASELINE_SHA256=module._legacy_prefix_baseline_digest(()),
             CHECKPOINT_CONTAINER_BASELINE_COUNT=0,
             CHECKPOINT_CONTAINER_BASELINE_SHA256=(
                 module._checkpoint_container_baseline_digest(())
             ),
        ), \
             mock.patch.object(module, "run_git", side_effect=[record, objects]):
            index = module.CheckpointPrefixIndex(
                repo, max_commits=1, max_entries=1, max_paths=1,
                max_input_bytes=request_bytes,
                max_output_bytes=len(record) + len(objects), max_retained_bytes=256,
                max_git_queries=2,
            )
            index.prime(
                (commit,), {commit: ()},
                {"nodes": 1, "edges": 0, "git_queries": 0, "limits": {}},
            )
            self.assertEqual(len(index.entries_for_commit(commit)), 1)
            with self.assertRaisesRegex(module.VerificationError, "WRONG_COMMIT_REUSE"):
                index.entries_for_commit("5" * 40)
        with mock.patch.multiple(
             module,
             LEGACY_PREFIX_BASELINE_COUNT=0,
             LEGACY_PREFIX_BASELINE_SHA256=module._legacy_prefix_baseline_digest(()),
             CHECKPOINT_CONTAINER_BASELINE_COUNT=0,
             CHECKPOINT_CONTAINER_BASELINE_SHA256=(
                 module._checkpoint_container_baseline_digest(())
             ),
        ), \
             mock.patch.object(module, "run_git", return_value=record):
            index = module.CheckpointPrefixIndex(
                repo, max_commits=1, max_entries=1, max_paths=1,
                max_input_bytes=request_bytes,
                max_output_bytes=len(record) - 1, max_retained_bytes=256,
                max_git_queries=2,
            )
            with self.assertRaisesRegex(module.VerificationError, "OUTPUT_BYTE_BUDGET_EXCEEDED"):
                index.prime(
                    (commit,), {commit: ()},
                    {"nodes": 1, "edges": 0, "git_queries": 0, "limits": {}},
                )

    def test_cycle217_legacy_prefix_false_positive_is_closed_by_exact_projection(self) -> None:
        intro = "0" * 40
        anchor = "1" * 40
        checkpoint_blob = "2" * 40
        legacy_path = (
            module.CHECKPOINT_PREFIX
            + "2026-09-10T095711Z-principal-investigator-cycle.md"
        )
        legacy_blob = "5d0c8742d090df829dbb5fa399304bdc939ce532"
        legacy_size = 39653
        legacy_baseline = ((
            legacy_path, "100644", "blob", legacy_blob, legacy_size,
        ),)
        self.assertIsNone(module.CHECKPOINT_PATH.fullmatch(legacy_path))
        checkpoint_name = b"20260919T073030Z-cycle217-pr155-legacy-prefix-failed.md"
        legacy_name = legacy_path.removeprefix(module.CHECKPOINT_PREFIX).encode("utf-8")
        legacy_record = b"100644 " + legacy_name + b"\0" + bytes.fromhex(legacy_blob)
        checkpoint_record = b"100644 " + checkpoint_name + b"\0" + bytes.fromhex(checkpoint_blob)

        def tree_record(tree: bytes) -> bytes:
            return b"3" * 40 + b" tree " + str(len(tree)).encode() + b"\n" + tree + b"\n"

        trees = tree_record(legacy_record + checkpoint_record) + tree_record(legacy_record)
        blobs = sorted(((legacy_blob, legacy_size), (checkpoint_blob, 7)))
        objects = b"".join(
            (blob + " blob " + str(size) + "\n").encode("ascii")
            for blob, size in blobs
        )
        with mock.patch.multiple(
            module,
            LEGACY_PREFIX_BASELINE_COUNT=1,
            LEGACY_PREFIX_BASELINE_SHA256=(
                module._legacy_prefix_baseline_digest(legacy_baseline)
            ),
            CHECKPOINT_CONTAINER_BASELINE_COUNT=0,
            CHECKPOINT_CONTAINER_BASELINE_SHA256=(
                module._checkpoint_container_baseline_digest(())
            ),
        ), mock.patch.object(module, "run_git", side_effect=[trees, objects]):
            index = module.CheckpointPrefixIndex(Path(".").resolve())
            index.prime(
                (anchor, intro), {anchor: (intro,), intro: ()},
                {"nodes": 2, "edges": 1, "git_queries": 0, "limits": {}},
            )
        self.assertEqual(len(index.entries_for_commit(anchor)), 2)
        projected = index.checkpoint_entries_for_commit(anchor)
        self.assertEqual(len(projected), 1)
        self.assertEqual(projected[0]["path"], module.CHECKPOINT_PREFIX + checkpoint_name.decode())
        receipt = index.receipt()
        self.assertEqual(
            receipt["legacy_baseline"]["classification"],
            "EXCLUDED_FROM_SEMANTIC_CHECKPOINT_LEDGER",
        )
        self.assertEqual(receipt["git_queries"], 2)

    def test_cycle217_legacy_prefix_identity_and_reintroduction_attacks_reject(self) -> None:
        intro = "3" * 40
        anchor = "4" * 40
        middle = "5" * 40
        path = (
            module.CHECKPOINT_PREFIX
            + "2026-09-10T095711Z-principal-investigator-cycle.md"
        )
        blob = "5d0c8742d090df829dbb5fa399304bdc939ce532"
        size = 39653
        baseline = ((path, "100644", "blob", blob, size),)
        name = path.removeprefix(module.CHECKPOINT_PREFIX).encode("utf-8")
        legacy = b"100644 " + name + b"\0" + bytes.fromhex(blob)

        def record(tree: bytes) -> bytes:
            return b"6" * 40 + b" tree " + str(len(tree)).encode() + b"\n" + tree + b"\n"

        with self.subTest("identity"), mock.patch.multiple(
            module,
            LEGACY_PREFIX_BASELINE_COUNT=1,
            LEGACY_PREFIX_BASELINE_SHA256=module._legacy_prefix_baseline_digest(baseline),
            CHECKPOINT_CONTAINER_BASELINE_COUNT=0,
            CHECKPOINT_CONTAINER_BASELINE_SHA256=(
                module._checkpoint_container_baseline_digest(())
            ),
        ), mock.patch.object(
            module, "run_git", side_effect=[record(legacy), (blob + " blob " + str(size + 1) + "\n").encode()]
        ):
            with self.assertRaisesRegex(module.VerificationError, "LEGACY_BASELINE_MISMATCH"):
                module.CheckpointPrefixIndex(Path(".").resolve()).prime(
                    (intro,), {intro: ()},
                    {"nodes": 1, "edges": 0, "git_queries": 0, "limits": {}},
                )

        trees = record(legacy) + record(b"") + record(legacy)
        objects = (blob + " blob " + str(size) + "\n").encode()
        with self.subTest("reintroduction"), mock.patch.multiple(
            module,
            LEGACY_PREFIX_BASELINE_COUNT=1,
            LEGACY_PREFIX_BASELINE_SHA256=module._legacy_prefix_baseline_digest(baseline),
            CHECKPOINT_CONTAINER_BASELINE_COUNT=0,
            CHECKPOINT_CONTAINER_BASELINE_SHA256=(
                module._checkpoint_container_baseline_digest(())
            ),
        ), mock.patch.object(
            module, "run_git", side_effect=[trees, objects]
        ):
            with self.assertRaisesRegex(module.VerificationError, "UNEXPECTED_REMOVAL"):
                module.CheckpointPrefixIndex(Path(".").resolve()).prime(
                    (anchor, middle, intro),
                    {anchor: (middle,), middle: (intro,), intro: ()},
                    {"nodes": 3, "edges": 2, "git_queries": 0, "limits": {}},
                )

    def test_cycle218_unknown_direct_legacy_addition_rejects(self) -> None:
        commit = "7" * 40
        blob = "8" * 40
        tree = b"100644 unknown.md\0" + bytes.fromhex(blob)
        record = b"9" * 40 + b" tree " + str(len(tree)).encode() + b"\n" + tree + b"\n"
        objects = (blob + " blob 1\n").encode()
        with mock.patch.multiple(
            module,
            LEGACY_PREFIX_BASELINE_COUNT=0,
            LEGACY_PREFIX_BASELINE_SHA256=module._legacy_prefix_baseline_digest(()),
            CHECKPOINT_CONTAINER_BASELINE_COUNT=0,
            CHECKPOINT_CONTAINER_BASELINE_SHA256=(
                module._checkpoint_container_baseline_digest(())
            ),
        ), mock.patch.object(module, "run_git", side_effect=[record, objects]):
            with self.assertRaisesRegex(module.VerificationError, "LEGACY_BASELINE_MISMATCH"):
                module.CheckpointPrefixIndex(Path(".").resolve()).prime(
                    (commit,), {commit: ()},
                    {"nodes": 1, "edges": 0, "git_queries": 0, "limits": {}},
                )

    def test_cycle218_container_identity_mode_and_type_attacks_reject(self) -> None:
        commit = "a" * 40
        path = module.CHECKPOINT_PREFIX + "20260911T092334Z-cycle25-artifacts"
        name = path.removeprefix(module.CHECKPOINT_PREFIX).encode()
        tree_oid = "b" * 40
        baseline = ((path, "040000", "tree", tree_oid, 7),)

        def record(mode: bytes, oid: str) -> bytes:
            raw = mode + b" " + name + b"\0" + bytes.fromhex(oid)
            return b"c" * 40 + b" tree " + str(len(raw)).encode() + b"\n" + raw + b"\n"

        baseline_patches = {
            "LEGACY_PREFIX_BASELINE_COUNT": 0,
            "LEGACY_PREFIX_BASELINE_SHA256": module._legacy_prefix_baseline_digest(()),
            "CHECKPOINT_CONTAINER_BASELINE_COUNT": 1,
            "CHECKPOINT_CONTAINER_BASELINE_SHA256": (
                module._checkpoint_container_baseline_digest(baseline)
            ),
        }
        substituted = "d" * 40
        with self.subTest("subtree_oid"), mock.patch.multiple(
            module, **baseline_patches
        ), mock.patch.object(
            module, "run_git",
            side_effect=[record(b"40000", substituted),
                         (substituted + " tree 7\n").encode()],
        ):
            with self.assertRaisesRegex(module.VerificationError, "CONTAINER_BASELINE_MISMATCH"):
                module.CheckpointPrefixIndex(Path(".").resolve()).prime(
                    (commit,), {commit: ()},
                    {"nodes": 1, "edges": 0, "git_queries": 0, "limits": {}},
                )
        with self.subTest("tree_to_blob_mode"), mock.patch.multiple(
            module, **baseline_patches
        ), mock.patch.object(
            module, "run_git",
            side_effect=[record(b"100644", tree_oid),
                         (tree_oid + " blob 7\n").encode()],
        ):
            with self.assertRaisesRegex(module.VerificationError, "CONTAINER_MODE_CONFUSION"):
                module.CheckpointPrefixIndex(Path(".").resolve()).prime(
                    (commit,), {commit: ()},
                    {"nodes": 1, "edges": 0, "git_queries": 0, "limits": {}},
                )
        with self.subTest("tree_object_reported_blob"), mock.patch.multiple(
            module, **baseline_patches
        ), mock.patch.object(
            module, "run_git",
            side_effect=[record(b"40000", tree_oid),
                         (tree_oid + " blob 7\n").encode()],
        ):
            with self.assertRaisesRegex(module.VerificationError, "OBJECT_TYPE_CONFUSION"):
                module.CheckpointPrefixIndex(Path(".").resolve()).prime(
                    (commit,), {commit: ()},
                    {"nodes": 1, "edges": 0, "git_queries": 0, "limits": {}},
                )

    def test_cycle217_pr154_time_budget_failure_remains_reproduced(self) -> None:
        index = module.CheckpointPrefixIndex(Path(".").resolve())
        index.started = 0.0
        with mock.patch.object(module.time, "monotonic", return_value=20.0), \
             self.assertRaisesRegex(module.VerificationError, "CHECKPOINT_INDEX_TIME_BUDGET_EXCEEDED"):
            index._remaining_seconds()

    def test_snapshot_phase_budget_types_and_ranges_are_closed(self) -> None:
        for keyword, invalid in (
            ("max_construction_seconds", True),
            ("max_identity_recheck_seconds", 1.0),
            ("max_git_query_interval_seconds", "20"),
            ("max_aggregate_seconds", False),
            ("max_entries", 1.0),
            ("max_git_queries", "1"),
            ("max_git_query_intervals", True),
        ):
            with self.subTest(keyword=keyword, invalid=invalid):
                with self.assertRaisesRegex(
                    module.VerificationError, "GIT_SNAPSHOT_BUDGET_TYPE_INVALID"
                ):
                    module.SnapshotWorkBudget(**{keyword: invalid})
        for keyword, invalid in (
            ("max_construction_seconds", 0),
            ("max_identity_recheck_seconds",
             module.MAX_SNAPSHOT_IDENTITY_RECHECK_SECONDS + 1),
            ("max_git_query_interval_seconds",
             module.MAX_SNAPSHOT_GIT_QUERY_INTERVAL_SECONDS + 1),
            ("max_aggregate_seconds", module.MAX_SNAPSHOT_AGGREGATE_SECONDS + 1),
            ("max_phase_runs", module.MAX_SNAPSHOT_PHASE_RUNS + 1),
            ("max_git_query_intervals",
             module.MAX_SNAPSHOT_GIT_QUERY_INTERVALS + 1),
        ):
            with self.subTest(keyword=keyword, invalid=invalid):
                with self.assertRaisesRegex(
                    module.VerificationError, "GIT_SNAPSHOT_BUDGET_OUT_OF_RANGE"
                ):
                    module.SnapshotWorkBudget(**{keyword: invalid})

        for query_cap, interval_cap in ((1, 2), (2, 1)):
            with self.subTest(query_cap=query_cap, interval_cap=interval_cap):
                with self.assertRaisesRegex(
                    module.VerificationError,
                    "GIT_SNAPSHOT_QUERY_INTERVAL_LIMIT_MISMATCH",
                ):
                    module.SnapshotWorkBudget(
                        max_git_queries=query_cap,
                        max_git_query_intervals=interval_cap,
                    )

    def test_snapshot_phase_and_aggregate_boundaries_are_exclusive(self) -> None:
        with mock.patch.object(
            module.time, "monotonic", side_effect=[0.0, 19.999]
        ):
            module.SnapshotWorkBudget().check()
        with mock.patch.object(
            module.time, "monotonic", side_effect=[0.0, 20.0]
        ), self.assertRaisesRegex(
            module.VerificationError,
            "GIT_SNAPSHOT_PHASE_TIME_BUDGET_EXCEEDED:construction",
        ):
            module.SnapshotWorkBudget().check()
        with mock.patch.object(
            module.time, "monotonic", side_effect=[0.0, 1.0, 60.0]
        ), self.assertRaisesRegex(
            module.VerificationError, "GIT_SNAPSHOT_AGGREGATE_TIME_BUDGET_EXCEEDED"
        ):
            budget = module.SnapshotWorkBudget()
            budget.begin_git_query_interval()
            budget.check()

    def test_snapshot_phase_counters_are_deterministic(self) -> None:
        with mock.patch.object(
            module.time, "monotonic",
            side_effect=[0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6],
        ):
            budget = module.SnapshotWorkBudget()
            budget.observe_entry(is_file=True, byte_count=7)
            budget.begin_phase("identity_recheck")
            budget.observe_entry(is_file=False)
            budget.begin_git_query_interval()
            budget.observe_git_query()
            receipt = budget.receipt()
        self.assertEqual(receipt["entries"], 2)
        self.assertEqual(receipt["files"], 1)
        self.assertEqual(receipt["bytes"], 7)
        self.assertEqual(receipt["git_queries"], 1)
        self.assertEqual(receipt["git_query_intervals"], 1)
        self.assertEqual(receipt["phase_runs"], {
            "construction": 1,
            "identity_recheck": 1,
            "git_query_interval": 1,
        })
        self.assertEqual(
            receipt["limits"]["wall_time_semantics"],
            "PHASE_AND_AGGREGATE_EXCLUSIVE_ELAPSED_LT_LIMIT",
        )

    def test_query_intervals_are_separate_from_semantic_phase_runs(self) -> None:
        budget = module.SnapshotWorkBudget(
            max_git_queries=3,
            max_git_query_intervals=3,
        )
        for _ in range(3):
            budget.begin_git_query_interval()
            budget.observe_git_query()
        receipt = budget.receipt()
        self.assertEqual(receipt["git_query_intervals"], 3)
        self.assertEqual(receipt["git_queries"], 3)
        self.assertEqual(receipt["phase_runs"]["git_query_interval"], 1)
        with self.assertRaisesRegex(
            module.VerificationError,
            "GIT_SNAPSHOT_GIT_QUERY_INTERVAL_BUDGET_EXCEEDED",
        ):
            budget.begin_git_query_interval()

    def test_query_interval_must_observe_exactly_one_query(self) -> None:
        budget = module.SnapshotWorkBudget(
            max_git_queries=2,
            max_git_query_intervals=2,
        )
        budget.begin_git_query_interval()
        budget.observe_git_query()
        budget.begin_git_query_interval()
        budget.observe_git_query()
        with self.assertRaisesRegex(
            module.VerificationError,
            "GIT_SNAPSHOT_QUERY_INTERVAL_ACCOUNTING_MISMATCH",
        ):
            budget.observe_git_query()

    def test_phase_run_boundary_is_exclusive_and_independent(self) -> None:
        budget = module.SnapshotWorkBudget(max_phase_runs=1)
        budget.begin_phase("identity_recheck")
        with self.assertRaisesRegex(
            module.VerificationError,
            "GIT_SNAPSHOT_PHASE_RUN_BUDGET_EXCEEDED:identity_recheck",
        ):
            budget.begin_phase("identity_recheck")
        with self.assertRaisesRegex(
            module.VerificationError,
            "GIT_SNAPSHOT_QUERY_INTERVAL_ENTRYPOINT_REQUIRED",
        ):
            budget.begin_phase("git_query_interval")

    def test_private_snapshot_mutation_between_phases_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory) / "repo"
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            with self.assertRaisesRegex(
                module.VerificationError, "GIT_SNAPSHOT_IDENTITY_CHANGED"
            ):
                with module.stable_git_directory(repo) as binding:
                    assert binding.query_git_dir is not None
                    config = binding.query_git_dir / "config"
                    original = config.read_bytes()
                    config.chmod(0o600)
                    config.write_bytes(original + b"\n# benign mutation\n")
                    config.write_bytes(original)
                    config.chmod(0o400)

    def test_object_graph_metadata_is_checked_only_in_bound_snapshot(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory) / "repo"
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            with module.stable_git_directory(repo) as binding:
                live = repo / ".git" / "objects" / "info" / "alternates"
                live.parent.mkdir(parents=True, exist_ok=True)
                live.write_text("/forged/live/object/store\n", encoding="utf-8")
                original_lstat = module.os.lstat

                def reject_live_git_reads(path: object, *args: object, **kwargs: object):
                    value = Path(path) if isinstance(path, (str, os.PathLike)) else None
                    if value is not None and (value == repo / ".git" or repo / ".git" in value.parents):
                        raise AssertionError("post-snapshot live .git read")
                    return original_lstat(path, *args, **kwargs)

                with mock.patch.object(module.os, "lstat", side_effect=reject_live_git_reads):
                    receipt = module.validate_git_object_graph_controls(repo)
                self.assertEqual(receipt["alternate_object_stores"], "ABSENT")
                self.assertEqual(
                    receipt["git_directory_identity"]
                    ["forbidden_resolution_metadata"]["objects/info/alternates"],
                    "ABSENT_OR_EMPTY_IN_QUERY_SNAPSHOT",
                )

    def test_snapshot_construction_rejects_byte_overflow_before_read(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source"
            destination = Path(directory) / "destination"
            source.mkdir()
            (source / "object").write_bytes(b"x")
            with mock.patch.object(module, "MAX_SNAPSHOT_BYTES", 0), mock.patch.object(
                module.os, "read", wraps=module.os.read
            ) as reader, self.assertRaisesRegex(
                module.VerificationError, "GIT_SNAPSHOT_BYTE_BUDGET_EXCEEDED"
            ):
                source_fd = os.open(source, os.O_RDONLY | os.O_DIRECTORY)
                try:
                    module.StableGitDirectory._bounded_snapshot_copy(
                        source_fd, destination, module.SnapshotWorkBudget()
                    )
                finally:
                    os.close(source_fd)
            reader.assert_not_called()

    def test_snapshot_copy_uses_retained_source_descriptor_not_replaced_path(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source"
            replacement = root / "replacement"
            destination = root / "destination"
            source.mkdir()
            (source / "config").write_bytes(b"original\n")
            source_fd = os.open(source, os.O_RDONLY | os.O_DIRECTORY)
            source.rename(root / "opened-source")
            replacement.mkdir()
            (replacement / "config").write_bytes(b"attacker\n")
            replacement.rename(source)
            try:
                module.StableGitDirectory._bounded_snapshot_copy(
                    source_fd, destination, module.SnapshotWorkBudget()
                )
            finally:
                os.close(source_fd)
            self.assertEqual((destination / "config").read_bytes(), b"original\n")

    def test_source_hardlink_is_rejected_before_snapshot_acceptance(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory) / "repo"
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            os.link(repo / ".git" / "config", repo / ".git" / "config.alias")
            with self.assertRaisesRegex(
                module.VerificationError, "GIT_SNAPSHOT_SOURCE_HARDLINK_REJECTED"
            ):
                module.StableGitDirectory(repo)

    def test_destination_hardlink_is_rejected_before_snapshot_acceptance(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source"
            destination = root / "destination"
            source.mkdir()
            (source / "config").write_bytes(b"original\n")
            real_write = module.os.write
            linked = False

            def write_then_link(fd: int, raw: bytes) -> int:
                nonlocal linked
                written = real_write(fd, raw)
                if not linked:
                    os.link(destination / "config", destination / "config.alias")
                    linked = True
                return written

            source_fd = os.open(source, os.O_RDONLY | os.O_DIRECTORY)
            try:
                with mock.patch.object(
                    module.os, "write", side_effect=write_then_link
                ), self.assertRaisesRegex(
                    module.VerificationError,
                    "GIT_SNAPSHOT_DESTINATION_HARDLINK_REJECTED",
                ):
                    module.StableGitDirectory._bounded_snapshot_copy(
                        source_fd, destination, module.SnapshotWorkBudget()
                    )
            finally:
                os.close(source_fd)

    def test_transient_ref_change_and_restoration_during_query_is_detected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory) / "repo"
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "Verifier Test"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "verifier@example.invalid"], check=True)
            (repo / "base").write_text("base\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "base"], check=True)
            real_run = module.subprocess.run
            with self.assertRaisesRegex(
                module.VerificationError, "GIT_SNAPSHOT_IDENTITY_CHANGED"
            ):
                with module.stable_git_directory(repo) as binding:
                    assert binding.query_git_dir is not None
                    ref = binding.query_git_dir / "refs" / "heads" / "master"
                    original = ref.read_bytes()

                    def transient(*args: object, **kwargs: object):
                        ref.chmod(0o600)
                        ref.write_bytes(b"0" * 40 + b"\n")
                        ref.write_bytes(original)
                        ref.chmod(0o400)
                        return real_run(*args, **kwargs)

                    with mock.patch.object(module.subprocess, "run", side_effect=transient):
                        with self.assertRaisesRegex(
                            module.VerificationError,
                            "GIT_SNAPSHOT_QUERY_INTERVAL_MUTATION",
                        ):
                            module.run_git(repo, "rev-parse", "HEAD")

    def test_query_interval_closes_exact_symbolic_ref_without_scanning_siblings(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory) / "repo"
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            with module.stable_git_directory(repo) as binding:
                assert binding.query_control_roots is not None
                head_target = subprocess.run(
                    ["git", "-C", str(repo), "symbolic-ref", "HEAD"],
                    check=True, stdout=subprocess.PIPE,
                ).stdout.decode("ascii").strip()
                self.assertIn(head_target, binding.query_control_roots)
                self.assertIn("refs/replace", binding.query_control_roots)
                self.assertNotIn("refs", binding.query_control_roots)

    def test_snapshot_failure_removes_partial_private_copy(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory) / "repo"
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            snapshot_root = Path(directory) / "forced-snapshot-root"

            def partial_then_fail(
                source_fd: int, destination: Path, budget: object
            ) -> dict[str, object]:
                destination.mkdir(parents=True)
                (destination / "partial").write_bytes(b"partial")
                raise module.VerificationError("GIT_SNAPSHOT_ENTRY_BUDGET_EXCEEDED")

            with mock.patch.object(
                module.tempfile, "mkdtemp", return_value=str(snapshot_root)
            ), mock.patch.object(
                module.StableGitDirectory,
                "_bounded_snapshot_copy",
                side_effect=partial_then_fail,
            ), self.assertRaisesRegex(
                module.VerificationError, "GIT_SNAPSHOT_ENTRY_BUDGET_EXCEEDED"
            ):
                module.StableGitDirectory(repo)
            self.assertFalse(snapshot_root.exists())

    def test_repository_derived_ledger_rejects_undeclared_middle_checkpoint(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory) / "repo"
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "Verifier Test"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "verifier@example.invalid"], check=True)
            (repo / "base").write_text("base\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "base"], check=True)
            for cycle in range(197, 211):
                pr = cycle + 1000
                cycle_id = f"20260919T{cycle:06d}Z-cycle{cycle}-pr{pr}-derived-test-rejected"
                path = repo / module.CHECKPOINT_PREFIX / f"{cycle_id}.md"
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(
                    f"# Cycle {cycle} — PR #{pr} derived test\n\n"
                    f"- Cycle ID: `{cycle_id}`\n"
                    "- Overall verdict: `REJECT_BOUNDED_TEST`\n"
                    f"- Frozen head: `{'a' * 40}`\n",
                    encoding="utf-8",
                )
                subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
                subprocess.run(["git", "-C", str(repo), "commit", "-qm", f"cycle {cycle}"], check=True)
            anchor = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                stdout=subprocess.PIPE, text=True,
            ).stdout.strip()
            with module.stable_git_directory(repo):
                derived = module.derive_operations_checkpoint_ledger(
                    repo, anchor, 210
                )["records"]
            authored = [
                {
                    **event,
                    "scope": "INTEGRATION_CONTRACT_REVIEW",
                    "result": "REJECTED",
                    "reason": "REJECT_BOUNDED_TEST",
                }
                for event in derived if event["cycle"] != 203
            ]
            with self.assertRaisesRegex(
                module.VerificationError, "DERIVED_CHECKPOINT_LEDGER_CARDINALITY:203"
            ):
                module.validate_derived_checkpoint_bijection(derived, authored, [])

    def test_checkpoint_cycle_id_compatibility_accepts_exact_legacy_and_full_stem_forms(self) -> None:
        fixtures = (
            (
                "research/operations/cycles/20260918T161810Z-cycle198-pr126-receipt-runtime-rejected.md",
                198, 126,
                [
                    "# Cycle 198 — PR #126 repository verifier receipt/runtime rejection",
                    "- Cycle ID: `20260918T161810Z-cycle198`",
                    "- Candidate: Draft PR #126, `42ae406bb23c7656b8e840506802e67de128053a`",
                ],
            ),
            (
                "research/operations/cycles/20260918T172525Z-cycle199-pr128-runtime-compatibility-rejected.md",
                199, 128,
                [
                    "# Cycle 199 — PR #128 runtime compatibility contract rejection",
                    "- Cycle ID: `20260918T172525Z-cycle199`",
                    "- Final candidate: Draft PR #128, `dbfee8f04f26d95c11dbf25898f78f37ab85246e`",
                ],
            ),
            (
                "research/operations/cycles/20260918T181929Z-cycle200-pr130-bootstrap-inventory-rejected.md",
                200, 130,
                [
                    "# Cycle 200 — PR #130 bootstrap alias inventory rejection",
                    "- Cycle ID: `20260918T181929Z-cycle200`",
                    "- Final candidate: Draft PR #130, `1c23088f5db47ff9cb3ff413d7134fd09dcbbdfb`",
                ],
            ),
            (
                "research/operations/cycles/20260919T024348Z-cycle211-pr143-checkpoint-schema-failed.md",
                211, 143,
                [
                    "# Cycle 211 — repository-derived ledger recovery execution failure",
                    "- Cycle ID: `20260919T024348Z-cycle211-pr143-checkpoint-schema-failed`",
                    "- Single recovery candidate: draft PR #143, head `cc5e29b184c2a56f16b87a71e582ebd59b12dc94`",
                ],
            ),
        )
        for path, cycle, pr, lines in fixtures:
            with self.subTest(path=path):
                module._validate_checkpoint_cycle_id_and_pr(path, lines, cycle, pr)

    def test_checkpoint_cycle_id_and_declared_pr_confusions_fail_closed(self) -> None:
        base_path = (
            "research/operations/cycles/"
            "20260918T161810Z-cycle198-pr126-receipt-runtime-rejected.md"
        )
        valid_heading = "# Cycle 198 — PR #126 repository verifier rejection"
        cases = (
            (
                base_path,
                [valid_heading, "- Cycle ID: `20260918T161810Z-cycle198-extra`",
                 "- Candidate: Draft PR #126, head"],
                "SCOPED_CHECKPOINT_CYCLE_ID_MISMATCH",
            ),
            (
                base_path,
                [valid_heading, "- Cycle ID: `20260918T161810Z-cycle198`",
                 "- Candidate: Draft PR #127, head"],
                "SCOPED_CHECKPOINT_DECLARED_PR_CONFLICT",
            ),
            (
                base_path.replace("cycle198", "cycle199"),
                [valid_heading, "- Cycle ID: `20260918T161810Z-cycle198`",
                 "- Candidate: Draft PR #126, head"],
                "SCOPED_CHECKPOINT_CYCLE_ID_MISMATCH",
            ),
            (
                base_path,
                [valid_heading, "- Cycle ID: `20260918T161810Z-cycle198x`",
                 "- Candidate: Draft PR #126, head"],
                "SCOPED_CHECKPOINT_CYCLE_ID_MISMATCH",
            ),
            (
                base_path,
                [valid_heading, "- Cycle ID: `２０２６０９１８T１６１８１０Z-cycle１９８`",
                 "- Candidate: Draft PR #126, head"],
                "SCOPED_CHECKPOINT_CYCLE_ID_MISMATCH",
            ),
            (
                base_path,
                [valid_heading, "- Cycle ID: `20260918T161810Z-cycle198`",
                 "- Cycle ID: `20260918T161810Z-cycle198`",
                 "- Candidate: Draft PR #126, head"],
                "SCOPED_CHECKPOINT_CYCLE_ID_SCHEMA_MISMATCH",
            ),
            (
                base_path,
                [valid_heading, "- Candidate: Draft PR #126, head"],
                "SCOPED_CHECKPOINT_CYCLE_ID_SCHEMA_MISMATCH",
            ),
            (
                base_path.replace("pr126", "pr126x"),
                [valid_heading, "- Cycle ID: `20260918T161810Z-cycle198`",
                 "- Candidate: Draft PR #126, head"],
                "SCOPED_CHECKPOINT_PATH_SCHEMA_MISMATCH",
            ),
            (
                base_path.replace("receipt-runtime-rejected", "receipt_runtime_rejected"),
                [valid_heading, "- Cycle ID: `20260918T161810Z-cycle198`",
                 "- Candidate: Draft PR #126, head"],
                "SCOPED_CHECKPOINT_PATH_SCHEMA_MISMATCH",
            ),
            (
                base_path.replace("research/operations/cycles/", "research/operations/cycles/../"),
                [valid_heading, "- Cycle ID: `20260918T161810Z-cycle198`",
                 "- Candidate: Draft PR #126, head"],
                "SCOPED_CHECKPOINT_PATH_SCHEMA_MISMATCH",
            ),
        )
        for path, lines, marker in cases:
            with self.subTest(path=path, marker=marker), self.assertRaisesRegex(
                module.VerificationError, marker
            ):
                match = module.CHECKPOINT_PATH.fullmatch(path)
                cycle = int(match.group("cycle")) if match is not None else 198
                pr = int(match.group("pr")) if match is not None else 126
                module._validate_checkpoint_cycle_id_and_pr(path, lines, cycle, pr)

    def test_checkpoint_declarations_are_aggregated_across_every_family(self) -> None:
        path = (
            "research/operations/cycles/"
            "20260919T024348Z-cycle211-pr143-checkpoint-schema-failed.md"
        )
        base = [
            "# Cycle 211 — repository-derived ledger recovery execution failure",
            "- Cycle ID: `20260919T024348Z-cycle211-pr143-checkpoint-schema-failed`",
            "- Single recovery candidate: draft PR #143, head `cc5e29b`",
        ]
        attacks = (
            ["- Final candidate: Draft PR #999, head"],
            ["- Candidate: Draft PR #999, head"],
            ["# Cycle 211 — shadow PR #999"],
            ["- Final candidate: Draft PR #999, head",
             "- Final candidate: Draft PR #999, second"],
        )
        for extra in attacks:
            with self.subTest(extra=extra), self.assertRaisesRegex(
                module.VerificationError,
                "SCOPED_CHECKPOINT_(?:DECLARATION_FAMILY_DUPLICATE|DECLARED_PR_CONFLICT)",
            ):
                module._validate_checkpoint_cycle_id_and_pr(
                    path, base + extra, 211, 143
                )

    def test_checkpoint_duplicate_and_normalization_ambiguous_labels_reject(self) -> None:
        path = (
            "research/operations/cycles/"
            "20260918T161810Z-cycle198-pr126-receipt-runtime-rejected.md"
        )
        base = [
            "# Cycle 198 — PR #126 repository verifier rejection",
            "- Cycle ID: `20260918T161810Z-cycle198`",
            "- Candidate: Draft PR #126, head",
        ]
        cases = (
            (base + ["- Candidate: Draft PR #126, duplicate"],
             "SCOPED_CHECKPOINT_DECLARATION_FAMILY_DUPLICATE"),
            (base + ["- CANDIDATE: Draft PR #126, case"],
             "SCOPED_CHECKPOINT_DECLARATION_NORMALIZATION_AMBIGUITY"),
            (base + ["- Ｃａｎｄｉｄａｔｅ: Draft PR #126, unicode"],
             "SCOPED_CHECKPOINT_DECLARATION_NON_ASCII_REJECTED"),
            (base + ["-   Candidate: Draft PR #126, whitespace"],
             "SCOPED_CHECKPOINT_DECLARATION_NORMALIZATION_AMBIGUITY"),
            (base + ["- Candidate:\tDraft PR #126, tab"],
             "SCOPED_CHECKPOINT_DECLARATION_CONTROL_CHARACTER_REJECTED"),
        )
        for lines, marker in cases:
            with self.subTest(marker=marker), self.assertRaisesRegex(
                module.VerificationError, marker
            ):
                module._validate_checkpoint_cycle_id_and_pr(path, lines, 198, 126)

    def test_declaration_control_characters_and_hidden_separators_reject(self) -> None:
        path = (
            "research/operations/cycles/"
            "20260918T161810Z-cycle198-pr126-receipt-runtime-rejected.md"
        )
        prefix = [
            "- Cycle ID: `20260918T161810Z-cycle198`",
        ]
        attacks = (
            "-\u200b Candidate: Draft PR #126, hidden-after-dash",
            "- Candidate\u200b: Draft PR #126, hidden-before-colon",
            "\ufeff- Candidate: Draft PR #126, bom",
            "\u2066- Candidate: Draft PR #126, isolate",
            "- Candidate:\u202e Draft PR #126, override",
        )
        for attack in attacks:
            with self.subTest(attack=repr(attack)), self.assertRaisesRegex(
                module.VerificationError,
                "SCOPED_CHECKPOINT_DECLARATION_CONTROL_CHARACTER_REJECTED",
            ):
                module._validate_checkpoint_cycle_id_and_pr(
                    path, prefix + [attack], 198, 126
                )


    def test_forged_github_environment_is_excluded_from_authoritative_receipt(self) -> None:
        names = (
            "GITHUB_REPOSITORY", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT",
            "GITHUB_WORKFLOW_REF", "GITHUB_SHA",
        )
        before = {name: os.environ.get(name) for name in names}
        try:
            for name in names:
                os.environ[name] = "0" * 40 if name == "GITHUB_SHA" else "FORGED"
            first = module.authoritative_run_provenance()
            for name in names:
                os.environ[name] = "SECOND_FORGERY"
            second = module.authoritative_run_provenance()
        finally:
            for name, value in before.items():
                if value is None:
                    os.environ.pop(name, None)
                else:
                    os.environ[name] = value
        self.assertEqual(first, second)
        self.assertEqual(first["classification"], "INFORMATIONAL_ENVIRONMENT_EXCLUDED")
        self.assertEqual(first["authority"], "NONE")
        self.assertNotIn("FORGED", json.dumps(first))

    def test_runtime_closure_contract_is_fail_closed(self) -> None:
        source = VERIFIER.read_text(encoding="utf-8")
        required = (
            "LOADED_RUNTIME_MAP_UNAVAILABLE",
            "LOADED_SHARED_RUNTIME_REQUIRED",
            "NO_FILE_CODE_BEARING_MODULE_REJECTED",
            "CANONICAL_SOURCE_FILE_LOADER_REQUIRED",
            "CPYTHON_SOURCE_ARCHIVE_IDENTITY_MISMATCH",
            "EXECUTED_SOURCE_BYTES_MISMATCH",
            "BOOTSTRAP_SOURCE_CHANGED_AFTER_SNAPSHOT",
        )
        for marker in required:
            with self.subTest(marker=marker):
                self.assertIn(marker, source)

    def test_receipt_schema_v2_is_closed_and_non_authenticating(self) -> None:
        self.assertEqual(
            module.authoritative_run_provenance(),
            {
                "classification": "INFORMATIONAL_ENVIRONMENT_EXCLUDED",
                "authority": "NONE",
                "reason": "CALLER_CONTROLLED_GITHUB_ENVIRONMENT_IS_NOT_EXTERNAL_EVIDENCE",
            },
        )
        source = VERIFIER.read_text(encoding="utf-8")
        self.assertIn("project-om-phase1-integration-verification-receipt/v2", source)
        self.assertNotIn('os.environ.get("GITHUB_', source)

    def test_renamed_frozen_inventory_contract_is_closed_sorted_and_typed(self) -> None:
        expected = [dict(item) for item in module.RENAMED_FROZEN_MODULE_INVENTORY_CONTRACT]
        self.assertEqual(
            module.validate_renamed_frozen_module_inventory_contract(expected), expected
        )
        for entry_index, entry in enumerate(expected):
            for key, value in entry.items():
                mutation = [dict(item) for item in expected]
                mutation[entry_index][key] = value + 1 if type(value) is int else value + "-MUTATED"
                with self.subTest(entry=entry_index, key=key), self.assertRaises(
                    module.VerificationError
                ):
                    module.validate_renamed_frozen_module_inventory_contract(mutation)
        attacks = [expected[:-1], list(reversed(expected)), expected + [dict(expected[-1])]]
        for attack in attacks:
            with self.subTest(count=len(attack)), self.assertRaises(module.VerificationError):
                module.validate_renamed_frozen_module_inventory_contract(attack)
        unknown = [dict(item) for item in expected]
        unknown[0]["unexpected"] = True
        with self.assertRaisesRegex(module.VerificationError, "KEY_SET_MISMATCH"):
            module.validate_renamed_frozen_module_inventory_contract(unknown)

    def test_archive_backed_four_entry_inventory_matches_runtime(self) -> None:
        __import__("collections.abc")
        stdlib_root = Path(os.__file__).resolve(strict=True).parent
        paths = {
            str(item["module_source_path"])
            for item in module.RENAMED_FROZEN_MODULE_INVENTORY_CONTRACT
        } | {
            str(item["owner_source_path"])
            for item in module.RENAMED_FROZEN_MODULE_INVENTORY_CONTRACT
        }
        source = {path: (stdlib_root / path).read_bytes() for path in paths}
        observed = [
            module._validate_renamed_frozen_module_entry(
                key, module.sys.modules[key], source, stdlib_root
            )
            for key in module.RENAMED_FROZEN_MODULE_KEYS
        ]
        self.assertEqual(
            observed, [dict(item) for item in module.RENAMED_FROZEN_MODULE_INVENTORY_CONTRACT]
        )

    def test_deepfreeze_transformation_is_exact_and_not_generic(self) -> None:
        policy = module.DEEPFREEZE_SOURCE_FROM_CACHE_NORMALIZATION
        transformed_tuple = module._canonical_code_value((2, 3), "source_from_cache", 7, policy)
        transformed_set = module._canonical_code_value(
            frozenset({2, 3}), "source_from_cache", 7, policy
        )
        self.assertEqual(transformed_tuple, transformed_set)
        self.assertNotEqual(
            module._canonical_code_value((2, 3), "other", 7, policy),
            module._canonical_code_value(frozenset({2, 3}), "other", 7, policy),
        )
        with self.assertRaisesRegex(
            module.VerificationError, "DEEPFREEZE_SOURCE_FROM_CACHE_TRANSFORMATION_MISMATCH"
        ):
            module._canonical_code_value((2, 4), "source_from_cache", 7, policy)

    def test_renamed_frozen_entry_rejects_missing_owner(self) -> None:
        __import__("collections.abc")
        stdlib_root = Path(os.__file__).resolve(strict=True).parent
        source = {path: (stdlib_root / path).read_bytes() for path in (
            "_collections_abc.py", "collections/abc.py",
        )}
        owner = module.sys.modules.pop("collections.abc")
        try:
            with self.assertRaisesRegex(module.VerificationError, "RENAMED_FROZEN_OWNER_MISSING"):
                module._validate_renamed_frozen_module_entry(
                    "_collections_abc", module.sys.modules["_collections_abc"], source, stdlib_root
                )
        finally:
            module.sys.modules["collections.abc"] = owner

    def test_renamed_frozen_entry_rejects_custom_loader_and_undeclared_alias(self) -> None:
        __import__("collections.abc")
        stdlib_root = Path(os.__file__).resolve(strict=True).parent
        source = {path: (stdlib_root / path).read_bytes() for path in (
            "_collections_abc.py", "collections/abc.py",
        )}
        fake = module.types.SimpleNamespace(
            __name__="collections.abc",
            __spec__=module.types.SimpleNamespace(
                name="_collections_abc", origin="frozen", loader=object()
            ),
            __loader__=object(),
            __file__=str(stdlib_root / "_collections_abc.py"),
        )
        with self.assertRaisesRegex(
            module.VerificationError, "RENAMED_FROZEN_SPEC_OR_LOADER_MISMATCH"
        ):
            module._validate_renamed_frozen_module_entry(
                "_collections_abc", fake, source, stdlib_root
            )
        with self.assertRaisesRegex(module.VerificationError, "UNDECLARED_MODULE_ALIAS"):
            module._validate_renamed_frozen_module_entry(
                "undeclared.alias", module.sys.modules["_collections_abc"], source, stdlib_root
            )


if __name__ == "__main__":
    unittest.main()
