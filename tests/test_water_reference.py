import copy
from decimal import Decimal
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from src.simulation.water_reference import BenchmarkValidationError, evaluate, load_manifest


ROOT = Path(__file__).resolve().parents[1]
GOLDEN = ROOT / "research" / "cycles" / "2026-09-10-water-reference-output.json"


class WaterReferenceTests(unittest.TestCase):
    def setUp(self):
        self.manifest = load_manifest()

    def assert_rejected(self, candidate):
        with self.assertRaises(BenchmarkValidationError):
            evaluate(candidate)

    def test_reference_accounting_contract_and_uncertainty_are_explicit(self):
        report = evaluate(self.manifest)
        out = report["outputs"]
        self.assertEqual(report["schema_version"], "1.1")
        self.assertEqual(report["contract_version"], "1.1.0")
        self.assertEqual(report["composition"]["isotope_status"], "UNRESOLVED")
        self.assertEqual(
            [(item["formula"], item["phase"], item["coefficient"]) for item in report["reaction"]["species"]],
            [
                ("H2", "gas", {"numerator": "-1", "denominator": "1"}),
                ("O2", "gas", {"numerator": "-1", "denominator": "2"}),
                ("H2O", "liquid", {"numerator": "1", "denominator": "1"}),
            ],
        )
        self.assertFalse(report["boundary"]["physical_device_present"])
        self.assertIsNone(report["boundary"]["minimum_electricity_kJ"])
        self.assertIsNone(report["boundary"]["upstream_energy_kJ"])
        self.assertEqual(Decimal(out["total_input_mass_g"]), Decimal("18.01528"))
        self.assertEqual(Decimal(out["water_mass_g"]), Decimal("18.0153"))
        self.assertEqual(Decimal(out["mass_residual_g"]), Decimal("0.00002"))
        self.assertEqual(Decimal(out["system_enthalpy_change_kJ"]), Decimal("-285.830"))
        self.assertEqual(Decimal(out["heat_into_surroundings_kJ"]), Decimal("285.830"))
        self.assertEqual(report["source_uncertainty"]["reported_plus_minus_kJ_per_mol"], "0.040")
        self.assertTrue(all(report["checks"].values()))

    def test_primary_source_and_claim_links_are_stable(self):
        report = evaluate(self.manifest)
        sources = {source["source_id"]: source for source in report["sources"]}
        self.assertEqual(sources["SRC-WAT-007"]["source_type"], "primary_experimental_report")
        self.assertEqual(sources["SRC-WAT-007"]["experiment_count"], 18)
        self.assertEqual(sources["SRC-WAT-007"]["reported_heat_liberated_kJ_per_mol"], "285.890")
        claims = {claim["claim_id"]: claim for claim in report["claims"]}
        self.assertEqual(claims["CLM-WAT-001"]["source_ids"], ["SRC-WAT-001"])
        self.assertEqual(claims["CLM-WAT-002"]["source_ids"], ["SRC-WAT-007"])
        self.assertTrue(report["checks"]["claim_source_links_valid"])

    def test_excess_feedstock_remains_in_inventory(self):
        self.manifest["inputs"].update(hydrogen_mol="2", oxygen_mol="1")
        out = evaluate(self.manifest)["outputs"]
        self.assertEqual(Decimal(out["hydrogen_remaining_mol"]), Decimal("1"))
        self.assertEqual(Decimal(out["oxygen_remaining_mol"]), Decimal("0.5"))
        self.assertEqual(Decimal(out["total_output_and_remaining_mass_g"]), Decimal("36.03058"))
        self.assertEqual(Decimal(out["mass_residual_g"]), Decimal("0.00002"))

    def test_invalid_or_missing_inventory_is_rejected(self):
        for field in ("hydrogen_mol", "oxygen_mol", "target_water_mol"):
            for value in ("NaN", "Infinity", "-Infinity", "-0.1", None, True, 1.0, "1e100", "0.0000000000001"):
                with self.subTest(field=field, value=value):
                    candidate = copy.deepcopy(self.manifest)
                    candidate["inputs"][field] = value
                    self.assert_rejected(candidate)
            candidate = copy.deepcopy(self.manifest)
            del candidate["inputs"][field]
            self.assert_rejected(candidate)

    def test_insufficient_feedstock_is_rejected(self):
        for field, value in (("hydrogen_mol", "0.99"), ("oxygen_mol", "0.49")):
            with self.subTest(field=field):
                candidate = copy.deepcopy(self.manifest)
                candidate["inputs"][field] = value
                with self.assertRaisesRegex(BenchmarkValidationError, "feedstock"):
                    evaluate(candidate)

    def test_unknown_keys_are_rejected_recursively(self):
        mutations = [
            lambda m: m.update(contradictory_claim="water_is_gas"),
            lambda m: m["reference_state"].update(product_phase="gas"),
            lambda m: m["inputs"].update(chlorine_mol="1"),
            lambda m: m["reaction"]["species"][0].update(purity="unknown"),
            lambda m: m["reaction"]["species"][0]["coefficient"].update(decimal="-1"),
            lambda m: m["sources"][0].update(content_sha256="fabricated"),
            lambda m: m["claims"][0].update(provenance="fabricated"),
        ]
        for mutate in mutations:
            candidate = copy.deepcopy(self.manifest)
            mutate(candidate)
            self.assert_rejected(candidate)

    def test_contradictory_phase_isotope_species_device_and_energy_are_rejected(self):
        mutations = [
            lambda m: m["reaction"]["species"][0].update(phase="liquid"),
            lambda m: m["reaction"]["species"][1].update(phase="solid"),
            lambda m: m["reaction"]["species"][2].update(phase="gas"),
            lambda m: m["composition"].update(isotope_status="2H_18O"),
            lambda m: m["reaction"]["species"].append(copy.deepcopy(m["reaction"]["species"][0])),
            lambda m: m["sources"].append({"source_id": "SRC-FAB-CL", "formula": "Cl2"}),
            lambda m: m["boundary"].update(physical_device_present=True),
            lambda m: m["boundary"].update(minimum_electricity_kJ="42"),
            lambda m: m["boundary"].update(upstream_energy_kJ="99"),
        ]
        for mutate in mutations:
            candidate = copy.deepcopy(self.manifest)
            mutate(candidate)
            self.assert_rejected(candidate)

    def test_pinned_chemistry_sources_and_assumptions_reject_tampering(self):
        mutations = [
            lambda m: m["sources"][0].update(formation_enthalpy_kJ_per_mol="-241.826"),
            lambda m: m["sources"][0].update(formation_enthalpy_kJ_per_mol="-285830"),
            lambda m: m["sources"][0].update(formation_enthalpy_kJ_per_mol="285.830"),
            lambda m: m["sources"][0].update(url="https://example.com/fabricated"),
            lambda m: m["sources"][0].update(accessed_date="2026-09-11"),
            lambda m: m["sources"][0].update(uncertainty={}),
            lambda m: m["assumptions"].update(heat_sign="positive_into_surroundings"),
        ]
        for mutate in mutations:
            candidate = copy.deepcopy(self.manifest)
            mutate(candidate)
            self.assert_rejected(candidate)

    def test_required_keys_are_rejected_when_missing_recursively(self):
        paths = [
            ("contract_version",),
            ("composition", "isotope_status"),
            ("boundary", "physical_device_present"),
            ("reaction", "species"),
            ("reaction", "species", 0, "phase"),
            ("reaction", "species", 0, "coefficient", "numerator"),
            ("sources", 0, "source_id"),
            ("claims", 0, "source_ids"),
        ]
        for path in paths:
            candidate = copy.deepcopy(self.manifest)
            target = candidate
            for key in path[:-1]:
                target = target[key]
            del target[path[-1]]
            self.assert_rejected(candidate)

    def test_manifest_binding_is_stable_and_changes_with_inventory(self):
        report = evaluate(self.manifest)
        self.assertEqual(report, evaluate(copy.deepcopy(self.manifest)))
        self.assertEqual(len(report["manifest_sha256"]), 64)
        self.assertNotIn("runtime", report)
        self.manifest["inputs"]["hydrogen_mol"] = "2"
        self.assertNotEqual(report["manifest_sha256"], evaluate(self.manifest)["manifest_sha256"])

    def test_checked_golden_exactly_matches_runtime_invariant_evaluator_payload(self):
        golden = json.loads(GOLDEN.read_text(encoding="utf-8"))
        self.assertEqual(golden, evaluate(self.manifest))
        self.assertNotIn("runtime", golden)

    def test_cli_reproduces_golden_and_rejects_invalid_manifest(self):
        command = [sys.executable, "-m", "src.simulation.water_reference"]
        good = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(good.stdout), json.loads(GOLDEN.read_text(encoding="utf-8")))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "invalid.json"
            self.manifest["inputs"]["hydrogen_mol"] = "0"
            path.write_text(json.dumps(self.manifest), encoding="utf-8")
            bad = subprocess.run(command + ["--manifest", str(path)], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(bad.returncode, 2)
        self.assertEqual(json.loads(bad.stderr)["status"], "rejected")
        self.assertEqual(bad.stdout, "")

    def test_nonfinite_json_constant_is_rejected_at_load(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "invalid.json"
            path.write_text('{"inputs": {"hydrogen_mol": NaN}}', encoding="utf-8")
            with self.assertRaises(BenchmarkValidationError):
                load_manifest(path)


if __name__ == "__main__":
    unittest.main()
