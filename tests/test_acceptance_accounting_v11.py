from __future__ import annotations

import importlib.util
import pathlib
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
TARGET = ROOT / "research/operations/cycles/20260915T110924Z-cycle124-artifacts/source_mapping_v11/acceptance_accounting.py"
SPEC = importlib.util.spec_from_file_location("cycle124_acceptance_accounting", TARGET)
assert SPEC is not None and SPEC.loader is not None
accounting = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(accounting)


class AcceptanceAccountingV11Tests(unittest.TestCase):
    def test_repository_authority_positive(self):
        self.assertEqual(3378, accounting.assert_expected_total(
            accounting.expected_components(), accounting.expected_total()))

    def test_authority_and_limit_rebinding_does_not_authorize(self):
        original_components = accounting.expected_components
        original_total = accounting.expected_total
        values = original_components()
        values["unicode_focus_cases"] += 1
        values["corrected_pr49_total"] -= 2
        accounting._REPOSITORY_COMPONENT_ITEMS = tuple(values.items())
        accounting._REPOSITORY_COMPONENT_NAMES = frozenset(values)
        accounting.MAX_COMPONENT_VALUE = 1 << 5000
        with self.assertRaisesRegex(accounting.AccountingError,
                                    "^COMPONENT_VALUE_MISMATCH"):
            accounting.assert_expected_total(values, original_total())
        try:
            accounting.expected_components = lambda: dict(values)
            accounting.expected_total = lambda: accounting.derive_successful_executions(values)
            with self.assertRaisesRegex(accounting.AccountingError,
                                        "^COMPONENT_VALUE_MISMATCH"):
                accounting.assert_expected_total(
                    accounting.expected_components(), accounting.expected_total())
        finally:
            accounting.expected_components = original_components
            accounting.expected_total = original_total

    def test_exact_types_and_scalar_bounds(self):
        for value, error in (
            (True, "EXACT_COMPONENT_TYPES_REQUIRED"),
            (1.0, "EXACT_COMPONENT_TYPES_REQUIRED"),
            (-1, "NONNEGATIVE_COMPONENT_REQUIRED"),
            (1_000_001, "COMPONENT_VALUE_OUT_OF_RANGE"),
            (1 << 4096, "COMPONENT_VALUE_OUT_OF_RANGE"),
        ):
            with self.subTest(value=type(value).__name__):
                candidate = accounting.expected_components()
                candidate["unicode_focus_cases"] = value
                with self.assertRaisesRegex(accounting.AccountingError, f"^{error}"):
                    accounting.derive_successful_executions(candidate)

    def test_repository_gate_must_not_regress(self):
        candidate = accounting.expected_components()
        candidate["current_repository_gate_cases"] = 62
        with self.assertRaisesRegex(accounting.AccountingError,
                                    "^REPOSITORY_GATE_REGRESSION"):
            accounting.derive_successful_executions(candidate)

    def test_products_and_aggregate_are_bounded(self):
        for name in (
            "unicode_focus_repetitions",
            "frozen_safety_repetitions",
            "cycle123_remediation_focus_repetitions",
            "cycle124_remediation_focus_repetitions",
        ):
            with self.subTest(name=name):
                candidate = accounting.expected_components()
                candidate[name] = 1_000_000
                with self.assertRaisesRegex(
                    accounting.AccountingError,
                    "^(COMPONENT_PRODUCT_OUT_OF_RANGE|DERIVED_TOTAL_OUT_OF_RANGE)$",
                ):
                    accounting.derive_successful_executions(candidate)
        candidate = {name: 1_000_000 for name in accounting.expected_components()}
        candidate["historical_repository_gate_cases"] = 0
        with self.assertRaisesRegex(accounting.AccountingError,
                                    "^COMPONENT_PRODUCT_OUT_OF_RANGE"):
            accounting.derive_successful_executions(candidate)

    def test_exactly_bounded_product_is_accepted(self):
        candidate = {name: 0 for name in accounting.expected_components()}
        candidate["unicode_focus_cases"] = 10
        candidate["unicode_focus_repetitions"] = 1_000_000
        self.assertEqual(10_000_000, accounting.derive_successful_executions(candidate))

    def test_declared_total_boundary(self):
        for value, error in (
            (True, "DECLARED_TOTAL_INTEGER_REQUIRED"),
            (3378.0, "DECLARED_TOTAL_INTEGER_REQUIRED"),
            (-1, "DECLARED_TOTAL_OUT_OF_RANGE"),
            (10_000_001, "DECLARED_TOTAL_OUT_OF_RANGE"),
            (1 << 4096, "DECLARED_TOTAL_OUT_OF_RANGE"),
        ):
            with self.subTest(value=type(value).__name__):
                with self.assertRaisesRegex(accounting.AccountingError, f"^{error}"):
                    accounting.assert_expected_total(
                        accounting.expected_components(), value)

    def test_closed_component_set(self):
        missing = accounting.expected_components()
        missing.pop("current_repository_gate_cases")
        with self.assertRaisesRegex(accounting.AccountingError,
                                    "^COMPONENT_SET_MISMATCH"):
            accounting.derive_successful_executions(missing)


if __name__ == "__main__":
    unittest.main()
