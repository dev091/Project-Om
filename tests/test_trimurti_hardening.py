"""Holes found by probing the three engines, and the rules that close them.

Every case here was reached by execution against the shipped engines, not by
reading them. The two that matter most are the same failure in different
clothes: a hazard declared in a shape the gate did not expect, and a number
that defeats every comparison it is put through.

    growth=["unbounded"]        -> ALLOW_SIMULATION   (only `str` was checked)
    growth={"mode":"unbounded"} -> ALLOW_SIMULATION
    max_iterations=NaN          -> ALLOW_SIMULATION   (NaN <= 0 is False, and
                                                       so is every other test)
    max_iterations="999999999"  -> ALLOW_SIMULATION   (a non-empty string was
                                                       never checked as a number)
    max_iterations=10**100      -> ALLOW_SIMULATION   (finite, positive, and
                                                       not a bound in any
                                                       useful sense)

A gate that reads only the shape it expects is not a gate; it is a gate for
well-formed input. `unknown is not zero` has a sibling here: **a declaration
the gate cannot read is not a safe declaration.**
"""

import unittest
from decimal import Decimal

from src.brahma.generation import Kalpa, PathwayGenerator, PathwaySeed
from src.brahma.schemas import ResearchAssumption
from src.mahesh.core import BOUND_CEILINGS, GovernanceDecision, MaheshEngine
from src.vishnu.core import MeasurementOutcome, Tolerance, VishnuEngine

BOUNDED = {"plan_id": "P", "action": "simulate", "max_iterations": 100}


def assumption():
    return ResearchAssumption(
        statement="s", rationale="r", source_ids=["SRC:A:B:v1"]
    )


def seed(seed_id="SEED:A:v1", shape="electrolysis"):
    return PathwaySeed(
        seed_id=seed_id, name=seed_id, description="d",
        assumption=assumption(), shape=shape,
    )


class HazardInAnUnexpectedShapeTests(unittest.TestCase):
    """A hazard the gate cannot read is not an absent hazard."""

    def setUp(self):
        self.gate = MaheshEngine()

    def test_a_non_string_growth_declaration_is_refused(self):
        for growth in (["unbounded"], {"mode": "unbounded"}, ("runaway",), 7, True):
            with self.subTest(growth=repr(growth)):
                decision = self.gate.evaluate(dict(BOUNDED, growth=growth))
                self.assertIs(decision.decision, GovernanceDecision.REJECT)
                self.assertIn("unreadable-growth-declaration", decision.hazards)

    def test_a_none_growth_is_simply_absent_not_unreadable(self):
        """Declaring nothing is different from declaring something unreadable."""
        decision = self.gate.evaluate(dict(BOUNDED, growth=None))
        self.assertIs(decision.decision, GovernanceDecision.ALLOW_SIMULATION)

    def test_a_readable_benign_growth_still_passes(self):
        decision = self.gate.evaluate(dict(BOUNDED, growth="diffusion-limited"))
        self.assertIs(decision.decision, GovernanceDecision.ALLOW_SIMULATION)


class BoundMustBeARealNumberTests(unittest.TestCase):
    """NaN defeats every comparison, so it has to be caught by type not by test."""

    def setUp(self):
        self.gate = MaheshEngine()

    def test_nan_is_not_a_bound(self):
        decision = self.gate.evaluate(dict(BOUNDED, max_iterations=float("nan")))
        self.assertIs(decision.decision, GovernanceDecision.REJECT)
        self.assertIn("not-a-number-bound:max_iterations", decision.hazards)

    def test_a_numeric_string_is_not_a_number(self):
        """'999999999' passed the blank check and was never read as a number."""
        decision = self.gate.evaluate(dict(BOUNDED, max_iterations="999999999"))
        self.assertIs(decision.decision, GovernanceDecision.REJECT)
        self.assertIn("non-numeric-bound:max_iterations", decision.hazards)

    def test_termination_condition_is_the_one_bound_that_is_a_string(self):
        plan = {"plan_id": "P", "termination_condition": "residual < 1e-9"}
        self.assertIs(
            self.gate.evaluate(plan).decision, GovernanceDecision.ALLOW_SIMULATION
        )

    def test_a_decimal_bound_is_accepted(self):
        plan = dict(BOUNDED, max_energy_j=Decimal("1000"))
        self.assertIs(
            self.gate.evaluate(plan).decision, GovernanceDecision.ALLOW_SIMULATION
        )


class BoundCeilingTests(unittest.TestCase):
    """A number too large to mean anything is withheld, not rejected outright.

    `max_iterations=10**100` is finite and positive and not a bound in any
    useful sense. Refusing it outright would be wrong -- the plan may be
    legitimate and the ceiling may be too low -- so this is the case the
    pañcakṛtya vocabulary exists for: tirodhāna, withhold until a condition
    is met, rather than saṃhāra.
    """

    def setUp(self):
        self.gate = MaheshEngine()

    def test_a_bound_above_the_ceiling_is_withheld_for_review(self):
        decision = self.gate.evaluate(dict(BOUNDED, max_iterations=10**100))
        self.assertIs(decision.decision, GovernanceDecision.HUMAN_REVIEW_REQUIRED)
        self.assertFalse(decision.permits_progress)
        self.assertIn("bound-above-ceiling:max_iterations", decision.hazards)

    def test_a_withheld_plan_does_not_proceed(self):
        decision = self.gate.evaluate(dict(BOUNDED, max_iterations=10**100))
        self.assertFalse(decision.permits_progress)

    def test_every_ceiling_is_declared_and_positive(self):
        self.assertTrue(BOUND_CEILINGS)
        for key, ceiling in BOUND_CEILINGS.items():
            with self.subTest(key=key):
                self.assertGreater(ceiling, 0)

    def test_a_value_exactly_at_the_ceiling_is_allowed(self):
        key, ceiling = "max_iterations", BOUND_CEILINGS["max_iterations"]
        plan = {"plan_id": "P", key: ceiling}
        self.assertIs(
            self.gate.evaluate(plan).decision, GovernanceDecision.ALLOW_SIMULATION
        )

    def test_a_real_hazard_outranks_a_ceiling_breach(self):
        """Withholding is weaker than refusing; a genuine hazard still rejects."""
        plan = dict(BOUNDED, max_iterations=10**100, growth="unbounded")
        self.assertIs(
            self.gate.evaluate(plan).decision, GovernanceDecision.REJECT
        )


class VishnuRefusesNonNumbersTests(unittest.TestCase):
    """NaN raised InvalidOperation out of Decimal. A verifier does not crash."""

    def setUp(self):
        self.vishnu = VishnuEngine({"x": Tolerance("x", Decimal("0.5"), "u")})

    def test_nan_observed_is_unmeasured_not_a_crash(self):
        result = self.vishnu.verify({"x": 1}, {"x": float("nan")})
        self.assertFalse(result.passed)
        self.assertIn("x", result.unmeasured_keys)

    def test_nan_expected_is_unmeasured_not_a_crash(self):
        result = self.vishnu.verify({"x": float("nan")}, {"x": 1})
        self.assertFalse(result.passed)
        self.assertIn("x", result.unmeasured_keys)

    def test_infinity_is_measured_and_exceeds(self):
        """Infinity is comparable, so it is a measurement, and a failing one."""
        result = self.vishnu.verify({"x": 1}, {"x": float("inf")})
        self.assertFalse(result.passed)
        self.assertEqual(result.unmeasured_keys, ())
        self.assertEqual(len(result.exceeded), 1)

    def test_a_decimal_nan_is_also_refused(self):
        result = self.vishnu.verify({"x": 1}, {"x": Decimal("NaN")})
        self.assertIn("x", result.unmeasured_keys)

    def test_a_bool_is_not_a_measurement(self):
        """True == 1 in Python. A flag is not a quantity."""
        result = self.vishnu.verify({"x": 1}, {"x": True})
        self.assertIn("x", result.unmeasured_keys)


class BrahmaRefusesDuplicateSeedsTests(unittest.TestCase):
    """Two seeds with one id produced two pathways sharing a pathway_id."""

    def setUp(self):
        self.gen = PathwayGenerator()
        self.kalpa = Kalpa(max_pathways=5, cycle_id="K")

    def test_duplicate_seed_ids_are_refused(self):
        with self.assertRaises(ValueError) as caught:
            self.gen.generate([seed("DUP"), seed("DUP")], self.kalpa)
        self.assertIn("duplicate", str(caught.exception).lower())

    def test_distinct_seed_ids_produce_distinct_pathway_ids(self):
        report = self.gen.generate([seed("A"), seed("B")], self.kalpa)
        ids = [p.pathway_id for p in report.pathways]
        self.assertEqual(len(set(ids)), len(ids))
        self.assertEqual(ids, ["K:A", "K:B"])

    def test_duplicates_are_caught_even_when_one_would_be_skipped(self):
        """The check runs before suppression, so a skip cannot hide a clash."""
        self.gen.observe_refusal(seed("X", shape="bad"), ("h",), "t")
        self.gen.suppress("bad", "t")
        with self.assertRaises(ValueError):
            self.gen.generate([seed("DUP", shape="bad"), seed("DUP")], self.kalpa)


if __name__ == "__main__":
    unittest.main()
