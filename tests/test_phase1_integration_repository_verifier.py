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

    def test_nonfinite_json_numbers_fail_closed(self) -> None:
        for literal in (b"NaN", b"Infinity", b"-Infinity"):
            with self.subTest(literal=literal), self.assertRaisesRegex(
                module.VerificationError, "NONFINITE_JSON_NUMBER"
            ):
                module.strict_json(b'{"size":' + literal + b"}")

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

    def test_integration_verifier_contract_identity_is_exact(self) -> None:
        identity = self.contract()["integration_verifier"]["identity"]
        self.assertEqual(
            identity,
            {
                "path": "tools/verify_phase1_integration_mode_contract.py",
                "mode": "100644",
                "blob": "b9b1ded3458b377633fd9a828ab636664cad8ff9",
                "size": 191786,
            },
        )
        self.assertEqual(set(identity), module.IDENTITY_KEYS)

    def test_verifier_identity_mutations_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run(
                ["git", "-C", str(repo), "config", "user.name", "Verifier Test"],
                check=True,
            )
            subprocess.run(
                ["git", "-C", str(repo), "config", "user.email",
                 "verifier@example.invalid"],
                check=True,
            )
            path = repo / "tools" / "verify.py"
            path.parent.mkdir()
            trusted = b"raise SystemExit('repository-bound verifier')\n"
            path.write_bytes(trusted)
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(
                ["git", "-C", str(repo), "commit", "-qm", "bound verifier"],
                check=True,
            )
            head = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD"],
                check=True, stdout=subprocess.PIPE, text=True,
            ).stdout.strip()
            exact = {
                "path": "tools/verify.py",
                "mode": "100644",
                "blob": module.git_blob(trusted),
                "size": len(trusted),
            }
            mutations = (
                ("stale_sha", {"blob": "0" * 40}),
                ("stale_size", {"size": len(trusted) - 1}),
                ("independent_sha_only", {"blob": "1" * 40}),
                ("independent_size_only", {"size": len(trusted) + 1}),
                ("size_string", {"size": str(len(trusted))}),
                ("size_boolean", {"size": True}),
                ("size_same_valued_float_cycle223", {"size": float(len(trusted))}),
                ("size_float", {"size": float(len(trusted)) + 0.5}),
                ("size_negative", {"size": -1}),
                ("size_overflow", {"size": 2 ** 65}),
                ("blob_boolean", {"blob": True}),
                ("blob_integer", {"blob": 1}),
                ("normalized_path", {"path": "tools/./verify.py"}),
                ("control_path", {"path": "tools/verify.py\n"}),
                ("unicode_control_path", {"path": "tools/verify.py\u202e"}),
                ("wrong_path", {"path": "tests/verify.py"}),
                ("wrong_mode", {"mode": "100755"}),
                ("wrong_object_type", {"path": "tools"}),
            )
            for name, mutation in mutations:
                claim = dict(exact)
                claim.update(mutation)
                with self.subTest(name=name), self.assertRaises(
                    module.VerificationError
                ):
                    module.validate_identity(repo, head, claim, "VERIFIER")

    def test_manifest_metadata_claims_are_type_closed(self) -> None:
        metadata = dict(self.contract()["frozen_revisions"]["main"]["manifest"])
        attacks = (
            ("bytes_same_valued_float", "bytes", float(metadata["bytes"])),
            ("bytes_bool", "bytes", True),
            ("bytes_string", "bytes", str(metadata["bytes"])),
            ("bytes_negative", "bytes", -1),
            ("bytes_overflow", "bytes", 2 ** 65),
            ("count_same_valued_float", "blob_count", float(metadata["blob_count"])),
            ("count_bool", "blob_count", True),
            ("count_string", "blob_count", str(metadata["blob_count"])),
            ("count_negative", "blob_count", -1),
            ("count_overflow", "blob_count", 100_001),
            ("path_control", "path", metadata["path"] + "\n"),
            ("blob_bool", "git_blob_sha1", True),
            ("blob_uppercase", "git_blob_sha1", metadata["git_blob_sha1"].upper()),
            ("digest_bool", "sha256", True),
            ("digest_short", "sha256", "0" * 63),
        )
        for name, key, value in attacks:
            claim = dict(metadata)
            claim[key] = value
            with self.subTest(name=name), self.assertRaises(module.VerificationError):
                module.validate_manifest_claim_shape(claim, "MANIFEST:main")

    def test_manifest_entry_claims_are_type_closed(self) -> None:
        exact = {
            "path": "payload.bin",
            "mode": "100644",
            "blob": "0" * 40,
            "size": 17,
        }
        attacks = (
            ("size_same_valued_float", {"size": 17.0}),
            ("size_bool", {"size": True}),
            ("size_string", {"size": "17"}),
            ("size_negative", {"size": -1}),
            ("size_overflow", {"size": 2 ** 65}),
            ("mode_bool", {"mode": True}),
            ("mode_unknown", {"mode": "120000"}),
            ("blob_bool", {"blob": True}),
            ("blob_uppercase", {"blob": "A" * 40}),
            ("path_control", {"path": "payload.bin\u202e"}),
            ("path_normalized", {"path": "./payload.bin"}),
        )
        for name, mutation in attacks:
            claim = dict(exact)
            claim.update(mutation)
            with self.subTest(name=name), self.assertRaises(module.VerificationError):
                module.validate_identity_claim_shape(
                    claim, "MANIFEST_ENTRY", allow_zero_size=True
                )

    def test_verifier_identity_rejects_self_reference_and_caller_trust(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run(
                ["git", "-C", str(repo), "config", "user.name", "Verifier Test"],
                check=True,
            )
            subprocess.run(
                ["git", "-C", str(repo), "config", "user.email",
                 "verifier@example.invalid"],
                check=True,
            )
            path = repo / "tools" / "verify.py"
            path.parent.mkdir()
            raw = b"raise SystemExit('repository evidence only')\n"
            path.write_bytes(raw)
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(
                ["git", "-C", str(repo), "commit", "-qm", "repository evidence"],
                check=True,
            )
            head = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD"],
                check=True, stdout=subprocess.PIPE, text=True,
            ).stdout.strip()
            exact = {
                "path": "tools/verify.py",
                "mode": "100644",
                "blob": module.git_blob(raw),
                "size": len(raw),
            }
            caller_trust = dict(exact)
            caller_trust["authenticated"] = True
            with self.assertRaisesRegex(
                module.VerificationError, "VERIFIER:KEY_SET_MISMATCH"
            ):
                module.validate_identity(repo, head, caller_trust, "VERIFIER")

            self_referential = dict(exact)
            self_referential["blob"] = module.git_blob(
                json.dumps(self_referential, sort_keys=True).encode("utf-8")
            )
            with self.assertRaisesRegex(
                module.VerificationError, "VERIFIER:IDENTITY_MISMATCH"
            ):
                module.validate_identity(
                    repo, head, self_referential, "VERIFIER"
                )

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

    def test_cycle224_direct_ref_new_commit_integer_zero_rejects(self) -> None:
        contract = self.contract()
        contract["topology_options"]["direct_ref"]["new_commit"] = 0
        with self.assertRaisesRegex(
            module.VerificationError, "TOPOLOGY_DIRECT_REF:TYPE_INVALID"
        ):
            module.validate_contract_shape(contract)

    def test_cycle224_direct_ref_fresh_checks_integer_one_rejects(self) -> None:
        contract = self.contract()
        contract["topology_options"]["direct_ref"]["fresh_checks_required"] = 1
        with self.assertRaisesRegex(
            module.VerificationError, "TOPOLOGY_DIRECT_REF:TYPE_INVALID"
        ):
            module.validate_contract_shape(contract)

    def test_cycle224_merge_new_commit_integer_one_rejects(self) -> None:
        contract = self.contract()
        contract["topology_options"]["two_parent_merge"]["new_commit"] = 1
        with self.assertRaisesRegex(
            module.VerificationError, "TOPOLOGY_TWO_PARENT_MERGE:TYPE_INVALID"
        ):
            module.validate_contract_shape(contract)

    def test_cycle224_merge_fresh_checks_integer_one_rejects(self) -> None:
        contract = self.contract()
        contract["topology_options"]["two_parent_merge"]["fresh_checks_required"] = 1
        with self.assertRaisesRegex(
            module.VerificationError, "TOPOLOGY_TWO_PARENT_MERGE:TYPE_INVALID"
        ):
            module.validate_contract_shape(contract)

    def test_cycle224_gate_authorization_integer_zero_rejects(self) -> None:
        contract = self.contract()
        contract["gates"]["scientific_or_physical_authorization"] = 0
        with self.assertRaisesRegex(module.VerificationError, "GATES:TYPE_INVALID"):
            module.validate_contract_shape(contract)

    def test_cycle224_anchor_same_valued_float_rejects(self) -> None:
        contract = self.contract()
        contract["operations_history_anchor"][
            "record_completeness_through_cycle"
        ] = 219.0
        with self.assertRaisesRegex(
            module.VerificationError, "OPERATIONS_HISTORY_ANCHOR:TYPE_INVALID"
        ):
            module.validate_contract_shape(contract)

    def test_cycle224_verifier_shape_float_size_rejects(self) -> None:
        contract = self.contract()
        size = contract["integration_verifier"]["identity"]["size"]
        contract["integration_verifier"]["identity"]["size"] = float(size)
        with self.assertRaisesRegex(
            module.VerificationError, "INTEGRATION_VERIFIER:SIZE_INVALID"
        ):
            module.validate_contract_shape(contract)

    def test_cycle224_workflow_shape_float_size_rejects(self) -> None:
        contract = self.contract()
        size = contract["workflow"]["identity"]["size"]
        contract["workflow"]["identity"]["size"] = float(size)
        with self.assertRaisesRegex(
            module.VerificationError, "WORKFLOW:SIZE_INVALID"
        ):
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
        self.assertEqual(contract["negative_evidence"][-25], {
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
        self.assertEqual(contract["negative_evidence"][-23], {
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
        self.assertEqual(contract["negative_evidence"][-22], {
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
                    dict(contract["negative_evidence"][-13])
                )
            elif mutation == "reorder":
                contract["negative_evidence"][-13:-10] = reversed(
                    contract["negative_evidence"][-13:-10]
                )
            else:
                contract["negative_evidence"][-13]["checkpoint_bytes"] += 1
            with self.subTest(mutation=mutation), self.assertRaisesRegex(
                module.VerificationError, "SEMANTIC_LEDGER_MUTATION:negative_evidence"
            ):
                module.validate_contract_shape(contract)

    def test_cycle208_and_cycle209_rejections_are_exact_and_anchor_complete(self) -> None:
        contract = self.contract()
        self.assertEqual(contract["negative_evidence"][-21], {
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
        self.assertEqual(contract["negative_evidence"][-20], {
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
            contract["negative_evidence"][-20]["operations_commit"],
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
                    contract["negative_evidence"][-11:-8] = reversed(
                        contract["negative_evidence"][-11:-8]
                    )
                else:
                    contract["negative_evidence"][index]["checkpoint_bytes"] += 1
                with self.subTest(index=index, mutation=mutation), self.assertRaises(
                    module.VerificationError
                ):
                    module.validate_contract_shape(contract)

    def test_cycle205_pr135_rejection_is_exact_and_contiguous(self) -> None:
        contract = self.contract()
        self.assertEqual(contract["negative_evidence"][-24], {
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
                    dict(contract["negative_evidence"][-15])
                )
            else:
                contract["negative_evidence"][-15:-12] = reversed(
                    contract["negative_evidence"][-15:-12]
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

    def test_cycle204_predecessor_duplicate_and_reorder_reject(self) -> None:
        for mutation in ("omit", "duplicate", "reorder"):
            contract = self.contract()
            if mutation == "omit":
                contract["negative_evidence"].pop(-10)
            elif mutation == "duplicate":
                contract["negative_evidence"].append(
                    dict(contract["negative_evidence"][-16])
                )
            else:
                contract["negative_evidence"][-16:-13] = reversed(
                    contract["negative_evidence"][-16:-13]
                )
            with self.subTest(mutation=mutation), self.assertRaisesRegex(
                module.VerificationError, "SEMANTIC_LEDGER_MUTATION:negative_evidence"
            ):
                module.validate_contract_shape(contract)

    def test_cycle203_pr132_rejection_is_exact_and_contiguous(self) -> None:
        contract = self.contract()
        record = contract["negative_evidence"][-26]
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
        rejection = contract["negative_evidence"][-27]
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
        rejection = contract["negative_evidence"][-27]
        self.assertEqual((approval["pr"], rejection["pr"]), (131, 131))
        self.assertEqual((approval["cycle"], rejection["cycle"]), (201, 202))
        self.assertEqual(
            (approval["result"], rejection["result"]),
            ("PASS_BOUNDED_RUNTIME_INVENTORY", "REJECTED"),
        )
        self.assertNotEqual(approval["scope"], rejection["scope"])

    def test_cycle210_rejection_is_exact(self) -> None:
        contract = self.contract()
        self.assertEqual(contract["negative_evidence"][-19], {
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
        self.assertEqual(contract["negative_evidence"][-18], {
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
        self.assertEqual(contract["negative_evidence"][-17], {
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
            contract["negative_evidence"][-17]["operations_commit"],
            "bea06ba6ecc19f384074a770816202c6e3af324c",
        )

    def test_cycle213_rejection_remains_exact(self) -> None:
        contract = self.contract()
        self.assertEqual(contract["negative_evidence"][-16], {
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
        self.assertEqual(contract["negative_evidence"][-15], {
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
        self.assertEqual(contract["negative_evidence"][-14], {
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
            "commit": "e1ced4b06601bee0b7e85ef44533e2f6315a5369",
            "canonical_ref": "refs/remotes/origin/om-research-operations",
            "required_lineage": "FIRST_PARENT_ONLY",
            "merge_policy": "REJECT_ANY_MULTIPLE_PARENT_COMMIT_ON_REQUIRED_PREFIX",
            "record_completeness_through_cycle": 225,
        })

    def test_cycle216_failure_is_exact_and_anchor_complete(self) -> None:
        contract = self.contract()
        self.assertEqual(contract["negative_evidence"][-13], {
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
        self.assertEqual(contract["negative_evidence"][-12], {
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

    def test_cycle218_baseline_derivation_failure_is_exact_and_anchor_complete(self) -> None:
        contract = self.contract()
        self.assertEqual(contract["negative_evidence"][-11], {
            "scope": "INTEGRATION_CONTRACT_EXECUTION",
            "cycle": 218,
            "pr": 157,
            "head": "70a8fc1bbde13f383566f1b90ba8a9707359c21d",
            "result": "FAILED",
            "reason": "NON_AUTHORITATIVE_CHECKPOINT_CLASSIFICATION_BASELINE_MISMATCH",
            "operations_commit": "2d147a1b22c72b63f6fd6be5dc3fd32dbc8cc612",
            "checkpoint_path": (
                "research/operations/cycles/"
                "20260919T080643Z-cycle218-pr157-legacy-baseline-failed.md"
            ),
            "checkpoint_blob": "340884213355fc14b09b8860a42842a6ad2261a5",
            "checkpoint_bytes": 7766,
        })

    def test_cycle219_historical_identity_failure_is_exact_and_anchor_complete(self) -> None:
        contract = self.contract()
        self.assertEqual(contract["negative_evidence"][-10], {
            "scope": "INTEGRATION_CONTRACT_EXECUTION",
            "cycle": 219,
            "pr": 159,
            "head": "d182291b130c1a88bbcb14f3443c8df77bf7ef34",
            "result": "FAILED",
            "reason": "HISTORICAL_NONSEMANTIC_OID_EVOLUTION_FALSE_POSITIVE",
            "operations_commit": "f68ffd0b45fb4990852b78ab1fdf6ef7472427d2",
            "checkpoint_path": (
                "research/operations/cycles/"
                "20260919T082858Z-cycle219-pr159-historical-identity-failed.md"
            ),
            "checkpoint_blob": "1c658e2d3bb07f6976bfa490895e8857a74d2484",
            "checkpoint_bytes": 8485,
        })

    def test_cycle220_through_cycle225_ledger_is_exact_and_separate(self) -> None:
        contract = self.contract()
        events = contract["negative_evidence"] + contract["bounded_approvals"]
        closed = [event for event in events if 197 <= event["cycle"] <= 225]
        self.assertEqual(len(closed), 37)
        self.assertEqual(
            len({event["checkpoint_path"] for event in closed}), 29
        )
        expected = {
            220: [(160, "FAILED"), (161, "FAILED")],
            221: [(162, "FAILED"), (163, "FAILED")],
            222: [(164, "FAILED"), (165, "FAILED")],
            223: [(166, "REJECTED")],
            224: [
                (167, "REJECTED"),
                (168, "PASS_BOUNDED_SCHEMA_TYPE_CLOSURE"),
            ],
            225: [(168, "REJECTED")],
        }
        observed = {
            cycle: sorted(
                (event["pr"], event["result"])
                for event in closed if event["cycle"] == cycle
            )
            for cycle in expected
        }
        self.assertEqual(observed, expected)
        final = contract["negative_evidence"][-1]
        self.assertEqual(
            (final["cycle"], final["pr"], final["operations_commit"]),
            (225, 168, "e1ced4b06601bee0b7e85ef44533e2f6315a5369"),
        )

    def test_cycle225_ledger_mutations_fail_closed(self) -> None:
        for mutation in ("omit", "duplicate", "relabel", "later_descendant"):
            contract = self.contract()
            if mutation == "omit":
                contract["negative_evidence"].pop()
            elif mutation == "duplicate":
                contract["negative_evidence"].append(
                    dict(contract["negative_evidence"][-1])
                )
            elif mutation == "relabel":
                contract["negative_evidence"][-1]["result"] = "FAILED"
            else:
                contract["negative_evidence"][-1]["operations_commit"] = "f" * 40
            with self.subTest(mutation=mutation), self.assertRaises(
                module.VerificationError
            ):
                module.validate_contract_shape(contract)

    def test_canonical_operations_ref_start_end_stability(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run(
                ["git", "-C", str(repo), "config", "user.name", "Verifier Test"],
                check=True,
            )
            subprocess.run(
                ["git", "-C", str(repo), "config", "user.email",
                 "verifier@example.invalid"],
                check=True,
            )
            (repo / "one").write_text("one\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(
                ["git", "-C", str(repo), "commit", "-qm", "one"], check=True
            )
            first = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                stdout=subprocess.PIPE, text=True,
            ).stdout.strip()
            (repo / "two").write_text("two\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(
                ["git", "-C", str(repo), "commit", "-qm", "two"], check=True
            )
            second = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                stdout=subprocess.PIPE, text=True,
            ).stdout.strip()
            ref_name = "refs/remotes/origin/om-research-operations"
            subprocess.run(
                ["git", "-C", str(repo), "update-ref", ref_name, first],
                check=True,
            )
            claim = {
                "commit": first,
                "canonical_ref": ref_name,
                "required_lineage": "FIRST_PARENT_ONLY",
                "merge_policy": "REJECT_ANY_MULTIPLE_PARENT_COMMIT_ON_REQUIRED_PREFIX",
                "record_completeness_through_cycle": 225,
            }
            binding = module.StableGitDirectory(repo.resolve())
            try:
                module._ACTIVE_GIT_DIRECTORY = binding
                binding.bind_canonical_operations_ref(claim)
                subprocess.run(
                    ["git", "-C", str(repo), "update-ref", ref_name, second],
                    check=True,
                )
                with self.assertRaisesRegex(
                    module.VerificationError,
                    "CANONICAL_OPERATIONS_REF_MOVED_DURING_VERIFICATION",
                ):
                    binding.assert_canonical_operations_ref_unchanged()
                subprocess.run(
                    ["git", "-C", str(repo), "update-ref", ref_name, first],
                    check=True,
                )
            finally:
                module._ACTIVE_GIT_DIRECTORY = None
                binding.close()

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
                 LEGACY_PREFIX_BASELINE_BYTES=0,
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
                     LEGACY_PREFIX_BASELINE_BYTES=0,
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

    def test_checkpoint_prefix_introduction_boundary_is_exact_and_single(self) -> None:
        boundary = dict(module.CHECKPOINT_PREFIX_BOUNDARY)
        child = boundary["child_commit"]
        parent = boundary["parent_commit"]
        older = "9a6265a503dcaf2e56298927355859e9e8aa6b9c"
        legacy_path = (
            module.CHECKPOINT_PREFIX
            + "2026-09-10T095711Z-principal-investigator-cycle.md"
        )
        legacy_blob = "5d0c8742d090df829dbb5fa399304bdc939ce532"
        legacy_size = 39653
        legacy = ((legacy_path, "100644", "blob", legacy_blob, legacy_size),)
        name = legacy_path.removeprefix(module.CHECKPOINT_PREFIX).encode()
        tree = b"100644 " + name + b"\0" + bytes.fromhex(legacy_blob)
        present = (
            boundary["child_prefix_tree"].encode() + b" tree "
            + str(len(tree)).encode() + b"\n" + tree + b"\n"
        )
        missing = lambda commit: (
            commit + ":" + module.CHECKPOINT_PREFIX.rstrip("/") + " missing\n"
        ).encode()
        trees = present + missing(parent) + missing(older)
        objects = (legacy_blob + " blob " + str(legacy_size) + "\n").encode()
        roots = {
            child: boundary["child_root_tree"],
            parent: boundary["parent_root_tree"],
            older: "0" * 40,
        }
        parents = {child: (parent,), parent: (older,), older: ()}
        ancestry = {"nodes": 3, "edges": 2, "git_queries": 0, "limits": {}}
        patches = {
            "LEGACY_PREFIX_BASELINE_COUNT": 1,
            "LEGACY_PREFIX_BASELINE_BYTES": legacy_size,
            "LEGACY_PREFIX_BASELINE_SHA256": module._legacy_prefix_baseline_digest(legacy),
            "CHECKPOINT_CONTAINER_BASELINE_COUNT": 0,
            "CHECKPOINT_CONTAINER_BASELINE_SHA256": (
                module._checkpoint_container_baseline_digest(())
            ),
        }
        with mock.patch.multiple(module, **patches), mock.patch.object(
            module, "run_git", side_effect=[trees, objects]
        ):
            index = module.CheckpointPrefixIndex(Path(".").resolve())
            index.prime(
                (child, parent, older), parents, ancestry,
                root_tree_by_commit=roots,
                prefix_boundary_claim=boundary,
            )
        receipt = index.receipt()
        self.assertEqual(
            receipt["checkpoint_prefix_introduction_boundary"]["event"],
            "PREFIX_INTRODUCED",
        )
        self.assertEqual(
            sum(edge["prefix_event"] == "PREFIX_INTRODUCED"
                for edge in receipt["transition_history"]["edge_receipts"]),
            1,
        )

        mutated = dict(boundary)
        mutated["parent_root_tree"] = "f" * 40
        with mock.patch.multiple(module, **patches), mock.patch.object(
            module, "run_git", side_effect=[trees, objects]
        ), self.assertRaisesRegex(
            module.VerificationError, "BOUNDARY_CLAIM_MUTATION"
        ):
            module.CheckpointPrefixIndex(Path(".").resolve()).prime(
                (child, parent, older), parents, ancestry,
                root_tree_by_commit=roots,
                prefix_boundary_claim=mutated,
            )

        shifted_roots = dict(roots)
        shifted_roots[child] = "e" * 40
        with mock.patch.multiple(module, **patches), mock.patch.object(
            module, "run_git", side_effect=[trees, objects]
        ), self.assertRaisesRegex(
            module.VerificationError, "BOUNDARY_CHILD_ROOT_MISMATCH"
        ):
            module.CheckpointPrefixIndex(Path(".").resolve()).prime(
                (child, parent, older), parents, ancestry,
                root_tree_by_commit=shifted_roots,
                prefix_boundary_claim=boundary,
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
             LEGACY_PREFIX_BASELINE_BYTES=0,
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
             LEGACY_PREFIX_BASELINE_BYTES=0,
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
            LEGACY_PREFIX_BASELINE_BYTES=legacy_size,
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
            LEGACY_PREFIX_BASELINE_BYTES=size,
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
            LEGACY_PREFIX_BASELINE_BYTES=size,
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
            LEGACY_PREFIX_BASELINE_BYTES=0,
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
            "LEGACY_PREFIX_BASELINE_BYTES": 0,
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

    def test_container_parent_edge_allows_commit_bound_tree_evolution(self) -> None:
        anchor = "a" * 40
        parent = "b" * 40
        path = module.CHECKPOINT_PREFIX + "20260917T000034Z-cycle155-artifacts"
        name = path.removeprefix(module.CHECKPOINT_PREFIX).encode()
        anchor_tree = "c" * 40
        parent_tree = "d" * 40
        baseline = ((path, "040000", "tree", anchor_tree, 11),)

        def record(commit_tree: str) -> bytes:
            raw = b"40000 " + name + b"\0" + bytes.fromhex(commit_tree)
            return b"e" * 40 + b" tree " + str(len(raw)).encode() + b"\n" + raw + b"\n"

        trees = record(anchor_tree) + record(parent_tree)
        objects = (
            anchor_tree + " tree 11\n" + parent_tree + " tree 7\n"
        ).encode()
        with mock.patch.multiple(
            module,
            LEGACY_PREFIX_BASELINE_COUNT=0,
            LEGACY_PREFIX_BASELINE_BYTES=0,
            LEGACY_PREFIX_BASELINE_SHA256=module._legacy_prefix_baseline_digest(()),
            CHECKPOINT_CONTAINER_BASELINE_COUNT=1,
            CHECKPOINT_CONTAINER_BASELINE_SHA256=(
                module._checkpoint_container_baseline_digest(baseline)
            ),
        ), mock.patch.object(module, "run_git", side_effect=[trees, objects]):
            index = module.CheckpointPrefixIndex(Path(".").resolve())
            index.prime(
                (anchor, parent), {anchor: (parent,), parent: ()},
                {"nodes": 2, "edges": 1, "git_queries": 0, "limits": {}},
            )
        self.assertEqual(index.container_baseline, baseline)
        self.assertEqual(index.entry(parent, path)["object_oid"], parent_tree)
        receipt = index.receipt()["transition_history"]
        self.assertEqual(receipt["edge_count"], 1)
        self.assertEqual(receipt["evolution_count"], 1)
        self.assertEqual(receipt["evolutions"][0]["category"], "CONTAINER")
        self.assertEqual(receipt["evolutions"][0]["before"][3], parent_tree)
        self.assertEqual(receipt["evolutions"][0]["after"][3], anchor_tree)
        self.assertRegex(receipt["sha256"], r"^[0-9a-f]{64}$")

    def test_legacy_parent_edge_allows_commit_bound_correction_and_receipts(self) -> None:
        anchor = "1" * 40
        parent = "2" * 40
        path = module.CHECKPOINT_PREFIX + "20260913T150548Z-cycle79-safety-rejections-and-rpv009-v6.md"
        name = path.removeprefix(module.CHECKPOINT_PREFIX).encode()
        anchor_blob = "3" * 40
        parent_blob = "4" * 40
        baseline = ((path, "100644", "blob", anchor_blob, 19),)

        def record(prefix_tree: str, oid: str) -> bytes:
            raw = b"100644 " + name + b"\0" + bytes.fromhex(oid)
            return prefix_tree.encode() + b" tree " + str(len(raw)).encode() + b"\n" + raw + b"\n"

        trees = record("5" * 40, anchor_blob) + record("6" * 40, parent_blob)
        objects = (
            anchor_blob + " blob 19\n" + parent_blob + " blob 17\n"
        ).encode()
        with mock.patch.multiple(
            module,
            LEGACY_PREFIX_BASELINE_COUNT=1,
            LEGACY_PREFIX_BASELINE_BYTES=19,
            LEGACY_PREFIX_BASELINE_SHA256=module._legacy_prefix_baseline_digest(baseline),
            CHECKPOINT_CONTAINER_BASELINE_COUNT=0,
            CHECKPOINT_CONTAINER_BASELINE_SHA256=module._checkpoint_container_baseline_digest(()),
        ), mock.patch.object(module, "run_git", side_effect=[trees, objects]):
            index = module.CheckpointPrefixIndex(Path(".").resolve())
            index.prime(
                (anchor, parent), {anchor: (parent,), parent: ()},
                {"nodes": 2, "edges": 1, "git_queries": 0, "limits": {}},
            )
        receipt = index.receipt()["transition_history"]
        self.assertEqual(receipt["evolution_count"], 1)
        self.assertEqual(receipt["evolutions"][0]["category"], "LEGACY")
        self.assertEqual(receipt["evolutions"][0]["child_commit"], anchor)
        self.assertEqual(receipt["evolutions"][0]["parent_commit"], parent)

    def test_semantic_checkpoint_mutation_on_first_parent_rejects(self) -> None:
        child = "7" * 40
        first_parent = "8" * 40
        second_parent = "9" * 40
        path = module.CHECKPOINT_PREFIX + "20260919T000000Z-cycle1-pr1-a.md"
        name = path.removeprefix(module.CHECKPOINT_PREFIX).encode()
        child_blob = "a" * 40
        parent_blob = "b" * 40

        def record(prefix_tree: str, oid: str) -> bytes:
            raw = b"100644 " + name + b"\0" + bytes.fromhex(oid)
            return prefix_tree.encode() + b" tree " + str(len(raw)).encode() + b"\n" + raw + b"\n"

        trees = (
            record("c" * 40, child_blob)
            + record("d" * 40, parent_blob)
            + record("e" * 40, parent_blob)
        )
        objects = (child_blob + " blob 1\n" + parent_blob + " blob 1\n").encode()
        patches = {
            "LEGACY_PREFIX_BASELINE_COUNT": 0,
            "LEGACY_PREFIX_BASELINE_BYTES": 0,
            "LEGACY_PREFIX_BASELINE_SHA256": module._legacy_prefix_baseline_digest(()),
            "CHECKPOINT_CONTAINER_BASELINE_COUNT": 0,
            "CHECKPOINT_CONTAINER_BASELINE_SHA256": module._checkpoint_container_baseline_digest(()),
        }
        with mock.patch.multiple(module, **patches), mock.patch.object(
            module, "run_git", side_effect=[trees, objects]
        ), self.assertRaisesRegex(module.VerificationError, "UNEXPECTED_MUTATION"):
            module.CheckpointPrefixIndex(Path(".").resolve()).prime(
                (child, first_parent, second_parent),
                {child: (first_parent, second_parent), first_parent: (), second_parent: ()},
                {"nodes": 3, "edges": 2, "git_queries": 0, "limits": {}},
            )

    def test_merge_side_divergence_is_not_a_canonical_transition(self) -> None:
        child = "0" * 40
        first_parent = "1" * 40
        second_parent = "2" * 40
        path = module.CHECKPOINT_PREFIX + "20260917T000034Z-cycle155-artifacts"
        name = path.removeprefix(module.CHECKPOINT_PREFIX).encode()
        child_tree = "3" * 40
        side_tree = "4" * 40
        baseline = ((path, "040000", "tree", child_tree, 11),)

        def record(prefix_tree: str, oid: str) -> bytes:
            raw = b"40000 " + name + b"\0" + bytes.fromhex(oid)
            return prefix_tree.encode() + b" tree " + str(len(raw)).encode() + b"\n" + raw + b"\n"

        trees = (
            record("5" * 40, child_tree)
            + record("6" * 40, child_tree)
            + record("7" * 40, side_tree)
        )
        objects = (child_tree + " tree 11\n" + side_tree + " tree 7\n").encode()
        with mock.patch.multiple(
            module,
            LEGACY_PREFIX_BASELINE_COUNT=0,
            LEGACY_PREFIX_BASELINE_BYTES=0,
            LEGACY_PREFIX_BASELINE_SHA256=module._legacy_prefix_baseline_digest(()),
            CHECKPOINT_CONTAINER_BASELINE_COUNT=1,
            CHECKPOINT_CONTAINER_BASELINE_SHA256=(
                module._checkpoint_container_baseline_digest(baseline)
            ),
        ), mock.patch.object(module, "run_git", side_effect=[trees, objects]):
            index = module.CheckpointPrefixIndex(Path(".").resolve())
            index.prime(
                (child, first_parent, second_parent),
                {child: (first_parent, second_parent), first_parent: (), second_parent: ()},
                {"nodes": 3, "edges": 2, "git_queries": 0, "limits": {}},
            )
        transitions = index.receipt()["transition_history"]
        self.assertEqual(transitions["edge_count"], 1)
        self.assertEqual(transitions["evolution_count"], 0)
        self.assertEqual(transitions["edge_receipts"][0]["parent_commit"], first_parent)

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
            (
                "research/operations/cycles/20260919T073030Z-cycle217-pr155-legacy-prefix-failed.md",
                217, 155,
                [
                    "# Cycle 217 — checkpoint-prefix index recovery failed safely",
                    "- **Cycle ID:** `20260919T073030Z-cycle217-pr155-legacy-prefix-failed`",
                    "- **Output:** initial PR #154 and sole diagnosed recovery PR #155",
                    "## Sole diagnosed recovery — PR #155",
                ],
            ),
            (
                "research/operations/cycles/20260919T080643Z-cycle218-pr157-legacy-baseline-failed.md",
                218, 157,
                [
                    "# Cycle 218 — legacy-prefix baseline recovery failed safely",
                    "- **Cycle ID:** `20260919T080643Z-cycle218-pr157-legacy-baseline-failed`",
                    "## Sole diagnosed recovery — PR #157",
                ],
            ),
            (
                "research/operations/cycles/20260919T082858Z-cycle219-pr159-historical-identity-failed.md",
                219, 159,
                [
                    "# Cycle 219 — historical identity recovery failed safely",
                    "- **Cycle ID:** `20260919T082858Z-cycle219-pr159-historical-identity-failed`",
                    "## Sole diagnosed recovery — PR #159",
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
                [valid_heading, "- Cycle ID: `20260918T161810Z-cycle198`",
                 "- **Cycle ID:** `20260918T161810Z-cycle198`",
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

    def test_exact_failure_lifecycle_compatibility_is_closed_and_identity_bound(self) -> None:
        expected = "- **Lifecycle:** `FAILED_AFTER_SINGLE_DIAGNOSED_RECOVERY`"
        fixtures = tuple(
            (cycle, record)
            for cycle, record in sorted(
                module.EXACT_FAILURE_LIFECYCLE_CHECKPOINTS.items()
            )
        )
        for cycle, record in fixtures:
            with self.subTest(cycle=cycle):
                module._validate_checkpoint_verdict(
                    record["path"], [expected], cycle, record["pr"],
                    record["operations_commit"], record["blob"],
                )

        cycle, record = fixtures[0]
        attacks = (
            ([], "SCOPED_CHECKPOINT_FAILURE_LIFECYCLE_SCHEMA_MISMATCH"),
            ([expected, expected], "SCOPED_CHECKPOINT_FAILURE_LIFECYCLE_SCHEMA_MISMATCH"),
            ([expected, "- Overall verdict: `FAILED`"],
             "SCOPED_CHECKPOINT_FAILURE_LIFECYCLE_SCHEMA_MISMATCH"),
            (["- **Lifecycle:** `FAILED`"],
             "SCOPED_CHECKPOINT_FAILURE_LIFECYCLE_SCHEMA_MISMATCH"),
            (["- **LIFECYCLE:** `FAILED_AFTER_SINGLE_DIAGNOSED_RECOVERY`"],
             "SCOPED_CHECKPOINT_FAILURE_LIFECYCLE_SCHEMA_MISMATCH"),
            (["- **Ｌｉｆｅｃｙｃｌｅ:** `FAILED_AFTER_SINGLE_DIAGNOSED_RECOVERY`"],
             "SCOPED_CHECKPOINT_VERDICT_NON_ASCII_REJECTED"),
            (["- **Life\u200bcycle:** `FAILED_AFTER_SINGLE_DIAGNOSED_RECOVERY`"],
             "SCOPED_CHECKPOINT_VERDICT_CONTROL_CHARACTER_REJECTED"),
            (["- Lifecycle: `FAILED_AFTER_SINGLE_DIAGNOSED_RECOVERY`"],
             "SCOPED_CHECKPOINT_FAILURE_LIFECYCLE_SCHEMA_MISMATCH"),
            ([expected, "- Lifecycle: `FAILED_AFTER_SINGLE_DIAGNOSED_RECOVERY`"],
             "SCOPED_CHECKPOINT_FAILURE_LIFECYCLE_SCHEMA_MISMATCH"),
        )
        for lines, marker in attacks:
            with self.subTest(lines=lines), self.assertRaisesRegex(
                module.VerificationError, marker
            ):
                module._validate_checkpoint_verdict(
                    record["path"], lines, cycle, record["pr"],
                    record["operations_commit"], record["blob"],
                )

        substitutions = (
            (record["path"].replace("cycle217", "cycle218"), record["pr"],
             record["operations_commit"], record["blob"]),
            (record["path"], record["pr"] + 1,
             record["operations_commit"], record["blob"]),
            (record["path"], record["pr"], "0" * 40, record["blob"]),
            (record["path"], record["pr"],
             record["operations_commit"], "0" * 40),
        )
        for path, pr, commit, blob in substitutions:
            with self.subTest(path=path, pr=pr, commit=commit, blob=blob), \
                    self.assertRaisesRegex(
                        module.VerificationError,
                        "SCOPED_CHECKPOINT_FAILURE_LIFECYCLE_IDENTITY_MISMATCH",
                    ):
                module._validate_checkpoint_verdict(
                    path, [expected], cycle, pr, commit, blob
                )

    def test_noncompat_checkpoint_rejects_lifecycle_substitution(self) -> None:
        with self.assertRaisesRegex(
            module.VerificationError, "SCOPED_CHECKPOINT_VERDICT_SCHEMA_MISMATCH"
        ):
            module._validate_checkpoint_verdict(
                "research/operations/cycles/20260919T062616Z-cycle216-pr153-query-index-failed.md",
                ["- **Lifecycle:** `FAILED_AFTER_SINGLE_DIAGNOSED_RECOVERY`"],
                216, 153,
                "99dd2e9a0be2d9e7ab1f612f6b301bfc5941e8e3",
                "78ed95b1dcd10221441f8c8f2076adb9a781d24d",
            )

    def test_exact_review_lifecycle_and_verdict_are_closed_and_identity_bound(self) -> None:
        fixtures = tuple(sorted(module.EXACT_REVIEW_LIFECYCLE_CHECKPOINTS.items()))
        for cycle, record in fixtures:
            lifecycle = f"- **Lifecycle:** `{record['lifecycle']}`"
            verdict = f"- **Overall verdict:** `{record['verdict']}`"
            with self.subTest(cycle=cycle):
                module._validate_checkpoint_verdict(
                    record["path"], [lifecycle, verdict], cycle, record["pr"],
                    record["operations_commit"], record["blob"],
                )

        cycle, record = fixtures[0]
        lifecycle = f"- **Lifecycle:** `{record['lifecycle']}`"
        verdict = f"- **Overall verdict:** `{record['verdict']}`"
        attacks = (
            [lifecycle],
            [verdict],
            [lifecycle, verdict, verdict],
            [lifecycle, f"- Overall verdict: `{record['verdict']}`"],
            [lifecycle, verdict, f"- Overall verdict: `{record['verdict']}`"],
            [f"- Lifecycle: `{record['lifecycle']}`", verdict],
            [lifecycle, f"- **Overall verdict:** `PASS`"],
        )
        for lines in attacks:
            with self.subTest(lines=lines), self.assertRaisesRegex(
                module.VerificationError,
                "SCOPED_CHECKPOINT_REVIEW_LIFECYCLE_SCHEMA_MISMATCH",
            ):
                module._validate_checkpoint_verdict(
                    record["path"], lines, cycle, record["pr"],
                    record["operations_commit"], record["blob"],
                )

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


class Cycle219ExactCheckpointClassificationTests(unittest.TestCase):
    AUTHORITATIVE_DIRECT_TREE_FIXTURE = (
        ("research/operations/cycles/2026-09-10T095711Z-principal-investigator-cycle.md", "100644", "blob", "5d0c8742d090df829dbb5fa399304bdc939ce532", 39653),
        ("research/operations/cycles/2026-09-10T110508Z-principal-investigator-cycle.md", "100644", "blob", "3b358ecfa31b4fba0a6bb23bdd01a7b6c6f54360", 39288),
        ("research/operations/cycles/2026-09-10T115951Z-principal-investigator-cycle.md", "100644", "blob", "be491f4b73ee83a6a7884ee74317da9d6c16b575", 41566),
        ("research/operations/cycles/2026-09-10T130654Z-principal-investigator-cycle.md", "100644", "blob", "4fffff5600811b87c1d581b19aa1786d8e96855b", 42002),
        ("research/operations/cycles/2026-09-10T141743Z-epistemology-and-water-review-cycle.md", "100644", "blob", "a67b0ede9d5e2839cab46b3ab4c0678e50bc4622", 37236),
        ("research/operations/cycles/2026-09-10T145830Z-contract-hardening-build-cycle.md", "100644", "blob", "9ec0f61f3fe7a6eb92ed3b10c2248575d55c0e57", 27950),
        ("research/operations/cycles/2026-09-10T160939Z-pr1-independent-review-cycle.md", "100644", "blob", "c431cfbd53e17a01c250b5019a6ce7ad6004abb4", 38538),
        ("research/operations/cycles/2026-09-10T170729Z-evidence-contract-remediation-cycle.md", "100644", "blob", "5d0ab4d7f95c7163b43bd3a1ca2393dd49e07c59", 46951),
        ("research/operations/cycles/2026-09-10T180445Z-exact-head-adversarial-review-cycle.md", "100644", "blob", "0014593f95636da1f9db653f9daa7e85f1b1460d", 51253),
        ("research/operations/cycles/2026-09-10T190727Z-qft-conservation-contract-cycle.md", "100644", "blob", "87b82196fb583650084c16905cbeb8df1f9a7576", 64770),
        ("research/operations/cycles/2026-09-10T200637Z-qft-independent-review-cycle.md", "100644", "blob", "c29e6c1a2bf4ac5856777147fe74d7072750c9ca", 67118),
        ("research/operations/cycles/2026-09-10T205853Z-qft-synthesis-atomic-contract-cycle.md", "100644", "blob", "a0234ad8dd25897e38e99d98d2a8274dec72be23", 72955),
        ("research/operations/cycles/2026-09-10T215540Z-pna-independent-review-cycle.md", "100644", "blob", "54ee79f9257b49747f24adfb4863a0b32a690ce8", 61748),
        ("research/operations/cycles/2026-09-10T225820Z-interrupted-qinfo-recovery-cycle.md", "100644", "blob", "601ca7ca44b1f7b21db60efa95a2c74c630e2a3d", 33220),
        ("research/operations/cycles/2026-09-11T000602Z-quantum-information-challenge-cycle.md", "100644", "blob", "dff9e72250befa7469adfab3ef25b1e524ea2351", 67412),
        ("research/operations/cycles/20260911T011556Z-qinfo-repro-chemistry-cycle.md", "100644", "blob", "2a1d81f8a8e8e9a7717bc0719dfff1ea8ae08014", 54452),
        ("research/operations/cycles/20260911T020435Z-qinfo-synthesis-chemistry-materials-cycle.md", "100644", "blob", "81b1efa89aebed48da9b5780db28e113daa2ceba", 59460),
        ("research/operations/cycles/20260911T031342Z-chemistry-synthesis-materials-validation-cycle.md", "100644", "blob", "645b3d7e668a827d4b5c2fcf26d8af6f06d2e2de", 93432),
        ("research/operations/cycles/20260911T032941Z-materials-challenge-thermodynamics-cycle.md", "100644", "blob", "08391a47633786e2ad7ce445e3d2a6a5a53ac25c", 91183),
        ("research/operations/cycles/20260911T041518Z-materials-repro-thermodynamics-validation-cycle.md", "100644", "blob", "e3bf9743ebd213baa41213916e819bbff3e9ae84", 162781),
        ("research/operations/cycles/20260911T052209Z-materials-synthesis-thermo-literature-biophysics-cycle.md", "100644", "blob", "8ad9bb894e45c0507bf794e795f7f7a4b34ebc3c", 142216),
        ("research/operations/cycles/20260911T061242Z-thermo-redteam-biophysics-validation-cycle.md", "100644", "blob", "bd0d06c7bcf6707f71ab3b9df87e3c1ca64f4ea6", 244260),
        ("research/operations/cycles/20260911T071023Z-thermo-repro-biophysics-ai-literature-cycle.md", "100644", "blob", "83415502c53548a885516f5cfdc6b046a6dbc775", 194595),
        ("research/operations/cycles/20260911T082132Z-thermo-ai-synthesis-biophysics-redteam-cycle.md", "100644", "blob", "ef1d07d4c172e7a2e00b5c8a2f3cf55ad2c5b928", 249445),
        ("research/operations/cycles/20260911T092334Z-biophysics-repro-scicomp-fabrication-cycle.md", "100644", "blob", "8aa0d1b4d047d3e0b46c8a5fbd268b0042d15d41", 9933),
        ("research/operations/cycles/20260911T092334Z-cycle25-artifacts", "040000", "tree", "0b8275c2caf48731f11437b38fd0250c8677a931", 0),
        ("research/operations/cycles/20260911T100553Z-biophysics-synthesis-scicomp-fabrication-cycle.md", "100644", "blob", "8561339f67b0f1f6202bedcf8c69f211bda26ce4", 9872),
        ("research/operations/cycles/20260911T100553Z-cycle26-artifacts", "040000", "tree", "15dd98c5913c1c5091e82bc03304953a51735af3", 0),
        ("research/operations/cycles/20260911T105553Z-cycle27-artifacts", "040000", "tree", "db440cef7cba2ca46e7445ae2b6990af57060b4d", 0),
        ("research/operations/cycles/20260911T105553Z-scicomp-fabrication-metrology-cycle.md", "100644", "blob", "157cad63127ea516525cb5aecfaa25d72ea548f7", 10244),
        ("research/operations/cycles/20260911T115730Z-cycle28-artifacts", "040000", "tree", "48ba18537684cf3a7d79589e34331a408328c08b", 0),
        ("research/operations/cycles/20260911T115730Z-scicomp-synthesis-fabrication-metrology-cycle.md", "100644", "blob", "395775b735daa9bba74320087d601cf161d4df44", 10282),
        ("research/operations/cycles/20260911T130445Z-cycle29-artifacts", "040000", "tree", "66a6436daa720c1f95308517b0e2ab19bce232fd", 0),
        ("research/operations/cycles/20260911T130445Z-fabrication-literature-repro-metrology-cycle.md", "100644", "blob", "35531b85df755b5db0b82e0750073164539a7234", 11545),
        ("research/operations/cycles/20260911T140455Z-cycle30-artifacts", "040000", "tree", "98c50ca8bd55b2e0636fb01bb256a0cb4138cbe7", 0),
        ("research/operations/cycles/20260911T140455Z-fabrication-synthesis-metrology-review-cycle.md", "100644", "blob", "782f481ae439b29d2b81e095b7aca013f0a76cdd", 9299),
        ("research/operations/cycles/20260911T150349Z-cycle31-artifacts", "040000", "tree", "465af53de6b5ce6258b4bae1900f2a64bc3d6380", 0),
        ("research/operations/cycles/20260911T150349Z-metrology-synthesis-safety-review-cycle.md", "100644", "blob", "1a3aadddeecbd2c270e759dd728ff88e240825cf", 9809),
        ("research/operations/cycles/20260911T160221Z-cycle32-artifacts", "040000", "tree", "2924665e448acd90bcffc7f8f2cef0759f9b512a", 0),
        ("research/operations/cycles/20260911T160221Z-safety-experiment-literature-challenge-cycle.md", "100644", "blob", "774be50faeb5d2912f041d86b97dbc7dab188fac", 10896),
        ("research/operations/cycles/20260911T170223Z-cycle33-artifacts", "040000", "tree", "e7c6b49cf97ae5afc4518eabc1bd726e68e82142", 0),
        ("research/operations/cycles/20260911T170223Z-safety-repro-epistemology-theory-experiment-cycle.md", "100644", "blob", "5bab8307e135e630d9875932a85f639339babd1e", 10868),
        ("research/operations/cycles/20260911T180524Z-cycle34-artifacts", "040000", "tree", "212ea26a7431cc6e8d2037076224cb4eaae3f6ed", 0),
        ("research/operations/cycles/20260911T180524Z-safety-synthesis-epistemology-literature-cycle.md", "100644", "blob", "05bf4b9e923d9056b2a31afb5e9b589756f2d924", 6742),
        ("research/operations/cycles/20260911T190342Z-cycle35-artifacts", "040000", "tree", "d36f333b9b5e6a6ab7fea8bd3fbbe7592b5c7a3f", 0),
        ("research/operations/cycles/20260911T190342Z-epistemology-reproducibility-cycle.md", "100644", "blob", "46973ee101d92cb6acab78b527639f95780344b2", 5365),
        ("research/operations/cycles/20260911T195721Z-cycle36-artifacts", "040000", "tree", "b26dff1036ecf29552a32e9a4ba8430ae9120723", 0),
        ("research/operations/cycles/20260911T195721Z-epistemology-synthesis-cycle.md", "100644", "blob", "8329cc1d49389012e435fd711720ebe72c8555a5", 5873),
        ("research/operations/cycles/20260911T210535Z-cycle37-artifacts", "040000", "tree", "1b62a6027bab5aa956163406a113cd6e3ffc28e2", 0),
        ("research/operations/cycles/20260911T210535Z-pna-reproducibility-recovery-audit.md", "100644", "blob", "124aadbd95ccd5c74c5be4c41c2b443fce29f79b", 5176),
        ("research/operations/cycles/20260911T220358Z-cycle38-artifacts", "040000", "tree", "d2e80647bcf3eacbbfffbc898ac915784d895e9a", 0),
        ("research/operations/cycles/20260911T220358Z-pna-recovery-synthesis-and-phase1-backlog.md", "100644", "blob", "871ade6b34834c58df34ce8408008c845f2f7709", 3626),
        ("research/operations/cycles/20260911T220358Z-pna-reproducibility-recovery-cycle.md", "100644", "blob", "9ad0fd298de264eb9593da925dd81cd83ab1af19", 4396),
        ("research/operations/cycles/20260911T230822Z-cycle39-artifacts", "040000", "tree", "30cada04b9252584e3420a851f5e4c9ae5675d39", 0),
        ("research/operations/cycles/20260911T230822Z-pna-contract-implementation-cycle.md", "100644", "blob", "2c18a7de9f815cf889ca89b46d57fd9ff2fc0eaf", 2941),
        ("research/operations/cycles/20260912T000035Z-cycle40-artifacts", "040000", "tree", "2a51c379f3f5f394690840e6815a20b4dfd2d20f", 0),
        ("research/operations/cycles/20260912T000035Z-safety-pna-independent-review-cycle.md", "100644", "blob", "3af5c98830144f045fe61e5943975bae16923c99", 6335),
        ("research/operations/cycles/20260912T000035Z-safety-redteam-first-run-failure.md", "100644", "blob", "999c9452dc6fdf65e5b7e47ceb4c2ad782853bfc", 1181),
        ("research/operations/cycles/20260912T003315Z-cycle41-artifacts", "040000", "tree", "d106c4bb424270390908fd264331a5ca0e2d3fc1", 0),
        ("research/operations/cycles/20260912T003315Z-metrology-reproducibility-cycle.md", "100644", "blob", "350f12b0efd5c5ea3187afabb77c63d93fe07cfd", 6817),
        ("research/operations/cycles/20260912T005716Z-cycle42-artifacts", "040000", "tree", "9aef3b7eb893155319b099dab3b1f4b8f782224f", 0),
        ("research/operations/cycles/20260912T005716Z-remediation-2-implementation-blocker-cycle.md", "100644", "blob", "82c0f7c49d717877601ab7da878342e9136d8ce6", 3193),
        ("research/operations/cycles/20260912T020655Z-cycle43-artifacts", "040000", "tree", "1a65c62c3151a51cb2b6a63c5160d71eb65bcde2", 0),
        ("research/operations/cycles/20260912T020655Z-cycle43-root-finalization", "040000", "tree", "1df289a7feac2fe44872159d50cfac1813e11304", 0),
        ("research/operations/cycles/20260912T020655Z-remediation-2-trust-recovery-cycle.md", "100644", "blob", "d5afcad8ce318c996eb36f9496db6f3e4de7b309", 3824),
        ("research/operations/cycles/20260912T040544Z-cycle44-artifacts", "040000", "tree", "482899f415d7a23811268aa02996348de794bfb3", 0),
        ("research/operations/cycles/20260912T040544Z-cycle44-independent-reviews.md", "100644", "blob", "c4fc5a8be3950f947f8bd63c2c7a52ca810a6d00", 5604),
        ("research/operations/cycles/20260912T040544Z-cycle44-metrology-start.json", "100644", "blob", "7acd3a1c32082fc2710fde47ec170e5ac3a58fea", 1882),
        ("research/operations/cycles/20260912T040544Z-cycle44-start.json", "100644", "blob", "e6266dcdb1bf960b6a713502f8cbc3d497ee616f", 2067),
        ("research/operations/cycles/20260912T045811Z-cycle45-artifacts", "040000", "tree", "eb29102c29db0f80e1f8db02978b8b4a7fce3461", 0),
        ("research/operations/cycles/20260912T045811Z-cycle45-parallel-remediations.md", "100644", "blob", "4837ae1d0b4fe88ad3c10a6fb8066c9188c2dc81", 5259),
        ("research/operations/cycles/20260912T045811Z-cycle45-pr1-safety-start.json", "100644", "blob", "e9e6124e0401f1ad08e1e1b0a383f4f999e40704", 1989),
        ("research/operations/cycles/20260912T045811Z-cycle45-start.json", "100644", "blob", "96c1477b8c42cce32d5c53a48219d7d23e0049a3", 4792),
        ("research/operations/cycles/20260912T060617Z-cycle46-artifacts", "040000", "tree", "bd922ce83b46968a6acd5fdf85d8536bec0b3a93", 0),
        ("research/operations/cycles/20260912T060617Z-cycle46-independent-reviews.md", "100644", "blob", "0437017bd779c7ce6b704ec465529ca2e322ee15", 4412),
        ("research/operations/cycles/20260912T060617Z-cycle46-pr1-metrology-start.json", "100644", "blob", "fae08782deba4a98b55db059dc8bd6ce629f7786", 1980),
        ("research/operations/cycles/20260912T060617Z-cycle46-start.json", "100644", "blob", "a66dc82165cde938f2e08d745f93f38c724fa30a", 4560),
        ("research/operations/cycles/20260912T070452Z-cycle47-artifacts", "040000", "tree", "bdef3df22b6114303eb18f770df5ca031df64711", 0),
        ("research/operations/cycles/20260912T070452Z-cycle47-pr2-remediation-and-review.md", "100644", "blob", "d2f76f67b3515837724af6c41c999284b090cf1f", 3412),
        ("research/operations/cycles/20260912T070452Z-cycle47-pr2-remediation2-start.json", "100644", "blob", "44b985807e63c0ba3ca93be62aedce56d225289f", 2277),
        ("research/operations/cycles/20260912T070452Z-cycle47-pr2-review2-start.json", "100644", "blob", "ce06616a27c739b08418200190e27d70f816ec5d", 2029),
        ("research/operations/cycles/20260912T070452Z-cycle47-start.json", "100644", "blob", "d441a2bd9b6c432589f850aad9143e3fee9cc0ad", 3000),
        ("research/operations/cycles/20260912T080236Z-cycle48-artifacts", "040000", "tree", "c19d3783865eb67f04f81cfbcd76254f4fbbd06f", 0),
        ("research/operations/cycles/20260912T080236Z-cycle48-pr2-metrology-and-evidence-remediation.md", "100644", "blob", "98b068491585a2cfdffc16e46dd45666738aaa71", 3602),
        ("research/operations/cycles/20260912T085620Z-cycle49-artifacts", "040000", "tree", "4de12545b1724561df1f48f76429abde4de9c028", 0),
        ("research/operations/cycles/20260912T085620Z-cycle49-pr2-semantic-remediation-and-review.md", "100644", "blob", "c15fc57e62d79f099c1e9410bafbf619fa54c2d6", 2622),
        ("research/operations/cycles/20260912T094346Z-cycle50-artifacts", "040000", "tree", "e7511ffac24e0e81e96fb7d387742a042d1d733d", 0),
        ("research/operations/cycles/20260912T094346Z-cycle50-pr2-metrology-pr3-integration.md", "100644", "blob", "1b3759a5a06e3fdb9568616d66fe560eed609099", 2693),
        ("research/operations/cycles/20260912T110654Z-cycle51-artifacts", "040000", "tree", "15dd42bc96cf806db7290d1b3e482eb177605139", 0),
        ("research/operations/cycles/20260912T110654Z-cycle51-brahma-readiness-and-recoveries.md", "100644", "blob", "ef58d4954325e641b7e1281254d1a35c541e6dd3", 2136),
        ("research/operations/cycles/20260912T115455Z-cycle52-artifacts", "040000", "tree", "864a5ac6af4a5fe9c1785efea0180239f21e10c5", 0),
        ("research/operations/cycles/20260912T115455Z-cycle52-independent-rejections-and-source-recovery.md", "100644", "blob", "ef132bf0c5c8e2aef1e71a085cb94ddb4401b77d", 2265),
        ("research/operations/cycles/20260912T123219Z-cycle53-artifacts", "040000", "tree", "0fd6b4a400edd9ebe11df71a60623622a2bb85a6", 0),
        ("research/operations/cycles/20260912T123219Z-cycle53-pr7-provenance-rejection-pr8-recovery.md", "100644", "blob", "afaf4fac83bd1dedca7d44e860e3f1d65388a14e", 2003),
        ("research/operations/cycles/20260912T125822Z-cycle54-artifacts", "040000", "tree", "3a7e26b6268c85219cf1b25769182d8822feb0cd", 0),
        ("research/operations/cycles/20260912T125822Z-cycle54-pr7-loader-pr8-pr9-reviews.md", "100644", "blob", "91a6f0da4abd0f33567bbe2cf42e313e93aecdfa", 2384),
        ("research/operations/cycles/20260912T125822Z-cycle54-start", "040000", "tree", "ecb151ba3b61cbd4081b95fb0662f4237880e92c", 0),
        ("research/operations/cycles/20260912T135846Z-cycle55-artifacts", "040000", "tree", "5160f98c4c93ee9fc16cf3aa44e45aee5d09ba6b", 0),
        ("research/operations/cycles/20260912T135846Z-cycle55-pr10-authority-rejection-pr12-recovery.md", "100644", "blob", "c63ca846ab318dbb67eeed1b18da84e044255131", 2671),
        ("research/operations/cycles/20260912T135846Z-cycle55-start", "040000", "tree", "94bac5eba0a5e2c1508c6b491c06c02ed1d270da", 0),
        ("research/operations/cycles/20260912T150620Z-cycle56-artifacts", "040000", "tree", "90b041c1e7ac1cbe46806d8a3cf1fc6c282b0b20", 0),
        ("research/operations/cycles/20260912T150620Z-cycle56-pr12-pr13-independent-rejections.md", "100644", "blob", "8ab8a476c2d3e4b2881c62b635c88aed8b197be6", 2783),
        ("research/operations/cycles/20260912T150620Z-cycle56-start", "040000", "tree", "f497179e439dec74c0855da18b8153215e0579da", 0),
        ("research/operations/cycles/20260912T155925Z-cycle57-artifacts", "040000", "tree", "e08cc61b23a9ff685066e74f0fd7c9f8ad796885", 0),
        ("research/operations/cycles/20260912T155925Z-cycle57-pr14-pr15-remediations.md", "100644", "blob", "552354705a3685be639fea1929cae4861f6393ef", 2541),
        ("research/operations/cycles/20260912T163112Z-cycle58-artifacts", "040000", "tree", "264436590fd52386fc8e35e8cc8dbeab49e5e733", 0),
        ("research/operations/cycles/20260912T163112Z-cycle58-safety-rejections-pr16-recovery.md", "100644", "blob", "64232d28887e7fce68e1559f5bc8d5d5716a1384", 2433),
        ("research/operations/cycles/20260912T170539Z-cycle59-artifacts", "040000", "tree", "765b6a016e9bd0ad151c58b28c849336c422a5a4", 0),
        ("research/operations/cycles/20260912T170539Z-cycle59-pr16-review-pr17-failure.md", "100644", "blob", "284a0cf20be38937c5f8dd4124ce1b7049798f99", 2303),
        ("research/operations/cycles/20260912T180017Z-cycle60-artifacts", "040000", "tree", "a351b1cf1400218cf34dcc76354b47908f7cc9cc", 0),
        ("research/operations/cycles/20260912T180017Z-cycle60-pr16-acceptance-pr18-recovery.md", "100644", "blob", "3fca851e6271c87eff22d98bce85a056a3cad403", 2453),
        ("research/operations/cycles/20260912T185656Z-cycle61-artifacts", "040000", "tree", "36b7fede7f0d73dfe69e6f4c3b2771fafd077473", 0),
        ("research/operations/cycles/20260912T185656Z-cycle61-pr18-pr22-rejections.md", "100644", "blob", "d0f2b9916a23bb683c17ff32a6864e50e16ceec5", 2868),
        ("research/operations/cycles/20260912T205737Z-cycle62-artifacts", "040000", "tree", "696504882fc2c11182163d558b01c5cf56472f80", 0),
        ("research/operations/cycles/20260912T205737Z-cycle62-trust-boundary-and-filesystem-hardening.md", "100644", "blob", "6edabaf9ee7041637f8d84bf6c9e3f5e77177a06", 5320),
        ("research/operations/cycles/20260912T220502Z-cycle63-artifacts", "040000", "tree", "195c2354bf873635ef83c7edd11eccd2efa45293", 0),
        ("research/operations/cycles/20260912T220502Z-cycle63-pr23-pr24-authority-review.md", "100644", "blob", "7b53d85db26e71f3ac1f9061e6dcb48157869763", 3358),
        ("research/operations/cycles/20260912T235544Z-cycle64-artifacts", "040000", "tree", "84118b7dddad3acf1c9955a97439d0f847f7cd29", 0),
        ("research/operations/cycles/20260912T235544Z-cycle64-pr25-controller-recovery-and-reviews.md", "100644", "blob", "fb4caad40a3917f3a16b114d4e77a79d450c46d6", 4246),
        ("research/operations/cycles/20260913T005517Z-cycle65-artifacts", "040000", "tree", "a649339471de346bf69e195c2fd9e40f1fb606bb", 0),
        ("research/operations/cycles/20260913T005517Z-cycle65-pr26-external-anchor-and-reviews.md", "100644", "blob", "6524733808c5517188bfeac43f82734d0321f723", 3731),
        ("research/operations/cycles/20260913T015650Z-cycle66-artifacts", "040000", "tree", "ddec95e0808a1dfa0454bdbb920d3a26d38a902b", 0),
        ("research/operations/cycles/20260913T015650Z-cycle66-pr27-fixed-state-and-reviews.md", "100644", "blob", "2dde264af8865213a9b2ff1a50af1c6799f35c75", 3630),
        ("research/operations/cycles/20260913T025609Z-cycle67-artifacts", "040000", "tree", "5f1d9885dde81c2c634bae767f6a6dcc37d92c42", 0),
        ("research/operations/cycles/20260913T025609Z-cycle67-issuance-remediation-start.md", "100644", "blob", "2ac11d5aff2b7b00ea654aaeba125586ce0a7607", 907),
        ("research/operations/cycles/20260913T025609Z-cycle67-pr27-safety-pr28-remediation.md", "100644", "blob", "5a905258ceade6a244ce26b77804cbac6fd4ee65", 2904),
        ("research/operations/cycles/20260913T025609Z-cycle67-pr28-safety-start.md", "100644", "blob", "0cab208d9197143fd3c7e8df30a89f7f290bf4a3", 808),
        ("research/operations/cycles/20260913T025609Z-cycle67-start.md", "100644", "blob", "4f7e8a61556a2e7ba6c8a52170253d695db00f6a", 1104),
        ("research/operations/cycles/20260913T040426Z-cycle68-artifacts", "040000", "tree", "207c56ce9f26dc37d73fc276ede9f35fc747c7c8", 0),
        ("research/operations/cycles/20260913T040426Z-cycle68-pr28-safety-pr29-remediation.md", "100644", "blob", "6830f91d63e4c533f4a99cbd9cab2d1dd76ef695", 2239),
        ("research/operations/cycles/20260913T040426Z-cycle68-pr29-safety-start.md", "100644", "blob", "33a25df2c2e41e8c1327d1fcb32c5f3c8175bf03", 863),
        ("research/operations/cycles/20260913T040426Z-cycle68-process-remediation-start.md", "100644", "blob", "387adba85d3b245a834beb8d62e7ef3a58460520", 800),
        ("research/operations/cycles/20260913T040426Z-cycle68-start.md", "100644", "blob", "d0575cc6dd79d51ee979189f90cd1973f313359f", 940),
        ("research/operations/cycles/20260913T050446Z-cycle69-artifacts", "040000", "tree", "f82202bb550fd63ac132089c734276db27c6dcd4", 0),
        ("research/operations/cycles/20260913T050446Z-cycle69-pr29-metrology-recovery-start.md", "100644", "blob", "487e4c8261aadb0af56e6b4e6b4b11c8ebe23b09", 680),
        ("research/operations/cycles/20260913T050446Z-cycle69-pr29-metrology-rejection-and-correction.md", "100644", "blob", "9095c733ab19f40f338a4e81041da3b27b02e55a", 967),
        ("research/operations/cycles/20260913T050446Z-cycle69-pr29-metrology-start.md", "100644", "blob", "1f79b7477f61399cae269b55a98f9c9cccda9641", 553),
        ("research/operations/cycles/20260913T050446Z-cycle69-pr29-safety-metrology.md", "100644", "blob", "b52b99c485028314e2277fe01a5be14cc0ab0abe", 2720),
        ("research/operations/cycles/20260913T050446Z-cycle69-pr29-safety-pass.md", "100644", "blob", "5cd1b2d218e228bd0351441517502cf4bd8c73ec", 1141),
        ("research/operations/cycles/20260913T050446Z-cycle69-start.md", "100644", "blob", "756800283da9faad517efce00f45a403207ce3d2", 1026),
        ("research/operations/cycles/20260913T070402Z-cycle70-artifacts", "040000", "tree", "8e95e9f386b5e6af7c49c9735ba48d5aff562c43", 0),
        ("research/operations/cycles/20260913T070402Z-cycle70-external-authority-readiness-lifecycle.md", "100644", "blob", "df0efe9dada6774813470befde64a1b85ac471fb", 1132),
        ("research/operations/cycles/20260913T070402Z-cycle70-external-authority-readiness-reviews.md", "100644", "blob", "f676ecdf466c4233e5a19c76ab8b1ec2e93d2cb0", 3062),
        ("research/operations/cycles/20260913T070402Z-cycle70-lead-integrity-check.json", "100644", "blob", "97f8677ec39b0367c0eadfa92d7df6499a4ba4db", 2378),
        ("research/operations/cycles/20260913T070402Z-cycle70-review-starts.md", "100644", "blob", "936400f4a06397acf5707e4c2e8ddf99d16777b6", 692),
        ("research/operations/cycles/20260913T070402Z-cycle70-start.md", "100644", "blob", "39a8bc644be60c0c1d68a82fd0cfcc4b187086bb", 875),
        ("research/operations/cycles/20260913T075509Z-cycle71-artifacts", "040000", "tree", "7617eebe3a96f43b3b4b39e1a90fad7a22dc8000", 0),
        ("research/operations/cycles/20260913T075509Z-cycle71-readiness-evidence-recovery-v2.md", "100644", "blob", "3d229def5258ff08fdb527111847b686cbc69513", 4025),
        ("research/operations/cycles/20260913T075509Z-cycle71-readiness-v2-start.md", "100644", "blob", "8baf568ea383f588e6eb0863e21c76168995b9dd", 891),
        ("research/operations/cycles/20260913T075509Z-cycle71-recoveries.md", "100644", "blob", "b46e1eba276b35d58a4de9776da8e51efafb4a4e", 1119),
        ("research/operations/cycles/20260913T075509Z-cycle71-start.md", "100644", "blob", "d55a32a792c03a9e5976006bc7e7003aaf152c0a", 721),
        ("research/operations/cycles/20260913T090421Z-cycle72-artifacts", "040000", "tree", "c7b073eab48bf67e03f283585f38885eb9ccaa49", 0),
        ("research/operations/cycles/20260913T090421Z-cycle72-publication-recovery-start.md", "100644", "blob", "7bab9e1c9bafce829c700e86309da13ffda6772f", 791),
        ("research/operations/cycles/20260913T090421Z-cycle72-readiness-v2-reviews-and-provenance-recovery.md", "100644", "blob", "c16d853ce8ad457be079ecd62e653aac8ae8761f", 3611),
        ("research/operations/cycles/20260913T090421Z-cycle72-readiness-v2-reviews.md", "100644", "blob", "257f10bcd77f324d5ffdc24e0980eb8b20f30764", 1079),
        ("research/operations/cycles/20260913T090421Z-cycle72-start.md", "100644", "blob", "b60d1a4d6d6b192363660646e3c6249b164e26da", 1433),
        ("research/operations/cycles/20260913T095615Z-cycle73-artifacts", "040000", "tree", "8da83e0c611fe0d45d734084cdd3e1cd3752ab77", 0),
        ("research/operations/cycles/20260913T095615Z-cycle73-envelope-reviews-and-gate-adjudication.md", "100644", "blob", "b6932dff95c190b3300c0da3985ccf64ec0cf3a9", 3668),
        ("research/operations/cycles/20260913T095615Z-cycle73-envelope-reviews.md", "100644", "blob", "88dc83fa55b210928010077bb1aaead044d1c423", 726),
        ("research/operations/cycles/20260913T095615Z-cycle73-gate-adjudication-start.md", "100644", "blob", "27b322e7212e1dae8d0c2b0ad173aeeda0f1a837", 1165),
        ("research/operations/cycles/20260913T095615Z-cycle73-start.md", "100644", "blob", "cfdd854bcc85edbb8ed979ace7826d7be66d3170", 1052),
        ("research/operations/cycles/20260913T110330Z-cycle74-artifacts", "040000", "tree", "f89ea053049247dd5da995048ac749b025f7f45a", 0),
        ("research/operations/cycles/20260913T110330Z-cycle74-evidence-protocols-and-safety-rejection.md", "100644", "blob", "bc7d80c9c5d8c7c2516bdf924e5eb03b22f5cf6b", 3258),
        ("research/operations/cycles/20260913T110330Z-cycle74-protocol-publication.md", "100644", "blob", "2c5bffdbd281f1162e641222c864fbf955851232", 1519),
        ("research/operations/cycles/20260913T110330Z-cycle74-rpv009-safety-start.md", "100644", "blob", "aa4d3a069991f7de7ab74451cb90c4c1ca923cce", 740),
        ("research/operations/cycles/20260913T110330Z-cycle74-start.md", "100644", "blob", "fa45fcfc5a50943de0c20f8089656b7e275fb5e0", 1438),
        ("research/operations/cycles/20260913T115620Z-cycle75-artifacts", "040000", "tree", "cbf739ea85d9917b0724b6c743f514a64e97208f", 0),
        ("research/operations/cycles/20260913T115620Z-cycle75-rpv009-v2-and-source-protocol-rejections.md", "100644", "blob", "4755dd9faa08334c0484783f4fac567ece01e2a5", 3644),
        ("research/operations/cycles/20260913T115620Z-cycle75-rpv009-v2-safety-start.md", "100644", "blob", "0049b2697d47050aee352db7a37cb01e9fd3fdd5", 671),
        ("research/operations/cycles/20260913T115620Z-cycle75-start.md", "100644", "blob", "844697d4020f22c216fdca17b0c1157886db3e34", 1463),
        ("research/operations/cycles/20260913T115620Z-cycle75-v2-and-source-safety-publication.md", "100644", "blob", "0119c54cb9093fc167a02d2ca2f3743957cb2444", 1222),
        ("research/operations/cycles/20260913T122948Z-cycle76-artifacts", "040000", "tree", "95c94918cbca0b293030e72dbd44da39221f02b5", 0),
        ("research/operations/cycles/20260913T122948Z-cycle76-candidate-publication.md", "100644", "blob", "06b998d69bcf93957f972e0c2617c1d5db7adf43", 1824),
        ("research/operations/cycles/20260913T122948Z-cycle76-protocol-recoveries-and-v3-safety-rejection.md", "100644", "blob", "f9ba644713d254beec80829290d9d99943643ec3", 3733),
        ("research/operations/cycles/20260913T122948Z-cycle76-rpv009-v3-safety-start.md", "100644", "blob", "f4813e488e567475ed9dc0909b16ee439d6dcb2a", 763),
        ("research/operations/cycles/20260913T122948Z-cycle76-start.md", "100644", "blob", "df38de92586a9df06fd891037c7f59165ea59843", 927),
        ("research/operations/cycles/20260913T130343Z-cycle77-artifacts", "040000", "tree", "756bf868f058a201a14697c1d592eadb2ed956bb", 0),
        ("research/operations/cycles/20260913T130343Z-cycle77-rpv009-v4-and-source-safety.md", "100644", "blob", "c69ce74838213337afa852513df33da36230f17b", 2809),
        ("research/operations/cycles/20260913T130343Z-cycle77-rpv009-v4-safety-start.md", "100644", "blob", "42d57c53d7ccf2021c887c70e2ca7c12946e6bcb", 705),
        ("research/operations/cycles/20260913T130343Z-cycle77-start.md", "100644", "blob", "fea9e3479c34478644bb950df9d060df66a571ee", 968),
        ("research/operations/cycles/20260913T130343Z-cycle77-v4-and-source-safety-publication.md", "100644", "blob", "7c07edd359aade8eb292b06c4bffe9503bb5df1e", 1667),
        ("research/operations/cycles/20260913T140538Z-cycle78-artifacts", "040000", "tree", "06786a88f1871824162d48e2fa162bf1385ad872", 0),
        ("research/operations/cycles/20260913T140538Z-cycle78-candidates-and-safety-failure.md", "100644", "blob", "0c0fcf026e29b835127e5fd36ee9c4e4151a9712", 2120),
        ("research/operations/cycles/20260913T140538Z-cycle78-candidates.md", "100644", "blob", "13aa6df196b02f6ce1d0c0d03a2563b9ec8c2c4b", 1949),
        ("research/operations/cycles/20260913T140538Z-cycle78-rpv009-v5-safety-start.md", "100644", "blob", "520efed0d86d0d0e88a6fbd7e14a4fb0c3e5b9d7", 665),
        ("research/operations/cycles/20260913T140538Z-cycle78-start.md", "100644", "blob", "25f05e09b6e4f6bdf0ef628257490cfcf6eb8e50", 1150),
        ("research/operations/cycles/20260913T150548Z-cycle79-artifacts", "040000", "tree", "1d861a12cfa2fd0c91db32377a62b6d8f2065202", 0),
        ("research/operations/cycles/20260913T150548Z-cycle79-rpv009-v6-start.md", "100644", "blob", "fff3968c9443abb7a2376fed66404f108f989e4a", 1046),
        ("research/operations/cycles/20260913T150548Z-cycle79-safety-rejections-and-rpv009-v6.md", "100644", "blob", "283ba94861ba67834fe6b21c4c8d225bbd5b2dac", 4598),
        ("research/operations/cycles/20260913T150548Z-cycle79-safety-review-starts.md", "100644", "blob", "b068ab8a9e2a1172df138a4ff343a9027f21cac5", 1266),
        ("research/operations/cycles/20260913T153837Z-cycle80-artifacts", "040000", "tree", "680e72779500e5c6aa1083d9f0f8a323bb0ea15b", 0),
        ("research/operations/cycles/20260913T153837Z-cycle80-review-and-recovery-starts.md", "100644", "blob", "7cafa9a36d5a6db94de8a29d11cbc504bbf207d4", 1608),
        ("research/operations/cycles/20260913T153837Z-cycle80-rpv009-v6-safety-recovery-start.md", "100644", "blob", "18261b84776be2470efa48ddca091ffd0ffe0a25", 932),
        ("research/operations/cycles/20260913T153837Z-cycle80-v6-rejection-source-body-v4.md", "100644", "blob", "601a778502d209f5480d14db758b170199bac47c", 4190),
        ("research/operations/cycles/20260913T160648Z-cycle81-artifacts", "040000", "tree", "97ef6b6e3fbfc3f26a274da33ac4ffcebc8a686d", 0),
        ("research/operations/cycles/20260913T160648Z-cycle81-start.md", "100644", "blob", "f1867f42dc9ac13ea2f6f7d45afa067f94f9c761", 1371),
        ("research/operations/cycles/20260913T160648Z-cycle81-transition.md", "100644", "blob", "8c3621397ef64478855bffd9fea426625b6c0465", 1445),
        ("research/operations/cycles/20260913T160648Z-cycle81-v4-v7-safety-rejections.md", "100644", "blob", "88c2f619c6fda0f745e544f4bc290e8d8d242161", 4627),
        ("research/operations/cycles/20260913T170355Z-cycle82-artifacts", "040000", "tree", "8655accec44580cad9407f6ee50b8fecf6d6b318", 0),
        ("research/operations/cycles/20260913T170355Z-cycle82-start.md", "100644", "blob", "0fa5af1aad3351147cab5f63b92b10370495de5d", 1730),
        ("research/operations/cycles/20260913T170355Z-cycle82-transition.md", "100644", "blob", "57e9427c8d87413672a9e2a6a0e330a1b13283e2", 1283),
        ("research/operations/cycles/20260913T170355Z-cycle82-v8-safety-source-v5.md", "100644", "blob", "5b5d8298094ddd8d2e49afeea0aa70293f9577e4", 4391),
        ("research/operations/cycles/20260913T175941Z-cycle83-artifacts", "040000", "tree", "291c5e633b00d52fa96243c2edc0cb7c7d258acd", 0),
        ("research/operations/cycles/20260913T175941Z-cycle83-candidate-transition.md", "100644", "blob", "62daa1486f66954260ce14d2e1a83925939904cd", 1891),
        ("research/operations/cycles/20260913T175941Z-cycle83-rpv009-v9-safety-start.md", "100644", "blob", "963ed353f5d5f351ef628b079e8f0f42819bd6b2", 737),
        ("research/operations/cycles/20260913T175941Z-cycle83-start.md", "100644", "blob", "885d9a6a471e258a119013cc056353eee67ff9d2", 1670),
        ("research/operations/cycles/20260913T175941Z-cycle83-v9-source-v5-safety.md", "100644", "blob", "892a121a516c3328560da8ca7331360a3f29b703", 4730),
        ("research/operations/cycles/20260913T185706Z-cycle84-artifacts", "040000", "tree", "f5ce15627315d1000e20d567b33ea7e04e7a711d", 0),
        ("research/operations/cycles/20260913T185706Z-cycle84-source-v6-v9-safety.md", "100644", "blob", "6304a2b1925f1fa58a84c5559009f3677316574d", 3856),
        ("research/operations/cycles/20260913T185706Z-cycle84-start.md", "100644", "blob", "de42d82644b3efe766e61647038f8180211b40b2", 1606),
        ("research/operations/cycles/20260913T185706Z-cycle84-transition.md", "100644", "blob", "5f85817e0e4bb61064ed7682e1c8fbfcb8ea33ff", 1923),
        ("research/operations/cycles/20260913T185706Z-cycle84-v9-safety-recovery2-start.md", "100644", "blob", "aff208a33d95d6b7c73273c6db70fcc61041704b", 705),
        ("research/operations/cycles/20260913T200520Z-cycle85-artifacts", "040000", "tree", "910889af8fd0c56d1416b53614d81cc5d03d3baa", 0),
        ("research/operations/cycles/20260913T200520Z-cycle85-rpv10-and-source-v6-safety.md", "100644", "blob", "73fddfcf01be83ec4ec88d170cae477478bd04ba", 3249),
        ("research/operations/cycles/20260913T200520Z-cycle85-start.md", "100644", "blob", "bdb0ad28cc1759f14415f9f2ee9579130c1bf610", 1639),
        ("research/operations/cycles/20260913T210442Z-cycle86-artifacts", "040000", "tree", "c819ac1925b928bdf652305f8220418b47fa8a3d", 0),
        ("research/operations/cycles/20260913T210442Z-cycle86-lead-publication-integrity.json", "100644", "blob", "7bd9ba5237e431daaf341099ec59af849b3f4b39", 1593),
        ("research/operations/cycles/20260913T210442Z-cycle86-safety-reviews-and-recovery.md", "100644", "blob", "1dcb4542e0fb62ccff6fe72bb302a17302bd2d88", 3815),
        ("research/operations/cycles/20260913T210442Z-cycle86-start.md", "100644", "blob", "2d95713cc1e69de8deb3d8dbbaeb3d06cd0b4513", 1510),
        ("research/operations/cycles/20260913T215723Z-cycle87-artifacts", "040000", "tree", "b840079e2f2b74e2e209e4dc91e15910ffa27757", 0),
        ("research/operations/cycles/20260913T215723Z-cycle87-source-v6-metrology-rpv11-and-safety-failure.md", "100644", "blob", "191388f198dfd22164f9846fc5c3049c7eae02b6", 4200),
        ("research/operations/cycles/20260913T215723Z-cycle87-start.md", "100644", "blob", "15f32e13efd710f31b5f6acc13b04b65484c65a0", 1608),
        ("research/operations/cycles/20260913T223110Z-cycle88-artifacts", "040000", "tree", "f9ab3aff94f49665c12da4acb6cbe69112ffb9f5", 0),
        ("research/operations/cycles/20260913T223110Z-cycle88-start.md", "100644", "blob", "8f6fb813e583967e61f465df7b421842abdfdceb", 2045),
        ("research/operations/cycles/20260913T223110Z-cycle88-v11-safety-rejection-and-v12-failure.md", "100644", "blob", "e251b398098ede1b90802f50e31b34a9023d3c41", 4000),
        ("research/operations/cycles/20260913T230509Z-cycle89-artifacts", "040000", "tree", "ee9bddf966a8c46ad11018904e30d69be8dc34a0", 0),
        ("research/operations/cycles/20260913T230509Z-cycle89-rpv12-recovery-and-safety-rejection.md", "100644", "blob", "bb0c1aabebf63ca54969daf87278d1f8742a463f", 4449),
        ("research/operations/cycles/20260913T230509Z-cycle89-start.md", "100644", "blob", "9cd442a5bcbfe2de250f26c14bc2fcb4b190a926", 1486),
        ("research/operations/cycles/20260914T000707Z-cycle90-artifacts", "040000", "tree", "18581a8988e7e4831eebfac775425206a989698e", 0),
        ("research/operations/cycles/20260914T000707Z-cycle90-start.md", "100644", "blob", "8b8711a6429e48d0b9c4c02d5d802388878e411a", 1581),
        ("research/operations/cycles/20260914T000707Z-cycle90-v13-safety-rejection-and-v14-candidate.md", "100644", "blob", "359b1ff8e92e6c72703528eb9e6f60a3436b3733", 4465),
        ("research/operations/cycles/20260914T010658Z-cycle91-artifacts", "040000", "tree", "9f163d4a3c3d0c9eb875236b22bf5a1ff6574260", 0),
        ("research/operations/cycles/20260914T010658Z-cycle91-start.md", "100644", "blob", "dbd0c825e84d5992be26f105fb146fe0b1a8a48a", 1313),
        ("research/operations/cycles/20260914T010658Z-cycle91-v14-review-and-publication-integrity-failure.md", "100644", "blob", "f2e32033c781280b0b7802cb819660c3752edfd4", 4403),
        ("research/operations/cycles/20260914T020002Z-cycle92-artifacts", "040000", "tree", "0d0b6a41b0fd55d23d8d3f8d0bc7465bf25489a6", 0),
        ("research/operations/cycles/20260914T020002Z-cycle92-integrity-recovery-candidate-and-safety-rejection.md", "100644", "blob", "4ab409c95722b917c9aa1cadde2110eba6197c24", 5904),
        ("research/operations/cycles/20260914T020002Z-cycle92-start.md", "100644", "blob", "1adb955e497fcb90f04b06e0b2b964b58cb3ca8d", 1377),
        ("research/operations/cycles/20260914T024049Z-cycle93-artifacts", "040000", "tree", "9fa16ac4d4054d36515b4698340a71676c3a181d", 0),
        ("research/operations/cycles/20260914T024049Z-cycle93-remediation-and-exact-head-safety-pass.md", "100644", "blob", "e089f84819880dc2b9c70890386d70a72e3dff00", 4893),
        ("research/operations/cycles/20260914T024049Z-cycle93-start.md", "100644", "blob", "7e5628de229bf3467810109f4fb3680a8fbfde75", 1118),
        ("research/operations/cycles/20260914T035620Z-cycle94-artifacts", "040000", "tree", "db472ed56107ef2471497c4031ec5c33eeeb0800", 0),
        ("research/operations/cycles/20260914T035620Z-cycle94-exact-head-metrology-pass.md", "100644", "blob", "834a9be4241525da885c45d018a5cad33163f4bf", 4175),
        ("research/operations/cycles/20260914T035620Z-cycle94-start.md", "100644", "blob", "50a4d1c13d0a2cc302a3e5ec440829a5512ac3d2", 2025),
        ("research/operations/cycles/20260914T050124Z-cycle95-artifacts", "040000", "tree", "171db59f68e21419178f707c4f7d0c60004dd6ce", 0),
        ("research/operations/cycles/20260914T050124Z-cycle95-source-body-resolution-and-safety.md", "100644", "blob", "4b1ad648e77bbbba503d065e15c3468449a79259", 5303),
        ("research/operations/cycles/20260914T050124Z-cycle95-source-body-resolution-start.md", "100644", "blob", "50168de281b5171b3ed721a9f0f1dbbd01776c51", 1144),
        ("research/operations/cycles/20260914T061241Z-cycle96-artifacts", "040000", "tree", "0d4d0ed0b33670bb68a316e4a9315a5f65c736f2", 0),
        ("research/operations/cycles/20260914T061241Z-cycle96-authority-join-rejection-and-v2-recovery.md", "100644", "blob", "b906f67d9a110b9264a98e1f486028f98901355a", 5267),
        ("research/operations/cycles/20260914T061241Z-cycle96-source-body-authority-join-start.md", "100644", "blob", "e7e6f5802d642881440bf06c5d45c78fea649569", 1586),
        ("research/operations/cycles/20260914T071037Z-cycle97-artifacts", "040000", "tree", "dc109c29a70100c52e0d73306921a10eb4d515da", 0),
        ("research/operations/cycles/20260914T071037Z-cycle97-v2-safety-rejection-v3-recovery.md", "100644", "blob", "610e5f09581ce7fbdd91db2a3fe47dc7e51a3683", 4592),
        ("research/operations/cycles/20260914T071037Z-cycle97-v2-safety-start.md", "100644", "blob", "ebd0140a273524b32fade4809ea9674d9252b83f", 2321),
        ("research/operations/cycles/20260914T085516Z-cycle98-artifacts", "040000", "tree", "7573306c11bfc69245f3bc2c5f2c62ca0e4be428", 0),
        ("research/operations/cycles/20260914T085516Z-cycle98-v4-design-execution-host-blocked-start.md", "100644", "blob", "e302792e18f1ff2f61cbc07b474ae71a617f0b42", 2352),
        ("research/operations/cycles/20260914T085516Z-cycle98-v4-design-execution-host-blocked.md", "100644", "blob", "4f3d2983697b6044f5a5002efa6d918fbdb536bc", 4462),
        ("research/operations/cycles/20260914T095745Z-cycle99-artifacts", "040000", "tree", "a2f92d37f6295aaa9446c38826136807324373e1", 0),
        ("research/operations/cycles/20260914T095745Z-cycle99-authority-join-v4-start.md", "100644", "blob", "f5ba36c8a01c255e4a54c18aed268ea237655bde", 2361),
        ("research/operations/cycles/20260914T095745Z-cycle99-v4-candidate-and-safety-rejection.md", "100644", "blob", "86f7e7d41f5c979932e8ce50e9018c62340743c4", 5161),
        ("research/operations/cycles/20260914T110446Z-cycle100-artifacts", "040000", "tree", "8681b982b0566f6b6f56702def1db83de2a5f05c", 0),
        ("research/operations/cycles/20260914T110446Z-cycle100-authority-join-v5-start.md", "100644", "blob", "735d137e77a77622572a39da2973434065c15208", 1964),
        ("research/operations/cycles/20260914T110446Z-cycle100-v5-candidate-and-safety-rejection.md", "100644", "blob", "15b8db2a2068def1afcaf4f83b884dd1daed9193", 5259),
        ("research/operations/cycles/20260914T115620Z-cycle101-artifacts", "040000", "tree", "b6712891f2b441704b16420d74b5eca5928695ba", 0),
        ("research/operations/cycles/20260914T115620Z-cycle101-authority-join-v6-start.md", "100644", "blob", "6a0f5c102f5ce6bb8680c83413f7335a52de05e4", 2427),
        ("research/operations/cycles/20260914T115620Z-cycle101-v6-candidate-and-safety-findings.md", "100644", "blob", "302e5bcec8e5d9c9c4c7b51ecdd6a799cfd7cabc", 5626),
        ("research/operations/cycles/20260914T130048Z-cycle102-artifacts", "040000", "tree", "1eb8c3ab9d563ef4c1ba12a789f66e1c90576709", 0),
        ("research/operations/cycles/20260914T130048Z-cycle102-authority-join-v7-design-only.md", "100644", "blob", "f53855c0947a78ab6bda846016c341c5651615d0", 3153),
        ("research/operations/cycles/20260914T130048Z-cycle102-authority-join-v7-start.md", "100644", "blob", "8e4bd5d5c059e8d3113253f0415e2370fbac2757", 2014),
        ("research/operations/cycles/20260914T140100Z-cycle103-artifacts", "040000", "tree", "6f39ee0fffd8c92fa15b55e9a53099364bded0d5", 0),
        ("research/operations/cycles/20260914T140100Z-cycle103-authority-join-v7-policy-contradiction.md", "100644", "blob", "6a4c836f9da3ade5fe4f90fd9c91de86334dfd48", 4846),
        ("research/operations/cycles/20260914T140100Z-cycle103-authority-join-v7-start.md", "100644", "blob", "3d33ddb3e0b62aa12ea037c74c41fc0fbf578dd6", 1376),
        ("research/operations/cycles/20260914T145559Z-cycle104-artifacts", "040000", "tree", "2fa978b78fea306506e281ac2a05c8fc9413f1c6", 0),
        ("research/operations/cycles/20260914T145559Z-cycle104-independent-path-policy-reviews.md", "100644", "blob", "4835ff0a2cea57b2baf27be40a29481b1106ea7b", 5691),
        ("research/operations/cycles/20260914T145559Z-cycle104-policy-review-start.md", "100644", "blob", "586a7c1f55702133d075d14cf94f6db3cb5b458c", 1287),
        ("research/operations/cycles/20260914T160412Z-cycle105-implementation-complete-safety-start.json", "100644", "blob", "5a74bfb9773b531330d2b04db34de65d7b9a27da", 1169),
        ("research/operations/cycles/20260914T160412Z-cycle105-lifecycle-start.json", "100644", "blob", "623cc0f4b8ea2e7310b2043501bd1d3a73ba1d17", 1419),
        ("research/operations/cycles/20260914T160412Z-cycle105-path-policy-v2-candidate-safety-rejection.md", "100644", "blob", "91a0e0a94ee4ec5bc722688f53eb0f06faeddbca", 4589),
        ("research/operations/cycles/20260914T160412Z-cycle105-safety-filter-failure.json", "100644", "blob", "10933530b59b75ba278fa07b3dd8fb9a9113bf37", 732),
        ("research/operations/cycles/20260914T160412Z-cycle105-safety-recovery-start.json", "100644", "blob", "ca080c518983e1c9d6d4c94d96ab48dcf28284dd", 773),
        ("research/operations/cycles/20260914T170449Z-cycle106-authority-path-v3-candidate-safety-rejection.md", "100644", "blob", "d25918496efab7094a6aaf200401df4ef135a940", 4538),
        ("research/operations/cycles/20260914T170449Z-cycle106-implementation-complete-safety-start.json", "100644", "blob", "6ee515022e4c7af0d093402ed7beadf15519ddf4", 1115),
        ("research/operations/cycles/20260914T170449Z-cycle106-lifecycle-start.json", "100644", "blob", "de091e23943abc4f25c83885b34cb4c3fb32e462", 1340),
        ("research/operations/cycles/20260914T175548Z-cycle107-bounded-remediation-and-workbench-review.md", "100644", "blob", "f489cc447be4c3173ba2092748275beef6112e1d", 4851),
        ("research/operations/cycles/20260914T175548Z-cycle107-lifecycle-start.json", "100644", "blob", "12d09b98b5de76be0dc77c5421ac7554889899cf", 1265),
        ("research/operations/cycles/20260914T175548Z-cycle107-pr2-workbench-review-start.json", "100644", "blob", "367a40daf92cdb9fc19390d45cd4e58a0fc761ac", 879),
        ("research/operations/cycles/20260914T175548Z-cycle107-v4-failure-close.json", "100644", "blob", "c6f2b1de22e42630a57c8e1c70bbf5031e60264a", 1100),
        ("research/operations/cycles/20260914T185836Z-cycle108-lifecycle-start.json", "100644", "blob", "d173b3768dc660a32a3587e9848cf2b06147e99a", 2682),
        ("research/operations/cycles/20260914T185836Z-cycle108-v4-safety-pass-and-workbench-candidate.md", "100644", "blob", "caf8c3ff930351e2d724aa53dd7ea38fbd9f6cc4", 6509),
        ("research/operations/cycles/20260914T200155Z-cycle109-lifecycle-start.json", "100644", "blob", "23a8e6654d9a582ed4b390438ae832eaca1748e2", 2346),
        ("research/operations/cycles/20260914T200155Z-cycle109-metrology-pass-workbench-repro-rejection.md", "100644", "blob", "e2eaead078b7669b60a728c3346f739fae659cea", 5718),
        ("research/operations/cycles/20260914T205628Z-cycle110-workbench-cas-safety-and-source-rights.md", "100644", "blob", "bb8fbbf6c0d9f4b428c1e109a5e68773cc161f2a", 5624),
        ("research/operations/cycles/20260914T215606Z-cycle111-pr38-repro-and-mapping-rejection.md", "100644", "blob", "750b2667fe896bd3c6c1c9f9e82bf6e3605382da", 4746),
        ("research/operations/cycles/20260914T230400Z-cycle112-mapping-v2-rejected-root-contract-documented.md", "100644", "blob", "1ab2f99bc7b3546ac4732c90b8ed3d8abba931c1", 4762),
        ("research/operations/cycles/20260915T000503Z-cycle113-mapping-v3-and-root-contract-rejections.md", "100644", "blob", "4da7e77de2ccc1a6be20034469306148917eed89", 4244),
        ("research/operations/cycles/20260915T010331Z-cycle114-mapping-v4-safety-rejection-root-v2.md", "100644", "blob", "4a986a9b93108d9de296210b6a94b5fa3efcb409", 4536),
        ("research/operations/cycles/20260915T015545Z-cycle115-mapping-v5-and-pr44-independent-rejections.md", "100644", "blob", "fa21aa0c00a44f0cf614aec094de42f43f774824", 4464),
        ("research/operations/cycles/20260915T025630Z-cycle116-mapping-v5-independent-rejections-root-v3.md", "100644", "blob", "74fea0c749b5990fcba76128a7a76d436be526c1", 3975),
        ("research/operations/cycles/20260915T035727Z-cycle117-mapping-v6-and-pr46-repro-rejection.md", "100644", "blob", "626972834886d65fedf4c1b63cd3bee99242759e", 3329),
        ("research/operations/cycles/20260915T045542Z-cycle118-pr47-reviews-and-root-contract-v4.md", "100644", "blob", "6e594c7ac1418da0e1c7548b277f9db6cabc172f", 3413),
        ("research/operations/cycles/20260915T055505Z-cycle119-mapping-v7-and-pr48-independent-passes.md", "100644", "blob", "78a5b273672c970d2e873a5107cc1e99599a9624", 3266),
        ("research/operations/cycles/20260915T071335Z-cycle120-pr49-reviews-and-mapping-v8.md", "100644", "blob", "1c5123ad3b36141a6f45ecb1eb67f1af83815c40", 3144),
        ("research/operations/cycles/20260915T090428Z-cycle121-pr50-reviews-and-mapping-v9.md", "100644", "blob", "576939d4edd7899ad88d471cfad35264bcdaa890", 2716),
        ("research/operations/cycles/20260915T100347Z-cycle122-pr51-independent-reviews.md", "100644", "blob", "13044b9ce9b2cac6ff17fa821fae31dcf69b4429", 2674),
        ("research/operations/cycles/20260915T103425Z-cycle123-mapping-v10-and-reviews.md", "100644", "blob", "701b09bd7434488e2176232b756cf19d17a7e5c4", 3208),
        ("research/operations/cycles/20260915T110924Z-cycle124-mapping-v11-safety-pass-metrology-reject.md", "100644", "blob", "190c2dcde304b1a3422ed7311052d8122a89b9a2", 3640),
        ("research/operations/cycles/20260915T130328Z-cycle125-mapping-v12-reviews.md", "100644", "blob", "5be1a4826acbf19d522db7bbae10dd3b6dbb1786", 3550),
        ("research/operations/cycles/20260915T133531Z-cycle126-mapping-v13-reviews.md", "100644", "blob", "9260377c1cacfdec0873deab08ff3b8162118e3c", 6132),
        ("research/operations/cycles/20260915T141011Z-cycle127-mapping-v14-reviews.md", "100644", "blob", "96c684389320e2f8c2c60d6f2638e79e6650d122", 6936),
        ("research/operations/cycles/20260915T155556Z-cycle128-mapping-v15-safety-pass-metrology-reject.md", "100644", "blob", "70f59d516201bb5fcfb05fade016e14dfc589622", 6127),
        ("research/operations/cycles/20260915T165833Z-cycle129-artifacts", "040000", "tree", "afc2e9b369b809cfa34b85fb548fdbaa21699795", 0),
        ("research/operations/cycles/20260915T165833Z-cycle129-mapping-v16-metrology-rejection.md", "100644", "blob", "c07c38773db5fd90345ecf379fcfed12fc9a9f6f", 5525),
        ("research/operations/cycles/20260915T185823Z-cycle130-artifacts", "040000", "tree", "73e1aa36ab5cd9f05b6d8908cfad70fbf48201d0", 0),
        ("research/operations/cycles/20260915T185823Z-cycle130-mapping-v17-independent-rejections.md", "100644", "blob", "09a176026477e347649a7260dfe36a8010322d2d", 5314),
        ("research/operations/cycles/20260915T200940Z-cycle131-artifacts", "040000", "tree", "560d9a1aa7935bc846eedac042249c3756aaee65", 0),
        ("research/operations/cycles/20260915T200940Z-cycle131-mapping-v18-independent-passes.md", "100644", "blob", "0fd81e7390aa3ea7703957dab3c882f7229ea37e", 5206),
        ("research/operations/cycles/20260915T220753Z-cycle132-artifacts", "040000", "tree", "40abd35bd6803a3893e5ee9466b0d1c659965bc1", 0),
        ("research/operations/cycles/20260915T220753Z-cycle132-integration-pr61-reviews.md", "100644", "blob", "289d54308da3355480538473c204d6ba06829d18", 5983),
        ("research/operations/cycles/20260915T230018Z-cycle133-artifacts", "040000", "tree", "e1a46793e9600107b8b8d25433394822cc7564d6", 0),
        ("research/operations/cycles/20260915T230018Z-cycle133-pr62-verifier-v2-reviews.md", "100644", "blob", "62eaecc90757086b0947b20ce7b400155899db20", 5258),
        ("research/operations/cycles/20260916T000446Z-cycle134-artifacts", "040000", "tree", "bde9c66521d814b3317fa56987fc376a5f7be43c", 0),
        ("research/operations/cycles/20260916T000446Z-cycle134-pr63-verifier-v3-reviews.md", "100644", "blob", "f2f945eb14708930e265e2ab6c132d6f466f9889", 4308),
        ("research/operations/cycles/20260916T010605Z-cycle135-pr64-verifier-v4-reviews.md", "100644", "blob", "a60bd76d9e1128e656e05f66ee5a71828ebc987b", 4993),
        ("research/operations/cycles/20260916T020623Z-cycle136-pr65-verifier-v5-reviews.md", "100644", "blob", "3834aaaad7647e0320b0906240d68244699808eb", 5283),
        ("research/operations/cycles/20260916T025659Z-cycle137-pr68-verifier-v6-1-candidate.md", "100644", "blob", "5a856d32a3602b3951b3b36bd1e9f723011d2176", 5409),
        ("research/operations/cycles/20260916T040711Z-cycle138-pr68-reviews-and-verifier-v7.md", "100644", "blob", "be4ab19b2d935fd0ebd12ee67822d8f399966085", 6013),
        ("research/operations/cycles/20260916T050725Z-cycle139-pr69-reviews-and-verifier-v8.md", "100644", "blob", "6af13ea8e9d915a085ccca1631c71cc6f5bf3df1", 5805),
        ("research/operations/cycles/20260916T062029Z-cycle140-pr70-independent-reviews.md", "100644", "blob", "b7f030eb23cdc3d03720477169929b15f743cd5e", 4368),
        ("research/operations/cycles/20260916T070157Z-cycle141-topology-gates-source-acquisition.md", "100644", "blob", "0d10b28336849856a649d16b36a4b0958a6a0369", 3937),
        ("research/operations/cycles/20260916T074246Z-cycle142-brahma-contract-v9-independent-rejections.md", "100644", "blob", "6a7f82edce7f22d23e41b1809df8f246b4f48d74", 4786),
        ("research/operations/cycles/20260916T095724Z-cycle143-brahma-contract-v10-metrology-rejection.md", "100644", "blob", "766fbf33d06fcf88fcea866186e9a4ca8d7b0c4e", 3547),
        ("research/operations/cycles/20260916T105539Z-cycle144-brahma-contract-v11-safety-rejection.md", "100644", "blob", "1374dd3329221912609cb1c394519f2424d6af2a", 4443),
        ("research/operations/cycles/20260916T114508Z-cycle145-brahma-contract-v12-safety-rejection.md", "100644", "blob", "2f19ec1fd4d049396d80bc70671d614321ccfd41", 4139),
        ("research/operations/cycles/20260916T122357Z-cycle146-brahma-contract-v13-safety-rejection.md", "100644", "blob", "35fdc414f2b0841976c53405e1b2979735ab73ae", 4173),
        ("research/operations/cycles/20260916T140333Z-cycle147-brahma-contract-v14-independent-rejections.md", "100644", "blob", "f2ce6530bb9c353042238c4d27c50f1b3e9f7d96", 3769),
        ("research/operations/cycles/20260916T150109Z-cycle148-brahma-contract-v15-candidate.md", "100644", "blob", "be060fd188913287ae571d261ff3517ecbc2d0d4", 2332),
        ("research/operations/cycles/20260916T150109Z-cycle148-brahma-contract-v15-independent-reviews.md", "100644", "blob", "97aa55f61fabdf061dcc072022650a8ce30b13d1", 4072),
        ("research/operations/cycles/20260916T160016Z-cycle149-brahma-contract-v16-runtime-limit-checkpoint.md", "100644", "blob", "d577b3dedf28a75f5c301fb009ad89127d8090b5", 3445),
        ("research/operations/cycles/20260916T190157Z-cycle150-pr78-lead-publication-audit.md", "100644", "blob", "cc126d7320dae376e4481ba5e4f254f9a9a06d0f", 3891),
        ("research/operations/cycles/20260916T195917Z-cycle151-pr78-recorded-evidence-consistency-audit.md", "100644", "blob", "605ef3359444ad03c355df4b745a632a51f9e6f6", 5472),
        ("research/operations/cycles/20260916T210445Z-cycle152-artifacts", "040000", "tree", "8cd4332c0dbe897becebd007313eaf81e3656c47", 0),
        ("research/operations/cycles/20260916T210445Z-cycle152-pr78-root-helper-lead-probe-failure.md", "100644", "blob", "471afd99aa9518104dabaf76c2beb9285005f675", 4557),
        ("research/operations/cycles/20260916T220452Z-cycle153-artifacts", "040000", "tree", "1bbe38467e20923a73c65c69073d624d89c122f6", 0),
        ("research/operations/cycles/20260916T220452Z-cycle153-contract-v17-reference-remediation-proof.md", "100644", "blob", "13cb69f38b16981ee618a2cdef180adf29aead70", 5113),
        ("research/operations/cycles/20260916T230344Z-cycle154-artifacts", "040000", "tree", "4fa30f929b019770a51fcfdf429ee9bc5396a9ad", 0),
        ("research/operations/cycles/20260916T230344Z-cycle154-contract-v17-independent-rejections.md", "100644", "blob", "361e879ac385936bc0cf0d16bd969cd0cce5acc5", 4858),
        ("research/operations/cycles/20260917T000034Z-cycle155-artifacts", "040000", "tree", "2fbec0624972e9b3432c35cb1fd68f70c051d00b", 0),
        ("research/operations/cycles/20260917T000034Z-cycle155-contract-v18-independent-reviews.md", "100644", "blob", "d3f3e16d8904cb6514c84ebe1dc6e50a685a36cc", 3412),
        ("research/operations/cycles/20260917T011923Z-cycle156-artifacts", "040000", "tree", "e2b270ab19f629957e0fbae18f655ee43b8a4add", 0),
        ("research/operations/cycles/20260917T011923Z-cycle156-pr82-independent-reviews-and-integration-audit.md", "100644", "blob", "5052caa2c1b1f00fca28bd38457b3c635e7f5e02", 5782),
        ("research/operations/cycles/20260917T020805Z-cycle157-artifacts", "040000", "tree", "77dd8279c9210ff18a43e89b9b7d2e18418e93de", 0),
        ("research/operations/cycles/20260917T020805Z-cycle157-pr85-supplemental-negative-and-latest-head-reconciliation.md", "100644", "blob", "8b6a81c2010b6639eda0ae0199b3c93a4ef580cf", 6861),
        ("research/operations/cycles/20260917T022210Z-cycle157-concurrent-v20-implementer-checkpoint.md", "100644", "blob", "100e5332c32f81752fe1645e3b5c6a0b7f74401d", 2873),
        ("research/operations/cycles/20260917T024218Z-cycle157-pr86-unicode-v20-final-reviews.md", "100644", "blob", "6c75674dcd1db079a900a930489ad5b15301da51", 7400),
        ("research/operations/cycles/20260917T033928Z-cycle158-pr89-source-mapping-authority-recovery.md", "100644", "blob", "6847e54bc39b00b011024767cd5b07d655005c39", 6988),
        ("research/operations/cycles/20260917T041059Z-cycle159-pr2-workbench-rejection-and-integration-audit.md", "100644", "blob", "d3ab75454eda92e23b7055ded0c7a2762d1d5fb9", 8446),
        ("research/operations/cycles/20260917T053953Z-cycle160-pr91-workbench-recovery-rejected.md", "100644", "blob", "7732019adc8824e5a3b00b557d505a8dfb7ffa3b", 9604),
        ("research/operations/cycles/20260917T062934Z-cycle161-pr92-import-closure-ci-and-review-blocked.md", "100644", "blob", "a5dff8b4f364bc2068bfab52745218149f281b78", 4896),
        ("research/operations/cycles/20260917T065158Z-cycle162-pr93-source-pin-recovery-reviews.md", "100644", "blob", "58b5e3d44caf18bc8d698b55caf10e5e6038b501", 8340),
        ("research/operations/cycles/20260917T072201Z-cycle163-pr94-ci-safety-metrology-blocked.md", "100644", "blob", "53af6f249ac81f1fcc024c8fa058e32bffe3d6ab", 6152),
        ("research/operations/cycles/20260917T081015Z-cycle164-pr94-metrology-pass.md", "100644", "blob", "b5729ced268572ed8ffa6e66ba452129efa3cbbe", 5002),
        ("research/operations/cycles/20260917T092228Z-cycle165-pr95-integration-reviews.md", "100644", "blob", "25d369fd5ef05e5d79560ac648b7ba416d8c73ee", 8206),
        ("research/operations/cycles/20260917T094908Z-cycle166-pr96-brahma-closure-rejected.md", "100644", "blob", "a23e77f58a43c6df0635a379068f2c1f3123d110", 7935),
        ("research/operations/cycles/20260917T102439Z-cycle167-pr97-safety-rejected.md", "100644", "blob", "d7fc48b7367ecf603ada3466d2303d387108e395", 7716),
        ("research/operations/cycles/20260917T111614Z-cycle168-pr98-safety-rejected.md", "100644", "blob", "56abd3d27acdaccca7acfd2dafdbee963c2b345c", 7460),
        ("research/operations/cycles/20260917T122639Z-cycle169-pr99-metrology-rejected-safety-blocked.md", "100644", "blob", "5e4efb1668d62d75297e0de9b34d874c8c7d4006", 7235),
        ("research/operations/cycles/20260917T132653Z-cycle170-pr101-bytecode-authority-rejected.md", "100644", "blob", "89169bc772d9971d07ca7a237bd3ddbcea77ccd7", 8499),
        ("research/operations/cycles/20260917T141723Z-cycle171-pr103-launcher-authority-rejected.md", "100644", "blob", "3585e0aa029ab07634a51ad18b4fb6db7ab622b4", 9446),
        ("research/operations/cycles/20260917T153617Z-cycle172-pr105-launch-receipt-rejected.md", "100644", "blob", "c8503a651d12126acd5813f13a86276d877aeade", 7536),
        ("research/operations/cycles/20260917T161936Z-cycle173-pr106-nonauth-metadata-reviews.md", "100644", "blob", "3a3618d2c6718b1ef69c072ed1e1ee254cd506ce", 7729),
        ("research/operations/cycles/20260917T170927Z-cycle174-pr106-lineage-integration-audit.md", "100644", "blob", "f57095f6154fb66617496e63c78dcfe300cfa170", 7731),
        ("research/operations/cycles/20260917T181114Z-cycle175-pr106-scientific-gates-audit.md", "100644", "blob", "69e67dcfebb54cc6e14283f46f9c135ee74c2c66", 8228),
        ("research/operations/cycles/20260917T190620Z-cycle176-nist-rights-acquisition-gate.md", "100644", "blob", "ff8d7abb3602d99dd0633170073e22b88d60c650", 9602),
        ("research/operations/cycles/20260917T200751Z-cycle177-rights-compatible-source-equivalence-and-gpo-signature.md", "100644", "blob", "1d0e23ef1533c4602ff2bbc5347c41ab1949c203", 8862),
        ("research/operations/cycles/20260917T211031Z-cycle178-gpo-independent-chain-and-version-identity-blocker.md", "100644", "blob", "acd16b31d8a6063f531dc5f1eb8b1cab0153e4f8", 10261),
        ("research/operations/cycles/20260917T221805Z-cycle179-govinfo-cross-rendition-corruption-and-xml-candidate.md", "100644", "blob", "c86c6a2bebe3b93bff6d5a8e754a7b8bc6a08278", 11620),
        ("research/operations/cycles/20260917T230610Z-cycle180-govarchive-independent-body-corroboration.md", "100644", "blob", "7cc8a8cce0a234d70d86f4888392630f3f98d81c", 13059),
        ("research/operations/cycles/20260918T000337Z-cycle181-archival-warc-and-canonicalization-gate.md", "100644", "blob", "01684e551c57104cb3263f01cb6dfdb01a8fcaa8", 12969),
        ("research/operations/cycles/20260918T011417Z-cycle182-govinfo-xml-authentication-and-evidence-class.md", "100644", "blob", "3c094ceea1f36e1c11eb2a81d50fb58a629efa83", 15493),
        ("research/operations/cycles/20260918T021428Z-cycle183-govinfo-openapi-signing-policy-audit.md", "100644", "blob", "83dd1e453b0978d37f14680fbe774e4792fc6d4b", 13302),
        ("research/operations/cycles/20260918T031725Z-cycle184-publisher-manifest-contract-candidate.md", "100644", "blob", "76fdf0e16af1e0fce5999a3c6f8ad4c2a8f94e5f", 11753),
        ("research/operations/cycles/20260918T040724Z-cycle185-pr107-integration-boundary-audit.md", "100644", "blob", "0830c11ad99fbbcad10b3f4b838fbcc5b11ec554", 9083),
        ("research/operations/cycles/20260918T052848Z-cycle186-pr109-sidecar-ci-reviewed-candidate.md", "100644", "blob", "5be54e0ebcb7bd4750a6a84e24db0d197d6bc88c", 9820),
        ("research/operations/cycles/20260918T060653Z-cycle187-pr109-zero-job-workflow-rejection.md", "100644", "blob", "11f91829d11d3a042ccd4d4558a370f194e8ede6", 10908),
        ("research/operations/cycles/20260918T071758Z-cycle188-pr110-workflow-recovery-safety-rejected.md", "100644", "blob", "eb981c665cc7297eaad35316b8d69c7c9095120c", 8282),
        ("research/operations/cycles/20260918T081628Z-cycle189-pr112-closed-scanner-rejected.md", "100644", "blob", "dae55032e744d8cc8cea185e0224ca3fa83f25a3", 8537),
        ("research/operations/cycles/20260918T092342Z-cycle190-pr114-yaml-semantic-contract-rejected.md", "100644", "blob", "f53020ea8078d4625ec1956e422360e799014313", 9971),
        ("research/operations/cycles/20260918T103244Z-cycle191-pr116-parser-lock-integration-rejected.md", "100644", "blob", "4f7cafe0dec75fa2bf8562460594c40322997788", 8378),
        ("research/operations/cycles/20260918T110058Z-cycle192-pr117-runtime-provenance-safety-rejected.md", "100644", "blob", "46cc3f5c40db0e07cf7fee4ce30fb2ef47689af2", 9222),
        ("research/operations/cycles/20260918T122314Z-cycle193-pr119-executed-code-provenance-rejected.md", "100644", "blob", "d73d6c4881a06455c9dba29e86d8f5baed4ee138", 9960),
        ("research/operations/cycles/20260918T133242Z-cycle194-pr121-dedicated-ci-rejected.md", "100644", "blob", "de2b6aed1c56e550729c9d7c0391b9ad7fffe4b4", 7317),
        ("research/operations/cycles/20260918T135510Z-cycle195-pr122-reviewed-executed-source-recovery.md", "100644", "blob", "471cb0d7d1ef1a7c2bd8b1a386c3e4fb80f5a4ff", 9283),
        ("research/operations/cycles/20260918T141856Z-cycle196-pr122-integration-boundary-rejected.md", "100644", "blob", "17fecbddb6c021b7c726fac3fa33ede88f3d0c32", 8559),
        ("research/operations/cycles/20260918T153006Z-cycle197-pr124-integration-contract-safety-rejected.md", "100644", "blob", "1974bfc9cc003b891f7cf25b9bb0c712a484d2e4", 7365),
        ("research/operations/cycles/20260918T161810Z-cycle198-pr126-receipt-runtime-rejected.md", "100644", "blob", "eda78afa6e68ba509a7a9f77262ed67da43d3fe0", 6510),
        ("research/operations/cycles/20260918T172525Z-cycle199-pr128-runtime-compatibility-rejected.md", "100644", "blob", "1d399e7e92b5ddba27baeadef378c4f805d0921e", 6590),
        ("research/operations/cycles/20260918T181929Z-cycle200-pr130-bootstrap-inventory-rejected.md", "100644", "blob", "4c0382a9899fdd18ff65eb901a44b1f6b20fae21", 6410),
        ("research/operations/cycles/20260918T192034Z-cycle201-pr131-runtime-inventory-reviewed.md", "100644", "blob", "033d6eaac9ca8933a4892957290223b33f43c6f7", 9583),
        ("research/operations/cycles/20260918T201050Z-cycle202-pr131-integration-boundary-rejected.md", "100644", "blob", "9b13a483a2c831771be263d24bc07ba65d616850", 9270),
        ("research/operations/cycles/20260918T212148Z-cycle203-pr132-semantic-closure-rejected.md", "100644", "blob", "b8e7b1159ca5387919f5bc1bd472ccfe6feff418", 8412),
        ("research/operations/cycles/20260918T215202Z-cycle204-pr133-ledger-provenance-rejected.md", "100644", "blob", "a3c61c26c9b8d66590016d7b620134b0a755dc8f", 8393),
        ("research/operations/cycles/20260918T221809Z-cycle205-pr135-canonical-event-origin-rejected.md", "100644", "blob", "f8dd6946b0c9f9b2f826144f8a301417a2c5c8d5", 9044),
        ("research/operations/cycles/20260918T231634Z-cycle206-pr136-git-object-provenance-rejected.md", "100644", "blob", "3b405ba7fc73993274e2e9a4fabf3a2bc9ac3be9", 9274),
        ("research/operations/cycles/20260919T002743Z-cycle207-pr138-type-resource-ledger-rejected.md", "100644", "blob", "8ec423c700b7a40e4740fdbd0c53f651fe16e637", 9528),
        ("research/operations/cycles/20260919T012627Z-cycle208-pr139-cycle207-ledger-omission-rejected.md", "100644", "blob", "a3f946f062e6981711d1ddfd2b74b52883e51594", 9443),
        ("research/operations/cycles/20260919T015413Z-cycle209-pr140-identity-ledger-rejected.md", "100644", "blob", "e5222693711f169eaf049da98f473546a4004340", 9950),
        ("research/operations/cycles/20260919T022647Z-cycle210-pr141-metadata-ledger-rejected.md", "100644", "blob", "efe5f0ed66ebdbd5e2bc138c39888a03347708da", 9382),
        ("research/operations/cycles/20260919T024348Z-cycle211-pr143-checkpoint-schema-failed.md", "100644", "blob", "e694ad93923cb943349c3c6a4b1f65b6f4adc17b", 6147),
        ("research/operations/cycles/20260919T033704Z-cycle212-pr145-declaration-snapshot-rejected.md", "100644", "blob", "8715046f0cd287db6eb8ff1f749cec3855c67173", 7587),
        ("research/operations/cycles/20260919T044627Z-cycle213-pr147-snapshot-closure-rejected.md", "100644", "blob", "9a8e6379c495f1d3c816bf3d0f87fac077dad8c3", 9826),
        ("research/operations/cycles/20260919T051956Z-cycle214-pr149-snapshot-budget-failed.md", "100644", "blob", "c465ac0b2e29330702407f63916d3b867640ba36", 6669),
        ("research/operations/cycles/20260919T055938Z-cycle215-pr151-phase-run-budget-failed.md", "100644", "blob", "d54b72fb3ae3751741df4e1dcf8b8e3386b5a0dc", 7045),
        ("research/operations/cycles/20260919T062616Z-cycle216-pr153-query-index-failed.md", "100644", "blob", "78ed95b1dcd10221441f8c8f2076adb9a781d24d", 6708),
        ("research/operations/cycles/20260919T073030Z-cycle217-pr155-legacy-prefix-failed.md", "100644", "blob", "b540f544a044aa7484121224d45d5487db780ccb", 7896),
        ("research/operations/cycles/20260919T080643Z-cycle218-pr157-legacy-baseline-failed.md", "100644", "blob", "340884213355fc14b09b8860a42842a6ad2261a5", 7766),
        ("research/operations/cycles/20260919T082858Z-cycle219-pr159-historical-identity-failed.md", "100644", "blob", "1c658e2d3bb07f6976bfa490895e8857a74d2484", 8485),
    )

    def test_authoritative_direct_tree_derivation_parity(self) -> None:
        checkpoints, legacy, containers = module._classify_checkpoint_prefix_entries(
            self.AUTHORITATIVE_DIRECT_TREE_FIXTURE
        )
        self.assertEqual(len(self.AUTHORITATIVE_DIRECT_TREE_FIXTURE), 414)
        self.assertEqual(len(checkpoints), 97)
        self.assertEqual(len(legacy), module.LEGACY_PREFIX_BASELINE_COUNT)
        self.assertEqual(sum(value[4] for value in legacy), module.LEGACY_PREFIX_BASELINE_BYTES)
        self.assertEqual(
            module._legacy_prefix_baseline_digest(legacy),
            module.LEGACY_PREFIX_BASELINE_SHA256,
        )
        self.assertEqual(len(containers), module.CHECKPOINT_CONTAINER_BASELINE_COUNT)
        self.assertEqual(
            module._checkpoint_container_baseline_digest(containers),
            module.CHECKPOINT_CONTAINER_BASELINE_SHA256,
        )
        module._validate_checkpoint_prefix_baselines(legacy, containers)
        self.assertEqual(
            len(checkpoints) + len(legacy) + len(containers),
            len(self.AUTHORITATIVE_DIRECT_TREE_FIXTURE),
        )
        self.assertTrue(all(module.CHECKPOINT_PATH.fullmatch(value[0]) for value in checkpoints))
        self.assertTrue(all(module.CHECKPOINT_PATH.fullmatch(value[0]) is None for value in legacy))
        self.assertTrue(all("-pr" in value[0] for value in checkpoints))

    def test_pr157_non_authoritative_baseline_constants_fail_closed(self) -> None:
        _, legacy, containers = module._classify_checkpoint_prefix_entries(
            self.AUTHORITATIVE_DIRECT_TREE_FIXTURE
        )
        with mock.patch.multiple(
            module,
            LEGACY_PREFIX_BASELINE_COUNT=67,
            LEGACY_PREFIX_BASELINE_BYTES=sum(value[4] for value in legacy[:67]),
            LEGACY_PREFIX_BASELINE_SHA256=(
                "94a1c5c73dc25722ba09643ba5bb0b34a871875a819591ced9a0a98998ebca4b"
            ),
        ):
            with self.assertRaisesRegex(
                module.VerificationError, "CHECKPOINT_INDEX_LEGACY_BASELINE_MISMATCH"
            ):
                module._validate_checkpoint_prefix_baselines(legacy, containers)

    def test_pr156_undeclared_legacy_regression_fails_closed(self) -> None:
        intro = "1" * 40
        anchor = "2" * 40
        known_path = module.CHECKPOINT_PREFIX + "2026-09-10T095711Z-principal-investigator-cycle.md"
        added_path = module.CHECKPOINT_PREFIX + "2026-09-10T110508Z-principal-investigator-cycle.md"
        known_blob = "3" * 40
        added_blob = "4" * 40
        known_size = 7
        added_size = 9
        known = (known_path, "100644", "blob", known_blob, known_size)
        name_known = known_path.removeprefix(module.CHECKPOINT_PREFIX).encode()
        name_added = added_path.removeprefix(module.CHECKPOINT_PREFIX).encode()
        known_record = b"100644 " + name_known + b"\0" + bytes.fromhex(known_blob)
        added_record = b"100644 " + name_added + b"\0" + bytes.fromhex(added_blob)

        def tree_record(raw: bytes) -> bytes:
            return b"5" * 40 + b" tree " + str(len(raw)).encode() + b"\n" + raw + b"\n"

        trees = tree_record(known_record) + tree_record(known_record + added_record)
        objects = (
            known_blob + " blob " + str(known_size) + "\n"
            + added_blob + " blob " + str(added_size) + "\n"
        ).encode()
        with mock.patch.multiple(
            module,
            LEGACY_PREFIX_BASELINE_COUNT=1,
            LEGACY_PREFIX_BASELINE_BYTES=known_size,
            LEGACY_PREFIX_BASELINE_SHA256=module._legacy_prefix_baseline_digest((known,)),
            CHECKPOINT_CONTAINER_BASELINE_COUNT=0,
            CHECKPOINT_CONTAINER_BASELINE_SHA256=module._checkpoint_container_baseline_digest(()),
        ), mock.patch.object(module, "run_git", side_effect=[trees, objects]):
            with self.assertRaisesRegex(
                module.VerificationError, "CHECKPOINT_INDEX_UNDECLARED_LEGACY_ENTRY"
            ):
                module.CheckpointPrefixIndex(Path(".").resolve()).prime(
                    (anchor, intro), {anchor: (intro,), intro: ()},
                    {"nodes": 2, "edges": 1, "git_queries": 0, "limits": {}},
                )


if __name__ == "__main__":
    unittest.main()
