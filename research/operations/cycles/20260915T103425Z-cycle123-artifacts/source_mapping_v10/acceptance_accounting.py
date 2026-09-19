from __future__ import annotations


# Repository-backed accounting authority.  A tuple-of-tuples is immutable and
# deliberately private: callers receive a fresh dict through
# expected_components(), never the object consulted by the validator.
_REPOSITORY_COMPONENT_ITEMS: tuple[tuple[str, int], ...] = (
    ("corrected_pr49_total", 2714),
    ("unicode_focus_cases", 19),
    ("unicode_focus_repetitions", 2),
    ("frozen_safety_cases", 260),
    ("frozen_safety_repetitions", 2),
    ("historical_repository_gate_cases", 63),
    ("current_repository_gate_cases", 71),
    ("repository_gate_repetitions", 2),
    ("remediation_focus_cases", 20),
    ("remediation_focus_repetitions", 2),
)
_REPOSITORY_COMPONENT_NAMES = frozenset(name for name, _ in _REPOSITORY_COMPONENT_ITEMS)
_EXPECTED_TOTAL = 3328
MAX_COMPONENT_VALUE = 1_000_000
MAX_DECLARED_TOTAL = 10_000_000


class AccountingError(ValueError):
    pass


def expected_components() -> dict[str, int]:
    """Return a disposable copy; caller mutation cannot change authority."""
    return dict(_REPOSITORY_COMPONENT_ITEMS)


def expected_total() -> int:
    return _EXPECTED_TOTAL


def _validated_components(components: dict[str, int]) -> dict[str, int]:
    """Validate exact types and resource bounds before set/equality/arithmetic."""
    if type(components) is not dict:
        raise AccountingError("COMPONENTS_DICT_REQUIRED")
    for name, value in components.items():
        if type(name) is not str or type(value) is not int:
            raise AccountingError("EXACT_COMPONENT_TYPES_REQUIRED")
        # Compare only after the exact-int check.  The explicit upper bound
        # prevents arbitrarily large integers from entering multiplication or
        # aggregate arithmetic in the directly callable calculator.
        if value < 0:
            raise AccountingError("NONNEGATIVE_COMPONENT_REQUIRED")
        if value > MAX_COMPONENT_VALUE:
            raise AccountingError("COMPONENT_VALUE_OUT_OF_RANGE")
    if len(components) != len(_REPOSITORY_COMPONENT_ITEMS):
        raise AccountingError("COMPONENT_SET_MISMATCH")
    if frozenset(components.keys()) != _REPOSITORY_COMPONENT_NAMES:
        raise AccountingError("COMPONENT_SET_MISMATCH")
    return components


def derive_successful_executions(components: dict[str, int]) -> int:
    components = _validated_components(components)
    return (
        components["corrected_pr49_total"]
        + components["unicode_focus_cases"] * components["unicode_focus_repetitions"]
        + components["frozen_safety_cases"] * components["frozen_safety_repetitions"]
        + (
            components["current_repository_gate_cases"]
            - components["historical_repository_gate_cases"]
        )
        * components["repository_gate_repetitions"]
        + components["remediation_focus_cases"]
        * components["remediation_focus_repetitions"]
    )


def assert_expected_total(components: dict[str, int], declared_total: int) -> int:
    if type(declared_total) is not int:
        raise AccountingError("DECLARED_TOTAL_INTEGER_REQUIRED")
    if declared_total < 0 or declared_total > MAX_DECLARED_TOTAL:
        raise AccountingError("DECLARED_TOTAL_OUT_OF_RANGE")
    derived = derive_successful_executions(components)
    # Only exact built-in str/int values have reached this point.  Compare each
    # repository-bound component after validation, so hostile __eq__ methods
    # cannot run before the typed boundary.
    for name, expected in _REPOSITORY_COMPONENT_ITEMS:
        if components[name] != expected:
            raise AccountingError("COMPONENT_VALUE_MISMATCH")
    if derived != _EXPECTED_TOTAL or declared_total != derived:
        raise AccountingError("AGGREGATE_MISMATCH")
    return derived
