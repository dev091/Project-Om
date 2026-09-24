"""Guards that a full-repository mutation sweep found enforced by nothing.

Every `if` in `src/` whose body raises had its condition replaced with
`False` in turn. 77 of 297 survived: rules that could be deleted with CI
staying green. `validation/mutation-sweep-src.md` records that before-state,
committed before this file existed.

This file pins the survivors in the eight worst modules. Two habits it keeps
throughout, because both mistakes are invisible once made:

  **Pin the message, never bare `ValueError`.** Several of these guards, when
  removed, crash a line or two later with the same exception type for an
  unrelated reason, and a bare `assertRaises` passes on that crash while the
  rule stays unpinned.

  **Choose the discriminating input.** Where a second guard would also fire,
  the test proves nothing about the first. Where a value would sail through
  cleanly without the guard, it proves everything.
"""

import unittest
from decimal import Decimal

from src.brahma.feasibility import (
    DimensionAssessment,
    DimensionVerdict,
    FeasibilityDimension,
    FeasibilityReport,
    known_energy_total,
    score_pathway,
)
from src.brahma.generation import Kalpa, PathwayGenerator, PathwaySeed
from src.brahma.schemas import (
    CandidatePathway,
    EvidenceState,
    ResearchAssumption,
)
from src.council.calibration import brier_score
from src.council.physics_verifier import PhysicsCheck, require_physics_gate
from src.council.quality import DIMENSIONS, assess_quality
from src.brahma.resources import UnknownQuantityError
from src.trimurti.improvement import (
    Direction,
    ImprovementLedger,
    Observation,
    RuleDelta,
)
from src.vishnu.core import (
    Deviation,
    MeasurementOutcome,
    Tolerance,
    VerificationResult,
    VishnuEngine,
)
from src.vishnu.memory import Measurement, VerificationHistory


class Refusal:
    def refuses(self, phrase, callable_, *args, exception=ValueError, **kwargs):
        with self.assertRaises(exception) as caught:
            callable_(*args, **kwargs)
        self.assertIn(phrase, str(caught.exception))


def assumption():
    return ResearchAssumption(statement="water is H2O", critical=False)


def seed(**overrides):
    fields = dict(
        seed_id="SEED:GUARD:v1",
        name="a seed",
        description="a seeded pathway",
        assumption=assumption(),
        shape="molecular",
    )
    fields.update(overrides)
    return PathwaySeed(**fields)


class GenerationGuardsTests(Refusal, unittest.TestCase):
    """`src/brahma/generation.py` — 9 of 15 guards were unenforced."""

    def test_a_kalpa_must_be_identified(self):
        for cycle_id in ("", "   ", None):
            with self.subTest(cycle_id=cycle_id):
                self.refuses("must be identified", Kalpa, cycle_id=cycle_id,
                             max_pathways=3)

    def test_a_flag_is_not_a_pathway_ceiling(self):
        """`True == 1` in Python, so a flag reads as a bound of one."""
        self.refuses("must be an int", Kalpa, cycle_id="c", max_pathways=True)

    def test_a_non_integer_ceiling_is_refused(self):
        self.refuses("must be an int", Kalpa, cycle_id="c", max_pathways=3.0)

    def test_a_seed_field_must_be_a_non_empty_string(self):
        for field in ("seed_id", "name", "description"):
            with self.subTest(field=field):
                self.refuses("must be a non-empty string", seed, **{field: "  "})

    def test_a_seed_carries_a_typed_assumption(self):
        """A string that reads like an assumption is not one."""
        self.refuses(
            "not a claim", seed, assumption="water is H2O"
        )

    def test_a_bare_string_is_not_a_list_of_suppressed_shapes(self):
        self.refuses(
            "must be a sequence of shapes", PathwayGenerator,
            suppressed_shapes="molecular",
        )

    def test_a_bare_string_is_not_a_list_of_seeds(self):
        generator = PathwayGenerator()
        self.refuses(
            "must be a sequence of PathwaySeed",
            generator.generate, "SEED:GUARD:v1", Kalpa(cycle_id="c", max_pathways=3),
        )

    def test_every_seed_must_be_typed(self):
        generator = PathwayGenerator()
        self.refuses(
            "must be a PathwaySeed record",
            generator.generate, ["SEED:GUARD:v1"],
            Kalpa(cycle_id="c", max_pathways=3),
        )

    def test_a_generator_of_seeds_is_not_consumed_by_validation(self):
        """Asking why a guard was unreachable found a real defect.

        `generate` walked `seeds` twice. A generator was exhausted by the
        first walk, so the second produced nothing and the caller was told
        "generation produced nothing and gave no reason" -- about a seed
        that had just been validated. `if not seeds` is also always False
        for a generator, so the empty case could not report itself.
        """
        generator = PathwayGenerator()
        kalpa = Kalpa(cycle_id="c", max_pathways=3)
        from_list = generator.generate([seed()], kalpa)
        from_generator = generator.generate((s for s in [seed()]), kalpa)
        self.assertEqual(
            len(from_generator.pathways), len(from_list.pathways)
        )
        self.assertEqual(from_generator.reasons, from_list.reasons)

    def test_an_empty_generator_still_says_nothing_was_supplied(self):
        report = PathwayGenerator().generate(
            (s for s in []), Kalpa(cycle_id="c", max_pathways=3)
        )
        self.assertEqual(report.pathways, ())
        self.assertTrue(any("no seed supplied" in r for r in report.reasons))

    def test_a_suppressed_shape_must_be_named(self):
        generator = PathwayGenerator()
        self.refuses("must be named", generator.suppress, "   ", "2026-09-24")


class VishnuCoreGuardsTests(Refusal, unittest.TestCase):
    """`src/vishnu/core.py` — 8 of 14 guards were unenforced."""

    def test_a_tolerance_field_must_be_a_non_empty_string(self):
        for field in ("key", "unit"):
            with self.subTest(field=field):
                fields = dict(key="mass", limit=Decimal("1"), unit="kg")
                fields[field] = "   "
                self.refuses("must be a non-empty string", Tolerance, **fields)

    def test_a_negative_tolerance_is_refused(self):
        """A negative allowance admits nothing and reads as a tight one."""
        self.refuses(
            "cannot be negative", Tolerance, key="mass", limit=Decimal("-1"), unit="kg"
        )

    def test_tolerances_on_different_keys_are_not_comparable(self):
        mass = Tolerance(key="mass", limit=Decimal("1"), unit="kg")
        energy = Tolerance(key="energy", limit=Decimal("1"), unit="kg")
        self.refuses("comparable only on the same key", mass.tighter_than, energy)

    def test_tolerances_in_different_units_are_not_comparable(self):
        grams = Tolerance(key="mass", limit=Decimal("1"), unit="g")
        kilos = Tolerance(key="mass", limit=Decimal("1"), unit="kg")
        self.refuses("comparable only on the same key", grams.tighter_than, kilos)

    def test_a_deviation_outcome_must_be_typed(self):
        self.refuses(
            "must be a MeasurementOutcome", Deviation, key="mass", expected=None,
            observed=None, magnitude=None, tolerance=None, outcome="within",
        )

    def test_a_measured_outcome_must_carry_what_it_measured(self):
        """WITHIN asserts a measurement, so it needs the measurement."""
        for missing in ("tolerance", "magnitude"):
            with self.subTest(missing=missing):
                fields = dict(
                    key="mass", expected=Decimal("1"), observed=Decimal("1"),
                    magnitude=Decimal("0"),
                    tolerance=Tolerance(key="mass", limit=Decimal("1"), unit="kg"),
                    outcome=MeasurementOutcome.WITHIN,
                )
                fields[missing] = None
                self.refuses("requires both a tolerance", Deviation, **fields)

    def test_a_result_cannot_pass_over_an_exceedance(self):
        exceeded = Deviation(
            key="mass", expected=Decimal("1"), observed=Decimal("9"),
            magnitude=Decimal("8"),
            tolerance=Tolerance(key="mass", limit=Decimal("1"), unit="kg"),
            outcome=MeasurementOutcome.EXCEEDED,
        )
        self.refuses(
            "cannot pass while a deviation exceeded",
            VerificationResult, passed=True, deviations=(exceeded,),
        )

    def test_tightening_must_cite_a_recorded_observation(self):
        engine = VishnuEngine(
            {"mass": Tolerance(key="mass", limit=Decimal("5"), unit="kg")}
        )
        self.refuses(
            "has to cite what was measured",
            engine.tighten,
            Tolerance(key="mass", limit=Decimal("1"), unit="kg"),
            "2026-09-24",
        )


class ImprovementGuardsTests(Refusal, unittest.TestCase):
    """`src/trimurti/improvement.py` — 7 of 13 guards were unenforced."""

    def observation(self, **overrides):
        fields = dict(
            observed_at="2026-09-24", engine="vishnu", subject_id="PWY:1",
            outcome="exceeded", detail={"key": "mass"},
        )
        fields.update(overrides)
        return Observation(**fields)

    def delta(self, **overrides):
        fields = dict(
            rule_id="tolerance:mass", direction=Direction.TIGHTEN,
            description="5 -> 1", evidence=(self.observation(),),
        )
        fields.update(overrides)
        return RuleDelta(**fields)

    def test_an_observation_field_must_be_a_non_empty_string(self):
        for field in ("observed_at", "engine", "subject_id", "outcome"):
            with self.subTest(field=field):
                self.refuses(
                    "must be a non-empty string", self.observation, **{field: "  "}
                )

    def test_a_delta_field_must_be_a_non_empty_string(self):
        for field in ("rule_id", "description"):
            with self.subTest(field=field):
                self.refuses("must be a non-empty string", self.delta, **{field: " "})

    def test_a_bare_string_is_not_a_list_of_observations(self):
        self.refuses(
            "must be a sequence of Observations", self.delta, evidence="obs"
        )

    def test_evidence_entries_must_be_typed(self):
        self.refuses(
            "must be Observation records", self.delta, evidence=("an observation",)
        )

    def test_a_ledger_belongs_to_a_named_engine(self):
        for engine in ("", "   ", None):
            with self.subTest(engine=engine):
                self.refuses("belongs to a named engine", ImprovementLedger, engine)

    def test_only_observations_may_be_appended(self):
        self.refuses(
            "only Observation records", ImprovementLedger("vishnu").observe, "obs"
        )

    def test_only_deltas_may_be_proposed(self):
        self.refuses(
            "only RuleDelta records", ImprovementLedger("vishnu").propose, "delta"
        )


class VishnuMemoryGuardsTests(Refusal, unittest.TestCase):
    """`src/vishnu/memory.py` — 4 of 7 guards were unenforced."""

    def measurement(self, **overrides):
        fields = dict(
            subject_id="PWY:1", key="mass", magnitude=Decimal("1"),
            limit=Decimal("5"), at="2026-09-24",
        )
        fields.update(overrides)
        return Measurement(**fields)

    def test_a_measurement_field_must_be_a_non_empty_string(self):
        for field in ("subject_id", "key", "at"):
            with self.subTest(field=field):
                self.refuses(
                    "must be a non-empty string", self.measurement, **{field: " "}
                )

    def test_a_limit_must_be_positive(self):
        """Zero, not negative: a zero limit admits nothing and is not a limit."""
        self.refuses("must be positive", self.measurement, limit=Decimal("0"))

    def test_a_magnitude_is_a_distance(self):
        self.refuses(
            "cannot be negative", self.measurement, magnitude=Decimal("-1")
        )

    def test_a_flag_is_not_a_window(self):
        self.refuses("window must be an int", VerificationHistory().drift,
                     "PWY:1", "mass", True)


class FeasibilityGuardsTests(Refusal, unittest.TestCase):
    """`src/brahma/feasibility.py` — 7 of 11 guards were unenforced."""

    def pathway(self, **overrides):
        fields = dict(
            pathway_id="PWY:GUARD:v1", name="guard", description="d",
            evidence_state=EvidenceState.SPECULATIVE,
        )
        fields.update(overrides)
        return CandidatePathway(**fields)

    def assessment(self, **overrides):
        fields = dict(
            dimension=DIMENSION_ONE, verdict=DimensionVerdict.UNKNOWN,
            reason="not estimated",
        )
        fields.update(overrides)
        return DimensionAssessment(**fields)

    def test_an_empty_pathway_set_has_no_total(self):
        """Absence is not zero -- the rule the module exists for."""
        self.refuses(
            "absence is not zero", known_energy_total, [],
            exception=UnknownQuantityError,
        )

    def test_an_untyped_ledger_is_refused(self):
        self.refuses(
            "must be a ResourceLedger", score_pathway, self.pathway(),
            ledger="a ledger",
        )

    def test_an_assessment_dimension_must_be_typed(self):
        self.refuses(
            "must be a FeasibilityDimension", self.assessment, dimension="maturity"
        )

    def test_an_assessment_verdict_must_be_typed(self):
        self.refuses("must be a DimensionVerdict", self.assessment, verdict="UNKNOWN")

    def test_a_report_needs_a_pathway_id(self):
        self.refuses(
            "must be a nonblank string", FeasibilityReport, pathway_id="  ",
            assessments=(),
        )

    def test_report_assessments_must_be_typed(self):
        self.refuses(
            "must be DimensionAssessment records", FeasibilityReport,
            pathway_id="PWY:GUARD:v1", assessments=("maturity",),
        )

    def test_a_report_cannot_assess_one_dimension_twice(self):
        """Every dimension present, one of them twice.

        A shorter fixture fails the *missing dimensions* guard first and
        proves nothing about this one -- the discriminating input has to
        satisfy every rule except the one under test.
        """
        from src.brahma.feasibility import DIMENSIONS

        complete = tuple(
            self.assessment(dimension=d) for d in DIMENSIONS
        )
        self.refuses(
            "duplicate dimensions", FeasibilityReport, pathway_id="PWY:GUARD:v1",
            assessments=complete + (complete[0],),
        )

    def test_a_complete_report_is_accepted(self):
        from src.brahma.feasibility import DIMENSIONS

        report = FeasibilityReport(
            pathway_id="PWY:GUARD:v1",
            assessments=tuple(self.assessment(dimension=d) for d in DIMENSIONS),
        )
        self.assertEqual(len(report.assessments), len(DIMENSIONS))


class SmallCouncilModuleGuardsTests(Refusal, unittest.TestCase):
    """Three modules where **every** guard was unenforced.

    They are small, which is how it happened and is not an excuse: a module
    whose every refusal can be deleted silently is a module whose refusals
    are decoration.
    """

    def scores(self, **overrides):
        values = {name: 3.0 for name in DIMENSIONS}
        values.update(overrides)
        return values

    def test_a_missing_quality_dimension_is_named(self):
        partial = self.scores()
        dropped = DIMENSIONS[0]
        del partial[dropped]
        self.refuses("Missing quality dimensions", assess_quality, partial)
        with self.assertRaises(ValueError) as caught:
            assess_quality(partial)
        self.assertIn(dropped, str(caught.exception))

    def test_a_score_outside_the_band_is_refused(self):
        for bad in (-0.1, 5.1):
            with self.subTest(score=bad):
                self.refuses(
                    "must be between 0 and 5", assess_quality,
                    self.scores(**{DIMENSIONS[0]: bad}),
                )

    def test_a_score_at_the_band_edges_is_accepted(self):
        for edge in (0.0, 5.0):
            with self.subTest(score=edge):
                assess_quality(self.scores(**{DIMENSIONS[0]: edge}))

    def test_a_failed_physics_check_does_not_pass_the_gate(self):
        failing = PhysicsCheck(
            dimensional_consistency=True, conservation_laws_checked=False,
            boundary_conditions_explicit=True, assumptions_explicit=True,
            order_of_magnitude_checked=True, independent_recalculation=True,
        )
        self.refuses("Physics verification failed", require_physics_gate, failing)

    def test_the_failed_gate_names_which_check_failed(self):
        failing = PhysicsCheck(
            dimensional_consistency=True, conservation_laws_checked=False,
            boundary_conditions_explicit=True, assumptions_explicit=True,
            order_of_magnitude_checked=True, independent_recalculation=True,
        )
        with self.assertRaises(ValueError) as caught:
            require_physics_gate(failing)
        self.assertIn("conservation_laws_checked", str(caught.exception))

    def test_a_passing_check_clears_the_gate(self):
        require_physics_gate(PhysicsCheck(*(True,) * 6))

    def test_a_brier_score_over_nothing_is_refused(self):
        """Zero points is not a perfect score; it is no score."""
        self.refuses("At least one calibration point", brier_score, [])


DIMENSION_ONE = list(FeasibilityDimension)[0]


if __name__ == "__main__":
    unittest.main()
