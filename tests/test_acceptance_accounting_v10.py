from __future__ import annotations

import importlib.util
import pathlib
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
TARGET = ROOT / "research/operations/cycles/20260915T103425Z-cycle123-artifacts/source_mapping_v10/acceptance_accounting.py"
SPEC = importlib.util.spec_from_file_location("cycle123_acceptance_accounting", TARGET)
assert SPEC is not None and SPEC.loader is not None
accounting = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(accounting)


class EqualityBomb:
    def __eq__(self, other):
        raise RuntimeError("equality must not run")


class AcceptanceAccountingV10Tests(unittest.TestCase):
    def test_repository_authority_positive(self):
        self.assertEqual(3328, accounting.assert_expected_total(
            accounting.expected_components(), accounting.expected_total()))

    def test_public_mutable_authority_removed_and_accessor_is_copy(self):
        self.assertFalse(hasattr(accounting, "EXPECTED_COMPONENTS"))
        first = accounting.expected_components()
        second = accounting.expected_components()
        self.assertIsNot(first, second)
        first["unicode_focus_cases"] += 1
        first["corrected_pr49_total"] -= 2
        with self.assertRaisesRegex(accounting.AccountingError,
                                    "^COMPONENT_VALUE_MISMATCH"):
            accounting.assert_expected_total(first, accounting.expected_total())
        self.assertEqual(3328, accounting.assert_expected_total(
            second, accounting.expected_total()))

    def test_exact_types_checked_before_hostile_equality(self):
        for name in accounting.expected_components():
            with self.subTest(name=name):
                candidate = accounting.expected_components()
                candidate[name] = EqualityBomb()
                with self.assertRaisesRegex(accounting.AccountingError,
                                            "^EXACT_COMPONENT_TYPES_REQUIRED"):
                    accounting.assert_expected_total(candidate, accounting.expected_total())

    def test_direct_calculator_bounds_huge_integers(self):
        for bits in (4096, 65536, 1_000_000):
            with self.subTest(bits=bits):
                candidate = accounting.expected_components()
                candidate["unicode_focus_cases"] = 1 << bits
                with self.assertRaisesRegex(accounting.AccountingError,
                                            "^COMPONENT_VALUE_OUT_OF_RANGE"):
                    accounting.derive_successful_executions(candidate)

    def test_declared_total_type_and_bound_precede_derived_arithmetic(self):
        class IntSubclass(int):
            pass

        for value in (True, 3328.0, "3328", IntSubclass(3328), None):
            with self.subTest(value=value):
                with self.assertRaisesRegex(accounting.AccountingError,
                                            "^DECLARED_TOTAL_INTEGER_REQUIRED"):
                    accounting.assert_expected_total(accounting.expected_components(), value)
        for value in (-1, accounting.MAX_DECLARED_TOTAL + 1, 1 << 1_000_000):
            with self.subTest(bits=value.bit_length()):
                with self.assertRaisesRegex(accounting.AccountingError,
                                            "^DECLARED_TOTAL_OUT_OF_RANGE"):
                    accounting.assert_expected_total(accounting.expected_components(), value)

    def test_closed_component_set_and_value_types(self):
        missing = accounting.expected_components()
        missing.pop("current_repository_gate_cases")
        with self.assertRaisesRegex(accounting.AccountingError,
                                    "^COMPONENT_SET_MISMATCH"):
            accounting.derive_successful_executions(missing)

        extra = accounting.expected_components()
        extra["unbound"] = 1
        with self.assertRaisesRegex(accounting.AccountingError,
                                    "^COMPONENT_SET_MISMATCH"):
            accounting.derive_successful_executions(extra)

        wrong = accounting.expected_components()
        wrong["unicode_focus_cases"] = True
        with self.assertRaisesRegex(accounting.AccountingError,
                                    "^EXACT_COMPONENT_TYPES_REQUIRED"):
            accounting.derive_successful_executions(wrong)


if __name__ == "__main__":
    unittest.main()
