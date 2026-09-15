from __future__ import annotations


EXPECTED_COMPONENTS = {
    "corrected_pr49_total": 2714,
    "unicode_focus_cases": 19,
    "unicode_focus_repetitions": 2,
    "frozen_safety_cases": 260,
    "frozen_safety_repetitions": 2,
    "historical_repository_gate_cases": 63,
    "current_repository_gate_cases": 65,
    "repository_gate_repetitions": 2,
}
EXPECTED_TOTAL = 3276


class AccountingError(ValueError):
    pass


def derive_successful_executions(components: dict[str, int]) -> int:
    if type(components) is not dict:
        raise AccountingError("COMPONENTS_DICT_REQUIRED")
    if set(components) != set(EXPECTED_COMPONENTS):
        raise AccountingError("COMPONENT_SET_MISMATCH")
    for name, value in components.items():
        if type(name) is not str or type(value) is not int:
            raise AccountingError("EXACT_COMPONENT_TYPES_REQUIRED")
        if value < 0:
            raise AccountingError("NONNEGATIVE_COMPONENT_REQUIRED")
    return (
        components["corrected_pr49_total"]
        + components["unicode_focus_cases"] * components["unicode_focus_repetitions"]
        + components["frozen_safety_cases"] * components["frozen_safety_repetitions"]
        + (
            components["current_repository_gate_cases"]
            - components["historical_repository_gate_cases"]
        )
        * components["repository_gate_repetitions"]
    )


def assert_expected_total(components: dict[str, int], declared_total: int) -> int:
    if type(declared_total) is not int:
        raise AccountingError("DECLARED_TOTAL_INTEGER_REQUIRED")
    if components != EXPECTED_COMPONENTS:
        raise AccountingError("COMPONENT_VALUE_MISMATCH")
    derived = derive_successful_executions(components)
    if derived != EXPECTED_TOTAL or declared_total != derived:
        raise AccountingError("AGGREGATE_MISMATCH")
    return derived
