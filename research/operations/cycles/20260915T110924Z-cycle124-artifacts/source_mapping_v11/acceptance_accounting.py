from __future__ import annotations


class AccountingError(ValueError):
    """Typed failure at the bounded acceptance-accounting boundary."""


def expected_components() -> dict[str, int]:
    """Return a fresh copy of authority embedded as function-local code data."""
    return {
        "corrected_pr49_total": 2714,
        "unicode_focus_cases": 19,
        "unicode_focus_repetitions": 2,
        "frozen_safety_cases": 260,
        "frozen_safety_repetitions": 2,
        "historical_repository_gate_cases": 63,
        "current_repository_gate_cases": 79,
        "repository_gate_repetitions": 2,
        "cycle123_remediation_focus_cases": 20,
        "cycle123_remediation_focus_repetitions": 2,
        "cycle124_remediation_focus_cases": 17,
        "cycle124_remediation_focus_repetitions": 2,
    }


def expected_total() -> int:
    """Return the repository-bound expected total without a global lookup."""
    return 3378


def _validated_components(components: dict[str, int]) -> dict[str, int]:
    """Check exact types, names, and scalar bounds before any arithmetic."""
    if type(components) is not dict:
        raise AccountingError("COMPONENTS_DICT_REQUIRED")
    for name, value in components.items():
        if type(name) is not str or type(value) is not int:
            raise AccountingError("EXACT_COMPONENT_TYPES_REQUIRED")
        if value < 0:
            raise AccountingError("NONNEGATIVE_COMPONENT_REQUIRED")
        if value > 1_000_000:
            raise AccountingError("COMPONENT_VALUE_OUT_OF_RANGE")
    names = frozenset({
        "corrected_pr49_total",
        "unicode_focus_cases",
        "unicode_focus_repetitions",
        "frozen_safety_cases",
        "frozen_safety_repetitions",
        "historical_repository_gate_cases",
        "current_repository_gate_cases",
        "repository_gate_repetitions",
        "cycle123_remediation_focus_cases",
        "cycle123_remediation_focus_repetitions",
        "cycle124_remediation_focus_cases",
        "cycle124_remediation_focus_repetitions",
    })
    if len(components) != 12 or frozenset(components.keys()) != names:
        raise AccountingError("COMPONENT_SET_MISMATCH")
    return components


def _bounded_product(left: int, right: int) -> int:
    # Inputs have already passed the exact-int and 0..1,000,000 boundary.
    # Division checks the product bound without first allocating a large int.
    if left and right > 10_000_000 // left:
        raise AccountingError("COMPONENT_PRODUCT_OUT_OF_RANGE")
    return left * right


def _bounded_add(total: int, term: int) -> int:
    if term < 0 or term > 10_000_000 - total:
        raise AccountingError("DERIVED_TOTAL_OUT_OF_RANGE")
    return total + term


def derive_successful_executions(components: dict[str, int]) -> int:
    components = _validated_components(components)
    current = components["current_repository_gate_cases"]
    historical = components["historical_repository_gate_cases"]
    if current < historical:
        raise AccountingError("REPOSITORY_GATE_REGRESSION")

    total = components["corrected_pr49_total"]
    if total > 10_000_000:
        raise AccountingError("DERIVED_TOTAL_OUT_OF_RANGE")
    for left_name, right_name in (
        ("unicode_focus_cases", "unicode_focus_repetitions"),
        ("frozen_safety_cases", "frozen_safety_repetitions"),
        ("cycle123_remediation_focus_cases", "cycle123_remediation_focus_repetitions"),
        ("cycle124_remediation_focus_cases", "cycle124_remediation_focus_repetitions"),
    ):
        total = _bounded_add(
            total,
            _bounded_product(components[left_name], components[right_name]),
        )
    total = _bounded_add(
        total,
        _bounded_product(current - historical, components["repository_gate_repetitions"]),
    )
    return total


def assert_expected_total(components: dict[str, int], declared_total: int) -> int:
    if type(declared_total) is not int:
        raise AccountingError("DECLARED_TOTAL_INTEGER_REQUIRED")
    if declared_total < 0 or declared_total > 10_000_000:
        raise AccountingError("DECLARED_TOTAL_OUT_OF_RANGE")
    derived = derive_successful_executions(components)
    authority = (
        ("corrected_pr49_total", 2714),
        ("unicode_focus_cases", 19),
        ("unicode_focus_repetitions", 2),
        ("frozen_safety_cases", 260),
        ("frozen_safety_repetitions", 2),
        ("historical_repository_gate_cases", 63),
        ("current_repository_gate_cases", 79),
        ("repository_gate_repetitions", 2),
        ("cycle123_remediation_focus_cases", 20),
        ("cycle123_remediation_focus_repetitions", 2),
        ("cycle124_remediation_focus_cases", 17),
        ("cycle124_remediation_focus_repetitions", 2),
    )
    for name, expected in authority:
        if components[name] != expected:
            raise AccountingError("COMPONENT_VALUE_MISMATCH")
    if derived != 3378 or declared_total != derived:
        raise AccountingError("AGGREGATE_MISMATCH")
    return derived
