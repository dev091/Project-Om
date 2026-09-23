import copy
from decimal import Decimal
import json
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import unittest

from src.simulation.water_reference import BenchmarkValidationError, evaluate, load_manifest

RECORDED_OUTPUT = Path("research/cycles/2026-09-10-water-reference-output.json")
ENVIRONMENT_LOCK = Path("validation/cycle296-environment-lock.json")


class WaterReferenceTests(unittest.TestCase):
    def setUp(self):
        self.manifest = load_manifest()

    @staticmethod
    def pinned_version() -> str:
        """The interpreter the recording must declare, read from the lock.

        Taking this from the environment lock rather than from the recorded
        file keeps the recording from certifying its own provenance: a
        corrupted runtime.version would otherwise pass every assertion and
        silently disable the byte-identity check on every interpreter.
        """
        lock = json.loads(ENVIRONMENT_LOCK.read_text(encoding="utf-8"))
        assert lock["python_implementation"] == "CPython", lock["python_implementation"]
        return lock["python_version"]

    def test_reference_accounting_and_uncertainty_are_distinct(self):
        report = evaluate(self.manifest)
        out = report["outputs"]
        self.assertEqual(Decimal(out["total_input_mass_g"]), Decimal("18.01528"))
        self.assertEqual(Decimal(out["water_mass_g"]), Decimal("18.0153"))
        self.assertEqual(Decimal(out["mass_residual_g"]), Decimal("0.00002"))
        self.assertEqual(Decimal(out["system_enthalpy_change_kJ"]), Decimal("-285.830"))
        self.assertEqual(Decimal(out["heat_into_surroundings_kJ"]), Decimal("285.830"))
        self.assertIsNone(out["minimum_electricity_kJ"])
        self.assertEqual(report["source_uncertainty"]["reported_plus_minus_kJ_per_mol"], "0.040")
        self.assertEqual(report["tolerances"]["enthalpy_arithmetic_kJ_per_mol_water"], "0.000001")
        self.assertTrue(all(report["checks"].values()))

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
                    with self.assertRaises(BenchmarkValidationError):
                        evaluate(candidate)
            candidate = copy.deepcopy(self.manifest)
            del candidate["inputs"][field]
            with self.assertRaises(BenchmarkValidationError):
                evaluate(candidate)

    def test_no_or_insufficient_feedstock_cannot_make_water(self):
        for field, value in (("hydrogen_mol", "0"), ("hydrogen_mol", "0.99"), ("oxygen_mol", "0"), ("oxygen_mol", "0.49")):
            with self.subTest(field=field, value=value):
                candidate = copy.deepcopy(self.manifest)
                candidate["inputs"][field] = value
                with self.assertRaisesRegex(BenchmarkValidationError, "feedstock"):
                    evaluate(candidate)

    def test_reference_state_mismatch_or_omission_fails(self):
        for field, value in (("temperature_K", "300"), ("pressure_bar", "1.01325"), ("product_phase", "gas"), ("product_phase", None)):
            with self.subTest(field=field):
                candidate = copy.deepcopy(self.manifest)
                candidate["reference_state"][field] = value
                with self.assertRaises(BenchmarkValidationError):
                    evaluate(candidate)

    def test_metadata_and_critical_assumptions_cannot_be_omitted(self):
        for field in ("model", "sources", "assumptions", "tolerances", "benchmark_id"):
            with self.subTest(field=field):
                candidate = copy.deepcopy(self.manifest)
                del candidate[field]
                with self.assertRaises(BenchmarkValidationError):
                    evaluate(candidate)
        del self.manifest["assumptions"]["heat_sign"]
        with self.assertRaises(BenchmarkValidationError):
            evaluate(self.manifest)

    def test_source_tampering_phase_swap_and_unit_magnitude_error_rejected(self):
        for field, value in (("formation_enthalpy_kJ_per_mol", "-241.826"), ("formation_enthalpy_kJ_per_mol", "-285830"), ("formation_enthalpy_kJ_per_mol", "285.830"), ("url", "https://example.com/fabricated"), ("accessed_date", None), ("uncertainty", {})):
            with self.subTest(field=field, value=value):
                candidate = copy.deepcopy(self.manifest)
                candidate["sources"]["water"][field] = value
                with self.assertRaises(BenchmarkValidationError):
                    evaluate(candidate)

    def test_manifest_binding_is_stable_and_changes_with_inventory(self):
        report = evaluate(self.manifest)
        self.assertEqual(report, evaluate(copy.deepcopy(self.manifest)))
        self.assertEqual(len(report["manifest_sha256"]), 64)
        self.manifest["inputs"]["hydrogen_mol"] = "2"
        self.assertNotEqual(report["manifest_sha256"], evaluate(self.manifest)["manifest_sha256"])

    def test_cli_reproduces_report_and_rejects_invalid_manifest(self):
        root = Path(__file__).resolve().parents[1]
        command = [sys.executable, "-m", "src.simulation.water_reference"]
        good = subprocess.run(command, cwd=root, capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(good.stdout), evaluate(self.manifest))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "invalid.json"
            self.manifest["inputs"]["hydrogen_mol"] = "0"
            path.write_text(json.dumps(self.manifest), encoding="utf-8")
            bad = subprocess.run(command + ["--manifest", str(path)], cwd=root, capture_output=True, text=True)
        self.assertEqual(bad.returncode, 2)
        self.assertEqual(json.loads(bad.stderr)["status"], "rejected")
        self.assertEqual(bad.stdout, "")

    def test_nonfinite_json_constant_is_rejected_at_load(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "invalid.json"
            path.write_text('{"inputs": {"hydrogen_mol": NaN}}', encoding="utf-8")
            with self.assertRaises(BenchmarkValidationError):
                load_manifest(path)


    def test_stored_manifest_reproduces_the_recorded_reference_output(self):
        """Phase 1 exit gate: the benchmark reproduces from the stored manifest.

        Only runtime.version depends on the environment, so it is asserted
        against the running interpreter and compared separately. The pinned
        environment (CPython 3.12.14) additionally reproduces the recorded
        file byte for byte, which is what the operational golden step checks.
        """
        recorded = json.loads(RECORDED_OUTPUT.read_text(encoding="utf-8"))
        produced = evaluate(load_manifest())

        self.assertEqual(produced["runtime"]["version"], platform.python_version())
        self.assertEqual(recorded["runtime"]["version"], self.pinned_version())
        self.assertEqual(
            {key: value for key, value in produced["runtime"].items() if key != "version"},
            {key: value for key, value in recorded["runtime"].items() if key != "version"},
        )
        self.assertEqual(
            {key: value for key, value in produced.items() if key != "runtime"},
            {key: value for key, value in recorded.items() if key != "runtime"},
        )

    def test_recorded_output_is_byte_identical_on_the_pinned_interpreter(self):
        recorded_bytes = RECORDED_OUTPUT.read_bytes()
        pinned = self.pinned_version()
        if platform.python_version() != pinned:
            self.skipTest(f"lock pins CPython {pinned}, running {platform.python_version()}")
        produced = json.dumps(
            evaluate(load_manifest()), indent=2, sort_keys=True, allow_nan=False
        ) + "\n"
        self.assertEqual(produced.encode("utf-8"), recorded_bytes)

    def test_recorded_output_is_bound_to_the_stored_manifest(self):
        recorded = json.loads(RECORDED_OUTPUT.read_text(encoding="utf-8"))
        self.assertEqual(
            recorded["manifest_sha256"], evaluate(load_manifest())["manifest_sha256"]
        )
        mutated = load_manifest()
        mutated["inputs"]["hydrogen_mol"] = "2"
        self.assertNotEqual(
            recorded["manifest_sha256"], evaluate(mutated)["manifest_sha256"]
        )


if __name__ == "__main__":
    unittest.main()
