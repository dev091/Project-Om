"""Fail-closed regressions for the standalone Phase 1 integration-mode contract."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import subprocess
import unittest

ROOT = Path(__file__).parents[1]
CONTRACT_PATH = ROOT / "validation" / "phase1-integration-mode-contract.json"
SHA1 = re.compile(r"^[0-9a-f]{40}$")
SHA256 = re.compile(r"^[0-9a-f]{64}$")


class IntegrationModeContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.contract = json.loads(CONTRACT_PATH.read_text(encoding="utf-8"))

    def test_standalone_exact_main_parent_and_declared_scope(self) -> None:
        self.assertEqual(
            self.contract["candidate_base"]["commit"],
            "9a6265a503dcaf2e56298927355859e9e8aa6b9c",
        )
        current = subprocess.run(
            ["git", "rev-list", "--parents", "-n", "1", "HEAD"],
            cwd=ROOT, check=True, capture_output=True, text=True, timeout=15,
        ).stdout.split()
        self.assertEqual(current[1:], ["9a6265a503dcaf2e56298927355859e9e8aa6b9c"])
        declared = self.contract["scope"]["declared_additions"]
        self.assertEqual(declared, sorted(declared))
        self.assertEqual(len(declared), 9)
        self.assertFalse(self.contract["scope"]["creates_integration_head"])
        self.assertFalse(self.contract["scope"]["changes_frozen_source_heads"])
        self.assertFalse(self.contract["scope"]["changes_existing_workflows"])
        self.assertFalse(self.contract["scope"]["changes_product_runtime"])

    def test_every_complete_manifest_is_exact_and_canonical(self) -> None:
        revisions = self.contract["frozen_revisions"]
        self.assertEqual(set(revisions), {"main", "pr3", "pr105", "pr106", "pr107", "pr122"})
        for name, revision in revisions.items():
            with self.subTest(name=name):
                self.assertRegex(revision["commit"], SHA1)
                self.assertRegex(revision["tree"], SHA1)
                self.assertTrue(revision["parents"])
                self.assertTrue(all(SHA1.fullmatch(value) for value in revision["parents"]))
                metadata = revision["manifest"]
                raw = (ROOT / metadata["path"]).read_bytes()
                self.assertEqual(len(raw), metadata["bytes"])
                self.assertEqual(hashlib.sha256(raw).hexdigest(), metadata["sha256"])
                self.assertRegex(metadata["git_blob_sha1"], SHA1)
                entries = json.loads(raw)
                self.assertEqual(len(entries), metadata["blob_count"])
                self.assertEqual(entries, sorted(entries, key=lambda item: item["path"]))
                self.assertEqual(len({entry["path"] for entry in entries}), len(entries))
                self.assertEqual(
                    raw,
                    (json.dumps(entries, ensure_ascii=True, separators=(",", ":")) + "\n").encode("ascii"),
                )
                for entry in entries:
                    self.assertEqual(set(entry), {"path", "mode", "blob", "size"})
                    self.assertRegex(entry["blob"], SHA1)
                    self.assertRegex(entry["mode"], r"^[0-7]{6}$")
                    self.assertIsInstance(entry["size"], int)
                    self.assertGreaterEqual(entry["size"], 0)
                    self.assertNotIn("\\", entry["path"])
                    self.assertNotIn("..", Path(entry["path"]).parts)

    def test_detached_verifiers_are_byte_pinned_to_their_own_heads(self) -> None:
        revisions = self.contract["frozen_revisions"]
        for key in ("historical_pr106", "sidecar_pr122"):
            pin = self.contract["detached_verifiers"][key]
            revision = revisions[pin["revision"]]
            entries = {
                item["path"]: item
                for item in json.loads((ROOT / revision["manifest"]["path"]).read_text(encoding="ascii"))
            }
            self.assertEqual(pin["identity"], entries[pin["path"]])
            self.assertEqual(pin["execute_only_on"], revision["commit"])
            self.assertTrue(pin["must_not_be_relaxed"])

    def test_options_preserve_dissent_and_require_fresh_integration_evidence(self) -> None:
        self.assertEqual(self.contract["decision"], "REJECT_PENDING_INDEPENDENT_REVIEW")
        direct = self.contract["topology_options"]["direct_ref"]
        merge = self.contract["topology_options"]["two_parent_merge"]
        self.assertFalse(direct["new_commit"])
        self.assertEqual(direct["required_head_commit"], self.contract["frozen_revisions"]["pr122"]["commit"])
        self.assertEqual(direct["required_head_tree"], self.contract["frozen_revisions"]["pr122"]["tree"])
        self.assertTrue(merge["new_commit"])
        self.assertEqual(
            merge["required_ordered_parents"],
            [self.contract["frozen_revisions"]["pr3"]["commit"],
             self.contract["frozen_revisions"]["pr122"]["commit"]],
        )
        self.assertEqual(merge["required_result_tree"], self.contract["frozen_revisions"]["pr122"]["tree"])
        self.assertEqual(merge["evidence_reuse"], "NONE_FOR_NEW_MERGE_COMMIT")
        self.assertTrue(direct["integration_mode_verifier_required"])
        self.assertTrue(merge["integration_mode_verifier_required"])
        self.assertEqual(set(self.contract["unresolved_dissent"]), {"synthesizer", "metrology", "safety"})

    def test_negative_history_and_non_authority_fail_closed(self) -> None:
        failures = self.contract["negative_evidence"]
        self.assertEqual([item.get("pr") for item in failures[:2]], [120, 121])
        self.assertEqual(failures[2]["result"], "FAILED_EXPECTED")
        self.assertIn("workflow-assertion-relaxation", self.contract["prohibited_transformations"])
        self.assertEqual(self.contract["authority"], "NON_AUTHENTICATING")
        self.assertEqual(
            self.contract["gates"],
            {
                "publisher_authenticated_source_bodies": "0/4",
                "vishnu": "NOT_GRANTED",
                "mahesh": "DIGITAL_ONLY",
                "phase1": "IN_PROGRESS",
                "scientific_or_physical_authorization": False,
            },
        )
        encoded = json.dumps(self.contract, sort_keys=True)
        self.assertNotIn('"decision": "ACCEPT', encoded)
        self.assertNotIn('"scientific_or_physical_authorization": true', encoded)


if __name__ == "__main__":
    unittest.main()
