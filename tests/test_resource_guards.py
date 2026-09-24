"""The twenty-one rules in `resources.py` that nothing enforced.

Found by measurement, not by reading. Every `if` in the module whose body
raises was disabled in turn -- a real semantic change, not the no-op of
deleting the `if` and leaving its body -- and the suite was run against each.
**21 of 42 guards survived.** The module refused things that no test required
it to refuse, so any of those rules could have been deleted silently.

Applying `skills/fidelity-calibration` to that result rather than quoting it
bare: 21/42 is a 50.00% escape rate with a 95% interval of
**[35.53%, 64.47%]**. The point estimate is not the claim.

The carried-forward note called this "thirteen unpinned rules". It was
counted by hand and it undercounted by eight, which is the argument for
measuring.

Every assertion below pins a **distinctive message**, never just `ValueError`.
Several of these guards, when removed, crash a line or two later with the same
exception type for an unrelated reason -- a bare `assertRaises` passes on that
crash and the rule stays unpinned. That mistake has been made repeatedly in
this repository and it is what a bare type assertion buys you.
"""

import unittest
from decimal import Decimal

from src.brahma.resources import (
    QuantityKind,
    QuantityLabel,
    QuantityStatus,
    DeclaredValueEstimator,
    ResourceLedger,
    ResourceQuantity,
    SystemBoundary,
    UnknownQuantityError,
    parse_resource_identifier,
)

DIGEST = "b" * 64
ZERO_DIGEST = "0" * 64


def boundary(**overrides):
    fields = dict(
        boundary_id="BND:GUARD:v1",
        description="a declared simulation boundary",
        included=("compute",),
        excluded=("fabrication",),
    )
    fields.update(overrides)
    return SystemBoundary(**fields)


def quantity(**overrides):
    fields = dict(
        quantity_id="QTY:GUARD:E:v1",
        kind=QuantityKind.ENERGY,
        status=QuantityStatus.KNOWN,
        value=Decimal("1"),
        unit="J",
        boundary_id="BND:GUARD:v1",
        label=QuantityLabel.MODEL_OUTPUT,
        uncertainty="stated",
        falsifier="reject on unit mismatch",
    )
    fields.update(overrides)
    return ResourceQuantity(**fields)


def ledger(**overrides):
    fields = dict(
        ledger_id="RLG:GUARD:v1",
        boundary=boundary(),
        quantities=(quantity(),),
    )
    fields.update(overrides)
    return ResourceLedger(**fields)


class Refusal:
    """Assert a refusal by what it said, not merely that it happened."""

    def refuses(self, phrase, callable_, *args, exception=ValueError, **kwargs):
        with self.assertRaises(exception) as caught:
            callable_(*args, **kwargs)
        self.assertIn(phrase, str(caught.exception))


class IdentifierGuardsTests(Refusal, unittest.TestCase):
    def test_an_unknown_prefix_is_refused(self):
        self.refuses(
            "unknown resource identifier prefix",
            parse_resource_identifier, "ZZZ:A:v1", "ZZZ",
        )

    def test_a_non_string_identifier_is_refused(self):
        self.refuses(
            "must be a string, got int",
            parse_resource_identifier, 12345, "BND",
        )

    def test_an_overlong_identifier_is_refused(self):
        """Refused for its length, not for failing the pattern afterwards."""
        long_id = "BND:" + "A" * 300 + ":v1"
        self.refuses("must be at most", parse_resource_identifier, long_id, "BND")

    def test_a_blank_text_field_is_refused(self):
        self.refuses("must be a nonblank string", boundary, description="   ")


class SequenceGuardsTests(Refusal, unittest.TestCase):
    """`tuple("abc")` is `('a','b','c')`, which is the whole problem."""

    def test_a_bare_string_is_not_a_list_of_terms(self):
        self.refuses("not a bare string", boundary, included="compute")

    def test_duplicate_terms_are_refused(self):
        self.refuses(
            "contains duplicate entries", boundary, included=("compute", "compute")
        )

    def test_a_bare_string_is_not_a_list_of_source_ids(self):
        self.refuses(
            "not a bare string",
            quantity,
            label=QuantityLabel.UNVERIFIED_SOURCE_VALUE,
            source_ids="SRC:GUARD:A:v1",
        )

    def test_duplicate_source_ids_are_refused(self):
        self.refuses(
            "contains duplicate identifiers",
            quantity,
            label=QuantityLabel.UNVERIFIED_SOURCE_VALUE,
            source_ids=("SRC:GUARD:A:v1", "SRC:GUARD:A:v1"),
        )


class DigestGuardsTests(Refusal, unittest.TestCase):
    def test_a_malformed_digest_is_refused(self):
        self.refuses(
            "64-character lowercase sha256",
            quantity,
            label=QuantityLabel.MEASUREMENT,
            evidence_receipt_sha256="not-a-digest",
        )

    def test_the_all_zero_placeholder_digest_is_refused(self):
        """Well-formed and meaningless: the shape of a receipt nobody took."""
        self.refuses(
            "all-zero placeholder digest",
            quantity,
            label=QuantityLabel.MEASUREMENT,
            evidence_receipt_sha256=ZERO_DIGEST,
        )

    def test_a_real_digest_is_accepted(self):
        record = quantity(
            label=QuantityLabel.MEASUREMENT, evidence_receipt_sha256=DIGEST
        )
        self.assertEqual(record.evidence_receipt_sha256, DIGEST)


class BoundaryGuardsTests(Refusal, unittest.TestCase):
    def test_a_non_boolean_device_flag_is_refused(self):
        """0, not 1.

        With 1 the removed guard still raises -- the simulation-only rule
        catches the truthy value -- so the test would pass for the wrong
        reason. 0 is falsy, so only the type guard stands between it and a
        silently accepted boundary.
        """
        self.refuses("must be a boolean", boundary, physical_device_present=0)

    def test_a_declared_physical_device_is_still_refused(self):
        self.refuses(
            "simulation-only", boundary, physical_device_present=True
        )


class QuantityGuardsTests(Refusal, unittest.TestCase):
    def test_a_non_string_note_is_refused(self):
        self.refuses("note must be a string", quantity, note=123)

    def test_an_unknown_quantity_must_be_labelled_speculation(self):
        self.refuses(
            "must be labelled SPECULATION",
            quantity,
            status=QuantityStatus.UNKNOWN,
            value=None,
            label=QuantityLabel.MEASUREMENT,
            evidence_receipt_sha256=DIGEST,
        )

    def test_a_known_value_must_be_a_decimal(self):
        self.refuses("must be a Decimal", quantity, value=5)

    def test_a_known_value_must_be_finite(self):
        """Infinity is a Decimal and is not a quantity.

        Without the guard it constructs: `Infinity < 0` is False, so the
        negativity rule below lets it through.
        """
        self.refuses("must be finite", quantity, value=Decimal("Infinity"))

    def test_an_unverified_source_value_must_name_a_source(self):
        self.refuses(
            "requires at least one source id",
            quantity,
            label=QuantityLabel.UNVERIFIED_SOURCE_VALUE,
            source_ids=(),
        )


class LedgerGuardsTests(Refusal, unittest.TestCase):
    def test_an_untyped_boundary_is_refused(self):
        self.refuses("must be a typed SystemBoundary", ledger, boundary="BND:GUARD:v1")

    def test_an_untyped_quantity_is_refused(self):
        self.refuses(
            "must be typed ResourceQuantity records",
            ledger,
            quantities=("QTY:GUARD:E:v1",),
        )

    def test_a_non_string_ledger_note_is_refused(self):
        self.refuses("note must be a string", ledger, note=object())

    def test_an_unaccounted_kind_is_not_zero(self):
        """The rule the whole module exists for, and nothing tested it."""
        self.refuses(
            "an unaccounted kind is not zero",
            ledger().total,
            QuantityKind.MASS,
            exception=UnknownQuantityError,
        )

    def test_an_accounted_kind_still_totals(self):
        self.assertEqual(ledger().total(QuantityKind.ENERGY), Decimal("1"))


class EstimatorGuardsTests(Refusal, unittest.TestCase):
    class Pathway:
        def __init__(self, **fields):
            self.pathway_id = "PWY:GUARD:v1"
            for name, value in fields.items():
                setattr(self, name, value)

    def test_a_non_numeric_estimate_is_refused(self):
        self.refuses(
            "must be a number or None, got str",
            DeclaredValueEstimator().estimate,
            self.Pathway(estimated_energy_j="lots"),
        )

    def test_a_boolean_is_not_a_number(self):
        """`True == 1` in Python. A flag is not an energy."""
        self.refuses(
            "must be a number or None, got bool",
            DeclaredValueEstimator().estimate,
            self.Pathway(estimated_energy_j=True),
        )

    def test_none_still_means_not_estimated(self):
        result = DeclaredValueEstimator().estimate(self.Pathway(estimated_energy_j=None))
        energy = [q for q in result.quantities if q.kind is QuantityKind.ENERGY][0]
        self.assertIs(energy.status, QuantityStatus.UNKNOWN)
        self.assertIsNone(energy.value)


if __name__ == "__main__":
    unittest.main()
