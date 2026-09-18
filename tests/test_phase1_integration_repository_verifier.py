"""Adversarial regressions for the repository-backed integration verifier."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).parents[1]
VERIFIER = ROOT / "tools" / "verify_phase1_integration_mode_contract.py"
SPEC = importlib.util.spec_from_file_location("integration_verifier", VERIFIER)
assert SPEC and SPEC.loader
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)


class RepositoryVerifierTests(unittest.TestCase):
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

    def test_git_blob_identity_includes_header_and_length(self) -> None:
        self.assertNotEqual(module.git_blob(b"x"), module.git_blob(b"x\n"))
        self.assertEqual(len(module.git_blob(b"payload")), 40)

    def test_receipt_and_gate_literals_are_non_promotional(self) -> None:
        source = VERIFIER.read_text(encoding="utf-8")
        self.assertIn("REJECT_PENDING_INDEPENDENT_REVIEW", source)
        self.assertIn("NON_AUTHENTICATING", source)
        self.assertNotIn('"phase1": "COMPLETE"', source)


if __name__ == "__main__":
    unittest.main()
