import copy
import importlib.util
import json
import subprocess
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("carrier", ROOT / "tools/verify_phase1_integration_carrier.py")
carrier = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(carrier)


class CarrierContractTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "validation/integration-carriers/cycle228-pr122-pr170-recovery.json").read_text())

    def assert_rejected(self, mutation, message):
        candidate = copy.deepcopy(self.data)
        mutation(candidate)
        with self.assertRaisesRegex(carrier.VerificationError, message):
            carrier.validate_manifest(candidate)

    def test_manifest_accepts_exact_contract(self):
        carrier.validate_manifest(copy.deepcopy(self.data))

    def test_parent_order_is_exact(self):
        self.assert_rejected(lambda d: d["ordered_parents"].reverse(), "ORDERED_PARENTS_MISMATCH")

    def test_parent_substitution_is_rejected(self):
        self.assert_rejected(lambda d: d["ordered_parents"].__setitem__(1, "0" * 40), "ORDERED_PARENTS_MISMATCH")

    def test_evidence_reuse_is_none(self):
        self.assert_rejected(lambda d: d.__setitem__("evidence_reuse", "PR170"), "EVIDENCE_REUSE_NOT_NONE")

    def test_bool_integer_gate_confusion_is_rejected(self):
        self.assert_rejected(lambda d: d["gates"].__setitem__("merge_permitted", 0), "GATE_PROMOTION_OR_TYPE_MISMATCH")

    def test_gate_promotion_is_rejected(self):
        self.assert_rejected(lambda d: d["gates"].__setitem__("phase1", "COMPLETE"), "GATE_PROMOTION_OR_TYPE_MISMATCH")

    def test_historical_failure_promotion_is_rejected(self):
        self.assert_rejected(lambda d: d.__setitem__("historical_workflow_failures_cleared", True), "HISTORICAL_FAILURE_PROMOTION")

    def test_omitted_source_path_is_rejected(self):
        def mutate(d):
            d["source_heads"]["pr170"]["changed_paths"].pop("tools/verify_phase1_integration_mode_contract.py")
        self.assert_rejected(mutate, "SOURCE_PATH_COUNT_MISMATCH")

    def test_source_blob_substitution_is_rejected_by_shape(self):
        self.assert_rejected(lambda d: d["source_heads"]["pr122"]["changed_paths"].__setitem__("tools/verify_pr107_sidecar_ci.py", "x" * 40), "SOURCE_BLOB_INVALID")

    def test_overlap_must_remain_empty(self):
        self.assert_rejected(lambda d: d["overlap_resolution"].__setitem__("overlapping_source_paths", ["x"]), "OVERLAP_DECLARATION_MISMATCH")

    def test_payload_tree_is_exact(self):
        self.assert_rejected(lambda d: d["combined_payload"].__setitem__("tree", "0" * 40), "PAYLOAD_TREE_MISMATCH")

    def test_metadata_path_set_is_exact(self):
        self.assert_rejected(lambda d: d["carrier_metadata_paths"].append("extra"), "METADATA_PATHS_MISMATCH")

    def test_source_head_movement_policy_is_closed(self):
        self.assert_rejected(lambda d: d.__setitem__("source_head_movement", "ALLOW"), "SOURCE_MOVEMENT_POLICY_MISMATCH")

    def test_fresh_reviews_cannot_be_disabled(self):
        self.assert_rejected(lambda d: d.__setitem__("fresh_independent_safety_review_required", False), "SAFETY_REVIEW_NOT_REQUIRED")

    def test_exact_control_object_is_resolved_by_its_immutable_name(self):
        with mock.patch.object(
            carrier,
            "run_git",
            side_effect=[
                (carrier.EXPECTED_CONTROL_COMMIT + "\n").encode(),
                b"commit\n",
            ],
        ) as run_git:
            carrier.verify_control_object()
        self.assertEqual(
            run_git.call_args_list,
            [
                mock.call("rev-parse", carrier.EXPECTED_CONTROL_COMMIT),
                mock.call("cat-file", "-t", carrier.EXPECTED_CONTROL_COMMIT),
            ],
        )
        self.assertNotIn("FETCH_HEAD", repr(run_git.call_args_list))

    def test_missing_exact_control_object_fails_closed(self):
        with mock.patch.object(
            carrier,
            "run_git",
            side_effect=subprocess.CalledProcessError(128, ["git", "rev-parse"]),
        ):
            with self.assertRaises(subprocess.CalledProcessError):
                carrier.verify_control_object()

    def test_wrong_exact_control_resolution_fails_closed_even_with_stale_fetch_head(self):
        stale_fetch_head = "f" * 40
        with mock.patch.object(carrier, "run_git", return_value=(stale_fetch_head + "\n").encode()):
            with self.assertRaisesRegex(carrier.VerificationError, "CONTROL_COMMIT_OID_MISMATCH"):
                carrier.verify_control_object()

    def test_control_name_substitution_is_rejected_before_git_lookup(self):
        with mock.patch.object(carrier, "run_git") as run_git:
            with self.assertRaisesRegex(carrier.VerificationError, "CONTROL_COMMIT_NAME_MISMATCH"):
                carrier.verify_control_object("0" * 40)
        run_git.assert_not_called()


if __name__ == "__main__":
    unittest.main()
