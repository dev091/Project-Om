"""Controls and adversarial tests for the safe-water v2 source package."""

from __future__ import annotations

import copy
from datetime import datetime, timezone
import importlib.util
import json
from pathlib import Path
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

    def setUp(self):
        self.package = json.loads(PACKAGE_PATH.read_text(encoding="utf-8"))
        self.now = datetime(2026, 9, 12, 11, 40, tzinfo=timezone.utc)

    def validate(self, package=None, root=ROOT):
        return MODULE.validate_package(package or self.package, repository_root=root, now=self.now)

    def assert_rejected(self, package, root=ROOT):
        with self.assertRaises(MODULE.WaterSourcePackageError):
            MODULE.validate_package(package, repository_root=root, now=self.now)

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

    def test_case_inventory_is_stable(self):
        self.assertEqual(len(ATTACK_CASE_IDS), 8)
        self.assertEqual(len(CONTROL_CASE_IDS), 5)


if __name__ == "__main__":
    unittest.main()
