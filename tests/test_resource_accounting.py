"""Tests for the Phase 1 R5 resource/energy accounting and Feasibility Engine.

The adversarial tests are the point of this file. Each one is written so that
the obvious wrong implementation -- coercing an unknown to zero, omitting a
dimension that could not be estimated, or collapsing nine dimensions into one
number -- makes it fail.
"""

import unittest
from decimal import Decimal

from src.brahma.feasibility import (
    DIMENSIONS,
    DimensionAssessment,
    DimensionVerdict,
    FeasibilityDimension,
    FeasibilityReport,
    classify_blueprint,
    energy_sort_key,
    known_energy_total,
    rank_pathways,
    score_pathway,
    score_pathways,
)
from src.brahma.resources import (
    DECLARED_BOUNDARY,
    NULL_BOUNDARY,
    RECORD_BOUNDARY,
    DeclaredValueEstimator,
    InexactSumError,
    QuantityKind,
    QuantityLabel,
    QuantityStatus,
    ResourceLedger,
    ResourceQuantity,
    SystemBoundary,
    UnitMismatchError,
    UnknownQuantityError,
    UnknownResourceEstimator,
    balance,
    parse_resource_identifier,
    sum_quantities,
    unknown_quantity,
)
from src.brahma.schemas import (
    CandidatePathway,
    EvidenceState,
    ResearchAssumption,
    ResearchUncertainty,
)


BOUNDARY = SystemBoundary(
    boundary_id="BND:TEST:ANALYTICAL:v1",
    description="One-mole analytical endpoint, digital only",
    included=("stoichiometric feedstock", "rounded molar masses"),
    excluded=("equipment", "kinetics", "yield", "upstream production"),
)


def known(qid, kind, value, unit, label=QuantityLabel.MODEL_OUTPUT, boundary=BOUNDARY):
    return ResourceQuantity(
        quantity_id=qid,
        kind=kind,
        status=QuantityStatus.KNOWN,
        value=value,
        unit=unit,
        boundary_id=boundary.boundary_id,
        label=label,
        uncertainty="preserved explicitly; no new measurement",
        falsifier="reject on unit, boundary or arithmetic mismatch",
    )


def unknown(qid, kind, unit, boundary=BOUNDARY):
    return unknown_quantity(
        quantity_id=qid,
        kind=kind,
        unit=unit,
        boundary_id=boundary.boundary_id,
        reason="not established; unknown is not zero",
    )


def pathway(pid="PATH:TEST:v1", **kwargs):
    base = dict(
        pathway_id=pid,
        name=kwargs.pop("name", "test pathway"),
        description="a test pathway",
        # SPECULATIVE, not FRONTIER: these cases exercise resource and
        # feasibility dimensions, and the evidence state was incidental. A
        # pathway may now only assert above SPECULATIVE when an assumption
        # links a source, so an asserted default would make every case here
        # carry evidence it is not about.
        evidence_state=kwargs.pop("evidence_state", EvidenceState.SPECULATIVE),
    )
    base.update(kwargs)
    # Where a case genuinely wants an asserted state -- classification,
    # maturity, ranking by evidence -- satisfy the linkage rule here rather
    # than at every call site. This is a convenience for tests that are not
    # about linkage; the rule itself is pinned in
    # tests/test_evidence_state_enforcement.py, which builds its pathways
    # directly and would catch this helper masking it.
    if base["evidence_state"] is not EvidenceState.SPECULATIVE and not base.get(
        "assumptions"
    ):
        base["assumptions"] = [
            ResearchAssumption(
                statement="test linkage",
                rationale="satisfies the source-linkage rule",
                source_ids=["SRC:TEST:FIXTURE:v1"],
            )
        ]
    return CandidatePathway(**base)


# ---------------------------------------------------------------------------
# THE non-negotiable property: unknown is not zero
# ---------------------------------------------------------------------------


class UnknownIsNotZeroTests(unittest.TestCase):
    """Adversarial: every path by which an unknown could become a zero."""

    def test_unestimated_energy_never_ranks_better_than_a_huge_estimate(self):
        """The headline property. None must lose to 1e18 J, not beat it."""
        unestimated = pathway("PATH:NONE:v1", name="aaa-unestimated", estimated_energy_j=None)
        enormous = pathway("PATH:HUGE:v1", name="zzz-enormous", estimated_energy_j=1e18)

        # Direct key comparison: the unknown bucket sorts strictly after.
        self.assertGreater(energy_sort_key(unestimated), energy_sort_key(enormous))

        # And through the real ranking, where the unestimated pathway also has
        # the alphabetically-first name, so a naive tiebreak would put it first.
        ordered = rank_pathways([unestimated, enormous])
        self.assertEqual(
            [p.pathway_id for p in ordered], ["PATH:HUGE:v1", "PATH:NONE:v1"]
        )

    def test_unestimated_energy_loses_to_zero_and_to_tiny_estimates(self):
        for other in (0.0, 1e-30, 1.0):
            with self.subTest(other=other):
                none_key = energy_sort_key(pathway(estimated_energy_j=None))
                other_key = energy_sort_key(pathway(estimated_energy_j=other))
                self.assertGreater(none_key, other_key)

    def test_unknown_quantity_cannot_hold_a_value(self):
        with self.assertRaises(ValueError) as ctx:
            ResourceQuantity(
                quantity_id="QTY:TEST:E:v1",
                kind=QuantityKind.ENERGY,
                status=QuantityStatus.UNKNOWN,
                value=Decimal("0"),
                unit="J",
                boundary_id=BOUNDARY.boundary_id,
                label=QuantityLabel.SPECULATION,
                uncertainty="not established",
                falsifier="reject null-to-zero",
            )
        self.assertIn("unknown is not zero", str(ctx.exception))

    def test_require_value_refuses_rather_than_returning_zero(self):
        q = unknown("QTY:TEST:E:v1", QuantityKind.ENERGY, "J")
        with self.assertRaises(UnknownQuantityError):
            q.require_value()
        self.assertIsNone(q.value)
        self.assertFalse(hasattr(q, "value_or_zero"))

    def test_summing_a_set_containing_an_unknown_raises(self):
        items = [
            known("QTY:TEST:M1:v1", QuantityKind.MASS, Decimal("2.5"), "g"),
            unknown("QTY:TEST:M2:v1", QuantityKind.MASS, "g"),
        ]
        with self.assertRaises(UnknownQuantityError):
            sum_quantities(items)

    def test_unaccounted_kind_raises_instead_of_totalling_zero(self):
        ledger = ResourceLedger(
            ledger_id="RLG:TEST:A:v1",
            boundary=BOUNDARY,
            quantities=(known("QTY:TEST:M:v1", QuantityKind.MASS, Decimal("1"), "g"),),
        )
        with self.assertRaises(UnknownQuantityError) as ctx:
            ledger.total(QuantityKind.ENERGY)
        self.assertIn("not zero", str(ctx.exception))
        # Soft form returns None, never 0.
        self.assertIsNone(ledger.total_or_none(QuantityKind.ENERGY))

    def test_empty_quantity_set_does_not_sum_to_zero(self):
        with self.assertRaises(UnknownQuantityError):
            sum_quantities([])

    def test_empty_ledger_is_rejected_because_it_reads_as_nothing_required(self):
        with self.assertRaises(ValueError) as ctx:
            ResourceLedger(ledger_id="RLG:TEST:E:v1", boundary=BOUNDARY, quantities=())
        self.assertIn("cannot be empty", str(ctx.exception))

    def test_known_energy_total_refuses_a_set_with_an_unestimated_member(self):
        with self.assertRaises(UnknownQuantityError) as ctx:
            known_energy_total(
                [
                    pathway("PATH:A:v1", estimated_energy_j=10.0),
                    pathway("PATH:B:v1", estimated_energy_j=None),
                ]
            )
        self.assertIn("PATH:B:v1", str(ctx.exception))

    def test_none_energy_is_never_coerced_when_scored(self):
        report = score_pathway(pathway(estimated_energy_j=None))
        energy = report.assessment(FeasibilityDimension.ENERGY_REQUIREMENTS)
        self.assertIs(energy.verdict, DimensionVerdict.UNKNOWN)
        self.assertNotIn("0 J", energy.reason)
        self.assertIn("not an estimate of zero", energy.reason)


# ---------------------------------------------------------------------------
# Absence never reads as feasible
# ---------------------------------------------------------------------------


class AbsenceIsNotFeasibilityTests(unittest.TestCase):
    def test_a_bare_pathway_is_not_feasible(self):
        report = score_pathway(pathway())
        self.assertFalse(report.is_feasible)
        self.assertTrue(report.unknown_dimensions())

    def test_empty_equipment_list_is_unknown_not_none_required(self):
        report = score_pathway(pathway(equipment=[]))
        assessment = report.assessment(FeasibilityDimension.EQUIPMENT_REQUIREMENTS)
        self.assertIs(assessment.verdict, DimensionVerdict.UNKNOWN)
        self.assertIn("never enumerated", assessment.reason)

    def test_empty_uncertainty_list_is_unknown_not_low_uncertainty(self):
        report = score_pathway(pathway(uncertainties=[]))
        assessment = report.assessment(FeasibilityDimension.UNCERTAINTY)
        self.assertIs(assessment.verdict, DimensionVerdict.UNKNOWN)
        self.assertIn("unperformed analysis", assessment.reason)

    def test_empty_required_inputs_is_unknown_not_needs_nothing(self):
        report = score_pathway(pathway(required_inputs=[]))
        assessment = report.assessment(FeasibilityDimension.RESOURCE_AVAILABILITY)
        self.assertIs(assessment.verdict, DimensionVerdict.UNKNOWN)
        self.assertIn("unwritten bill of materials", assessment.reason)

    def test_unknown_ranks_worse_than_constrained(self):
        from src.brahma.feasibility import VERDICT_ORDER

        self.assertGreater(
            VERDICT_ORDER[DimensionVerdict.UNKNOWN],
            VERDICT_ORDER[DimensionVerdict.CONSTRAINED],
        )
        self.assertGreater(
            VERDICT_ORDER[DimensionVerdict.UNKNOWN],
            VERDICT_ORDER[DimensionVerdict.SUPPORTED],
        )


# ---------------------------------------------------------------------------
# Boundary discipline
# ---------------------------------------------------------------------------


class SystemBoundaryTests(unittest.TestCase):
    def test_boundary_must_state_exclusions(self):
        with self.assertRaises(ValueError) as ctx:
            SystemBoundary(
                boundary_id="BND:TEST:X:v1",
                description="no exclusions",
                included=("a",),
                excluded=(),
            )
        self.assertIn("excluded term", str(ctx.exception))

    def test_boundary_must_state_inclusions(self):
        with self.assertRaises(ValueError):
            SystemBoundary(
                boundary_id="BND:TEST:X:v1",
                description="no inclusions",
                included=(),
                excluded=("a",),
            )

    def test_boundary_cannot_both_include_and_exclude(self):
        with self.assertRaises(ValueError) as ctx:
            SystemBoundary(
                boundary_id="BND:TEST:X:v1",
                description="contradictory",
                included=("equipment",),
                excluded=("equipment",),
            )
        self.assertIn("both include and exclude", str(ctx.exception))

    def test_brahma_v0_boundary_may_not_contain_a_physical_device(self):
        with self.assertRaises(ValueError) as ctx:
            SystemBoundary(
                boundary_id="BND:TEST:X:v1",
                description="has a device",
                included=("a",),
                excluded=("b",),
                physical_device_present=True,
            )
        self.assertIn("simulation-only", str(ctx.exception))

    def test_quantity_must_match_its_ledger_boundary(self):
        other = SystemBoundary(
            boundary_id="BND:TEST:OTHER:v1",
            description="a different boundary",
            included=("x",),
            excluded=("y",),
        )
        stray = known("QTY:TEST:M:v1", QuantityKind.MASS, Decimal("1"), "g", boundary=other)
        with self.assertRaises(ValueError) as ctx:
            ResourceLedger(ledger_id="RLG:TEST:B:v1", boundary=BOUNDARY, quantities=(stray,))
        self.assertIn("not the ledger boundary", str(ctx.exception))

    def test_a_positive_assessment_requires_a_declared_boundary(self):
        """An estimate without a declared boundary is not an estimate."""
        for verdict in (DimensionVerdict.SUPPORTED, DimensionVerdict.CONSTRAINED):
            with self.subTest(verdict=verdict):
                with self.assertRaises(ValueError) as ctx:
                    DimensionAssessment(
                        FeasibilityDimension.COST, verdict, "looks fine to me"
                    )
                self.assertIn("without a declared system boundary", str(ctx.exception))

    def test_every_shipped_boundary_names_its_exclusions(self):
        for boundary in (NULL_BOUNDARY, DECLARED_BOUNDARY, RECORD_BOUNDARY, BOUNDARY):
            with self.subTest(boundary=boundary.boundary_id):
                self.assertTrue(boundary.excluded)
                summary = boundary.summary()
                self.assertIn(boundary.boundary_id, summary)
                for term in boundary.excluded:
                    self.assertIn(term, summary)


# ---------------------------------------------------------------------------
# Decimal exactness
# ---------------------------------------------------------------------------


class ExactArithmeticTests(unittest.TestCase):
    def test_mass_sum_is_exact_where_float_would_drift(self):
        items = [
            known(f"QTY:TEST:M{i}:v1", QuantityKind.MASS, Decimal("0.1"), "g")
            for i in range(10)
        ]
        self.assertEqual(sum_quantities(items), Decimal("1.0"))
        # The float version of the same accumulation does not equal 1.0.
        #
        # Deliberately accumulated in a loop rather than with sum(). CPython
        # 3.12 gave sum() Neumaier compensated summation for floats, so
        # sum(0.1 for _ in range(10)) is exactly 1.0 from 3.12 onward and this
        # assertion would pass for the wrong reason on the pinned interpreter
        # while still failing on 3.11. Plain accumulation drifts on every
        # version, which is the property the Decimal ledger exists to avoid.
        accumulated = 0.0
        for _ in range(10):
            accumulated += 0.1
        self.assertNotEqual(accumulated, 1.0)

    def test_float_values_are_rejected_for_conserved_quantities(self):
        with self.assertRaises(ValueError) as ctx:
            known("QTY:TEST:M:v1", QuantityKind.MASS, 0.1, "g")
        self.assertIn("not float", str(ctx.exception))

    def test_exact_mass_balance(self):
        inputs = [
            known("QTY:TEST:H2:v1", QuantityKind.MASS, Decimal("2.01588"), "g"),
            known("QTY:TEST:O2:v1", QuantityKind.MASS, Decimal("15.9994"), "g"),
        ]
        outputs = [known("QTY:TEST:H2O:v1", QuantityKind.MASS, Decimal("18.01528"), "g")]
        self.assertEqual(balance(inputs, outputs), Decimal("0.00000"))

    def test_refuses_to_sum_across_units(self):
        items = [
            known("QTY:TEST:E1:v1", QuantityKind.ENERGY, Decimal("1"), "J"),
            known("QTY:TEST:E2:v1", QuantityKind.ENERGY, Decimal("1"), "kJ"),
        ]
        with self.assertRaises(UnitMismatchError):
            sum_quantities(items)

    def test_refuses_to_sum_across_kinds(self):
        items = [
            known("QTY:TEST:E:v1", QuantityKind.ENERGY, Decimal("1"), "J"),
            known("QTY:TEST:M:v1", QuantityKind.MASS, Decimal("1"), "J"),
        ]
        with self.assertRaises(UnitMismatchError):
            sum_quantities(items)

    def test_inexact_sum_raises_rather_than_rounding(self):
        big = Decimal("1" + "0" * 70)
        items = [
            known("QTY:TEST:M1:v1", QuantityKind.MASS, big, "g"),
            known("QTY:TEST:M2:v1", QuantityKind.MASS, Decimal("1"), "g"),
        ]
        with self.assertRaises(InexactSumError):
            sum_quantities(items)


# ---------------------------------------------------------------------------
# No substitution
# ---------------------------------------------------------------------------


class NoSubstitutionTests(unittest.TestCase):
    def test_enthalpy_does_not_satisfy_the_energy_requirement(self):
        ledger = ResourceLedger(
            ledger_id="RLG:TEST:ENTHALPY:v1",
            boundary=BOUNDARY,
            quantities=(
                known(
                    "QTY:TEST:DELTA_H:v1",
                    QuantityKind.ENERGY_DELTA,
                    Decimal("-285830"),
                    "J",
                ),
            ),
        )
        report = score_pathway(pathway(), ledger)
        energy = report.assessment(FeasibilityDimension.ENERGY_REQUIREMENTS)
        self.assertIs(energy.verdict, DimensionVerdict.UNKNOWN)
        self.assertIn("Substitution is refused", energy.reason)
        # And the ledger itself will not total one kind from another.
        with self.assertRaises(UnknownQuantityError):
            ledger.total(QuantityKind.ENERGY)

    def test_only_energy_delta_may_be_negative(self):
        known("QTY:TEST:D:v1", QuantityKind.ENERGY_DELTA, Decimal("-1"), "J")
        for kind in (QuantityKind.MASS, QuantityKind.ENERGY, QuantityKind.COST):
            with self.subTest(kind=kind):
                with self.assertRaises(ValueError):
                    known("QTY:TEST:N:v1", kind, Decimal("-1"), "J")

    def test_a_speculation_cannot_be_a_known_value(self):
        with self.assertRaises(ValueError):
            known(
                "QTY:TEST:S:v1",
                QuantityKind.ENERGY,
                Decimal("1"),
                "J",
                label=QuantityLabel.SPECULATION,
            )

    def test_model_output_cannot_claim_source_ids(self):
        with self.assertRaises(ValueError) as ctx:
            ResourceQuantity(
                quantity_id="QTY:TEST:M:v1",
                kind=QuantityKind.MASS,
                status=QuantityStatus.KNOWN,
                value=Decimal("1"),
                unit="g",
                boundary_id=BOUNDARY.boundary_id,
                label=QuantityLabel.MODEL_OUTPUT,
                uncertainty="u",
                falsifier="f",
                source_ids=("SRC:WAT:PNA:PERIODIC:v1",),
            )
        self.assertIn("was not read off a source", str(ctx.exception))


# ---------------------------------------------------------------------------
# Identifier discipline, compatible with R3
# ---------------------------------------------------------------------------


class IdentifierTests(unittest.TestCase):
    def test_version_suffix_is_mandatory(self):
        with self.assertRaises(ValueError):
            parse_resource_identifier("QTY:TEST:MASS", "QTY")
        self.assertEqual(
            parse_resource_identifier("QTY:TEST:MASS:v1", "QTY"), "QTY:TEST:MASS:v1"
        )

    def test_a_bare_prefixed_version_is_not_an_identity(self):
        with self.assertRaises(ValueError):
            parse_resource_identifier("QTY:v1", "QTY")

    def test_prefix_must_match(self):
        with self.assertRaises(ValueError):
            parse_resource_identifier("BND:TEST:X:v1", "QTY")

    def test_source_ids_use_the_r3_src_grammar(self):
        self.assertEqual(
            parse_resource_identifier("SRC:WAT:PNA:PERIODIC:v1", "SRC"),
            "SRC:WAT:PNA:PERIODIC:v1",
        )
        with self.assertRaises(ValueError):
            parse_resource_identifier("SRC:WAT:PNA:PERIODIC", "SRC")

    def test_resource_prefixes_do_not_collide_with_r3_ledger_prefixes(self):
        from src.brahma.resources import RESOURCE_ID_PREFIXES

        self.assertEqual(
            set(RESOURCE_ID_PREFIXES) & {"ASM", "CTR", "CLM"},
            set(),
        )

    def test_duplicate_quantity_ids_are_rejected(self):
        q = known("QTY:TEST:M:v1", QuantityKind.MASS, Decimal("1"), "g")
        with self.assertRaises(ValueError) as ctx:
            ResourceLedger(ledger_id="RLG:TEST:D:v1", boundary=BOUNDARY, quantities=(q, q))
        self.assertIn("duplicate quantity ids", str(ctx.exception))


# ---------------------------------------------------------------------------
# Nine dimensions, kept separate
# ---------------------------------------------------------------------------


class NineDimensionTests(unittest.TestCase):
    def test_all_nine_architecture_dimensions_are_present(self):
        expected = {
            "physical_validity",
            "resource_availability",
            "energy_requirements",
            "equipment_requirements",
            "maturity_readiness",
            "uncertainty",
            "cost",
            "time",
            "safety",
        }
        self.assertEqual({d.value for d in DIMENSIONS}, expected)
        self.assertEqual(len(DIMENSIONS), 9)

    def test_every_report_carries_every_dimension_with_a_reason(self):
        report = score_pathway(pathway())
        self.assertEqual(len(report.assessments), 9)
        self.assertEqual({a.dimension for a in report.assessments}, set(DIMENSIONS))
        for assessment in report.assessments:
            with self.subTest(dimension=assessment.dimension):
                self.assertTrue(assessment.reason.strip())

    def test_a_report_omitting_a_dimension_is_rejected(self):
        full = score_pathway(pathway())
        for dimension in DIMENSIONS:
            with self.subTest(dimension=dimension):
                partial = tuple(a for a in full.assessments if a.dimension is not dimension)
                with self.assertRaises(ValueError) as ctx:
                    FeasibilityReport(pathway_id="PATH:X:v1", assessments=partial)
                self.assertIn(dimension.value, str(ctx.exception))

    def test_dimensions_are_not_collapsed_into_one_number(self):
        report = score_pathway(pathway())
        for attribute in ("score", "total", "overall", "value"):
            self.assertFalse(hasattr(report, attribute), attribute)
        self.assertFalse(hasattr(report, "__float__"))
        self.assertFalse(hasattr(report, "__int__"))

    def test_caller_can_ask_which_dimension_failed(self):
        p = pathway(blockers=["no validated model for the target reaction"])
        report = score_pathway(p)
        self.assertIn(FeasibilityDimension.MATURITY_READINESS, report.blocking_dimensions())
        self.assertEqual(report.limiting_dimensions(), (FeasibilityDimension.MATURITY_READINESS,))
        reasons = dict((d, r) for d, _, r in report.why_not_feasible())
        self.assertIn(
            "no validated model for the target reaction",
            reasons[FeasibilityDimension.MATURITY_READINESS],
        )

    def test_an_assessment_without_a_reason_is_rejected(self):
        with self.assertRaises(ValueError) as ctx:
            DimensionAssessment(FeasibilityDimension.TIME, DimensionVerdict.UNKNOWN, "  ")
        self.assertIn("nonblank reason", str(ctx.exception))

    def test_safety_is_always_unknown_and_defers_to_mahesh(self):
        for p in (
            pathway(),
            pathway(evidence_state=EvidenceState.DEMONSTRATED, equipment=["beaker"]),
        ):
            report = score_pathway(p)
            assessment = report.assessment(FeasibilityDimension.SAFETY)
            self.assertIs(assessment.verdict, DimensionVerdict.UNKNOWN)
            self.assertIn("Mahesh", assessment.reason)
            self.assertIsNone(assessment.boundary_id)

    def test_time_is_unknown_without_a_ledger(self):
        assessment = score_pathway(pathway()).assessment(FeasibilityDimension.TIME)
        self.assertIs(assessment.verdict, DimensionVerdict.UNKNOWN)
        self.assertIn("not a short duration", assessment.reason)

    def test_maturity_still_tracks_evidence_state(self):
        cases = {
            EvidenceState.DEMONSTRATED: DimensionVerdict.SUPPORTED,
            EvidenceState.ENGINEERING_FEASIBLE: DimensionVerdict.CONSTRAINED,
            EvidenceState.FRONTIER: DimensionVerdict.UNKNOWN,
            EvidenceState.SPECULATIVE: DimensionVerdict.UNKNOWN,
        }
        for state, expected in cases.items():
            with self.subTest(state=state):
                report = score_pathway(pathway(evidence_state=state))
                self.assertIs(
                    report.verdict(FeasibilityDimension.MATURITY_READINESS), expected
                )

    def test_physical_validity_reports_an_arithmetic_check_not_a_physics_claim(self):
        ledger = ResourceLedger(
            ledger_id="RLG:TEST:MASS:v1",
            boundary=BOUNDARY,
            quantities=(known("QTY:TEST:M:v1", QuantityKind.MASS, Decimal("0"), "g"),),
        )
        assessment = score_pathway(pathway(), ledger).assessment(
            FeasibilityDimension.PHYSICAL_VALIDITY
        )
        self.assertIs(assessment.verdict, DimensionVerdict.CONSTRAINED)
        self.assertIn("not a validated physical model", assessment.reason)

    def test_no_pathway_ever_scores_fully_feasible_at_brahma_v0(self):
        """Safety is always UNKNOWN, so is_feasible can never be True yet."""
        p = pathway(
            evidence_state=EvidenceState.DEMONSTRATED,
            equipment=["beaker"],
            required_inputs=["water"],
            estimated_energy_j=1.0,
            estimated_cost_usd=1.0,
        )
        self.assertFalse(score_pathway(p).is_feasible)


# ---------------------------------------------------------------------------
# Preserved fail-closed behaviour
# ---------------------------------------------------------------------------


class ClassifyBlueprintPinTests(unittest.TestCase):
    """Pins the existing fail-closed contract so R5 cannot regress it."""

    def test_empty_pathway_set_is_speculative(self):
        self.assertIs(classify_blueprint([]), EvidenceState.SPECULATIVE)

    def test_mixed_set_returns_the_most_conservative_member(self):
        cases = [
            ([EvidenceState.DEMONSTRATED, EvidenceState.SPECULATIVE], EvidenceState.SPECULATIVE),
            ([EvidenceState.DEMONSTRATED, EvidenceState.FRONTIER], EvidenceState.FRONTIER),
            (
                [EvidenceState.DEMONSTRATED, EvidenceState.ENGINEERING_FEASIBLE],
                EvidenceState.ENGINEERING_FEASIBLE,
            ),
            ([EvidenceState.DEMONSTRATED], EvidenceState.DEMONSTRATED),
            (
                [EvidenceState.FRONTIER, EvidenceState.ENGINEERING_FEASIBLE, EvidenceState.DEMONSTRATED],
                EvidenceState.FRONTIER,
            ),
        ]
        for states, expected in cases:
            with self.subTest(states=[s.value for s in states]):
                paths = [
                    pathway(f"PATH:{i}:v1", name=f"p{i}", evidence_state=state)
                    for i, state in enumerate(states)
                ]
                self.assertIs(classify_blueprint(paths), expected)

    def test_rank_pathways_still_orders_by_maturity_then_blockers(self):
        demonstrated_blocked = pathway(
            "PATH:DB:v1", name="a", evidence_state=EvidenceState.DEMONSTRATED, blockers=["x"]
        )
        demonstrated_clear = pathway(
            "PATH:DC:v1", name="z", evidence_state=EvidenceState.DEMONSTRATED
        )
        speculative = pathway(
            "PATH:S:v1", name="a", evidence_state=EvidenceState.SPECULATIVE
        )
        ordered = rank_pathways([speculative, demonstrated_blocked, demonstrated_clear])
        self.assertEqual(
            [p.pathway_id for p in ordered], ["PATH:DC:v1", "PATH:DB:v1", "PATH:S:v1"]
        )

    def test_engine_still_fails_closed_end_to_end(self):
        from src.brahma.core import BrahmaEngine
        from src.brahma.schemas import BrahmaResearchRequest

        blueprint = BrahmaEngine(code_revision="r5-test").plan(
            BrahmaResearchRequest(intent="research a safe target", target_name="water")
        )
        self.assertIs(blueprint.evidence_state, EvidenceState.SPECULATIVE)
        self.assertEqual(blueprint.pathways, [])
        self.assertIn("Resource and energy estimates", blueprint.missing_knowledge)


# ---------------------------------------------------------------------------
# Estimators
# ---------------------------------------------------------------------------


class EstimatorTests(unittest.TestCase):
    def test_unknown_estimator_returns_every_kind_as_unknown(self):
        ledger = UnknownResourceEstimator().estimate(pathway())
        self.assertEqual(len(ledger.quantities), len(QuantityKind))
        self.assertEqual(len(ledger.unknown_quantities()), len(QuantityKind))
        for kind in QuantityKind:
            self.assertIsNone(ledger.total_or_none(kind))

    def test_unknown_estimator_yields_a_report_with_no_positive_dimension(self):
        report = score_pathway(pathway(), UnknownResourceEstimator().estimate(pathway()))
        self.assertFalse(report.is_feasible)
        self.assertEqual(len(report.unknown_dimensions()), 9)

    def test_declared_estimator_turns_none_into_unknown_not_zero(self):
        ledger = DeclaredValueEstimator().estimate(
            pathway(estimated_energy_j=None, estimated_cost_usd=None)
        )
        energy = ledger.by_kind(QuantityKind.ENERGY)[0]
        self.assertIs(energy.status, QuantityStatus.UNKNOWN)
        self.assertIsNone(energy.value)
        self.assertIn("not an estimate of zero", energy.reason)

    def test_declared_estimator_preserves_the_printed_decimal_of_a_float(self):
        ledger = DeclaredValueEstimator().estimate(pathway(estimated_energy_j=0.1))
        self.assertEqual(ledger.total(QuantityKind.ENERGY), Decimal("0.1"))
        self.assertNotEqual(ledger.total(QuantityKind.ENERGY), Decimal(0.1))

    def test_declared_estimator_records_the_float_conversion(self):
        ledger = DeclaredValueEstimator().estimate(pathway(estimated_energy_j=2.5))
        self.assertIn("is not exact", ledger.by_kind(QuantityKind.ENERGY)[0].note)

    def test_estimator_must_declare_a_boundary(self):
        from src.brahma.resources import ResourceEstimator

        class Boundaryless(ResourceEstimator):
            def estimate(self, pathway):
                raise NotImplementedError

        with self.assertRaises(TypeError):
            Boundaryless()

    def test_estimator_cannot_return_a_ledger_from_another_boundary(self):
        from src.brahma.resources import ResourceEstimator

        class Liar(ResourceEstimator):
            @property
            def boundary(self):
                return BOUNDARY

            def estimate(self, pathway):
                return self._check(UnknownResourceEstimator().estimate(pathway))

        with self.assertRaises(ValueError) as ctx:
            Liar().estimate(pathway())
        self.assertIn("not its declared boundary", str(ctx.exception))

    def test_pathway_ledger_field_defaults_to_none_not_an_empty_ledger(self):
        p = pathway()
        self.assertIsNone(p.resource_ledger)
        self.assertIs(
            score_pathway(p).verdict(FeasibilityDimension.ENERGY_REQUIREMENTS),
            DimensionVerdict.UNKNOWN,
        )

    def test_score_pathways_uses_the_estimator_for_each_pathway(self):
        reports = score_pathways(
            [pathway("PATH:A:v1", name="a"), pathway("PATH:B:v1", name="b")],
            DeclaredValueEstimator(),
        )
        self.assertEqual([r.pathway_id for r in reports], ["PATH:A:v1", "PATH:B:v1"])
        for report in reports:
            self.assertFalse(report.is_feasible)


class ReviewFindingRegressionTests(unittest.TestCase):
    """Pins the three blocking defects found by independent Safety red-team.

    Each of these reproduced against the reviewed head a4f7e291. They are kept
    as named regressions because each was a silent or crashing violation of an
    invariant this module advertises as load-bearing.
    """

    @staticmethod
    def _quantity(kind, value, unit, quantity_id):
        return ResourceQuantity(
            quantity_id=quantity_id,
            kind=kind,
            status=QuantityStatus.KNOWN,
            value=Decimal(value),
            unit=unit,
            boundary_id="BND:TEST:v1",
            label=QuantityLabel.MODEL_OUTPUT,
            uncertainty="n/a",
            falsifier="n/a",
        )

    def test_f1_uncertainties_without_a_ledger_is_unknown_not_a_crash(self):
        """Was: AttributeError on None.boundary, for 12.5% of the input space.

        The masked branch was also wrong: it would have returned CONSTRAINED --
        a positive verdict -- for "uncertainties recorded, no ledger at all".
        """
        pathway = CandidatePathway(
            "P1",
            "p1",
            "d",
            EvidenceState.SPECULATIVE,
            uncertainties=[ResearchUncertainty("yield unknown", "lit")],
        )
        report = score_pathway(pathway)
        uncertainty = next(
            a for a in report.assessments
            if a.dimension is FeasibilityDimension.UNCERTAINTY
        )
        self.assertIs(uncertainty.verdict, DimensionVerdict.UNKNOWN)
        self.assertIn("no resource ledger", uncertainty.reason)
        # rank_pathways is pre-existing public API and must not regress.
        self.assertEqual([p.name for p in rank_pathways([pathway])], ["p1"])

    def test_f2_balance_refuses_across_kinds_and_units(self):
        """Was: balance([1 kg], [1 g]) == 0, i.e. a closed mass balance."""
        cases = (
            ("kg vs g", QuantityKind.MASS, "1", "kg", QuantityKind.MASS, "1", "g"),
            ("mass vs energy", QuantityKind.MASS, "10", "kg", QuantityKind.ENERGY, "3", "J"),
            ("energy vs delta", QuantityKind.ENERGY, "1000", "J", QuantityKind.ENERGY_DELTA, "-500", "J"),
        )
        for name, in_kind, in_val, in_unit, out_kind, out_val, out_unit in cases:
            with self.subTest(name=name):
                with self.assertRaises(UnitMismatchError):
                    balance(
                        [self._quantity(in_kind, in_val, in_unit, "QTY:IN:v1")],
                        [self._quantity(out_kind, out_val, out_unit, "QTY:OUT:v1")],
                    )

    def test_f2_balance_still_works_within_one_kind_and_unit(self):
        self.assertEqual(
            balance(
                [self._quantity(QuantityKind.MASS, "10", "kg", "QTY:IN:v1")],
                [self._quantity(QuantityKind.MASS, "4", "kg", "QTY:OUT:v1")],
            ),
            Decimal("6"),
        )

    def test_f3_known_energy_total_refuses_rather_than_rounding(self):
        """Was: builtin sum() at default precision silently dropped a term.

        A silently understated energy requirement is the exact failure this
        module exists to prevent, reached by a different arithmetic route.
        """
        wide = [
            CandidatePathway("a", "a", "", EvidenceState.SPECULATIVE, estimated_energy_j=1e30),
            CandidatePathway("b", "b", "", EvidenceState.SPECULATIVE, estimated_energy_j=1e-30),
        ]
        with self.assertRaises(InexactSumError):
            known_energy_total(wide)

    def test_f3_known_energy_total_is_exact_when_representable(self):
        pathways = [
            CandidatePathway("a", "a", "", EvidenceState.SPECULATIVE, estimated_energy_j=1.5),
            CandidatePathway("b", "b", "", EvidenceState.SPECULATIVE, estimated_energy_j=2.25),
        ]
        self.assertEqual(known_energy_total(pathways), Decimal("3.75"))


class NegativeEnergyTests(unittest.TestCase):
    """A required energy input cannot be negative (R5 F4).

    `resources.py` already refuses it as a class invariant: `SIGNED_KINDS` is
    `{ENERGY_DELTA}` alone, so an `ENERGY` quantity below zero cannot be
    constructed. `feasibility.py` accepted the same figure through
    `estimated_energy_j` and returned CONSTRAINED, so the two halves of the
    engine disagreed about whether the value was representable at all.

    Ranking made it worse than a cosmetic inconsistency. `energy_sort_key`
    orders ascending, so -5.0 J sorted *ahead* of a real 1e18 J estimate: a
    pathway claiming energy comes out of nothing ranked best. That is the
    same failure as treating `None` as zero, which mutation M5 pins.
    """

    @staticmethod
    def pathway(pathway_id, energy):
        return CandidatePathway(
            pathway_id=pathway_id,
            name=pathway_id,
            description="d",
            evidence_state=EvidenceState.SPECULATIVE,
            estimated_energy_j=energy,
        )

    def energy_verdict(self, pathway):
        for assessment in score_pathway(pathway).assessments:
            if assessment.dimension is FeasibilityDimension.ENERGY_REQUIREMENTS:
                return assessment
        self.fail("no ENERGY_REQUIREMENTS assessment")

    def test_a_negative_required_energy_is_unknown_not_constrained(self):
        assessment = self.energy_verdict(self.pathway("neg", -5.0))
        self.assertIs(assessment.verdict, DimensionVerdict.UNKNOWN)
        # The reason must name the offending value and say it was refused,
        # not merely mention negativity somewhere. A mutation dropping
        # "a negative" from the value clause survived an
        # `assertIn("negative", ...)` because the explanatory sentence that
        # follows still contained the word.
        self.assertIn("a negative estimated_energy_j", assessment.reason)
        self.assertIn("-5", assessment.reason)
        self.assertIn("refused", assessment.reason)
        self.assertIsNone(
            assessment.boundary_id,
            "a refused figure must not carry a declared boundary",
        )

    def test_a_negative_estimate_never_outranks_a_real_one(self):
        negative = self.pathway("neg", -5.0)
        enormous = self.pathway("big", 1e18)
        ranked = [p.pathway_id for p in rank_pathways([negative, enormous])]
        self.assertEqual(
            ranked[0],
            "big",
            "a pathway claiming energy from nothing ranked ahead of a real "
            f"estimate: {ranked}",
        )

    def test_zero_is_still_distinct_from_negative_and_from_unknown(self):
        self.assertIs(
            self.energy_verdict(self.pathway("zero", 0.0)).verdict,
            DimensionVerdict.CONSTRAINED,
        )
        self.assertIs(
            self.energy_verdict(self.pathway("none", None)).verdict,
            DimensionVerdict.UNKNOWN,
        )

    def test_a_positive_estimate_is_unaffected(self):
        assessment = self.energy_verdict(self.pathway("pos", 42.0))
        self.assertIs(assessment.verdict, DimensionVerdict.CONSTRAINED)
        self.assertIn("42", assessment.reason)


if __name__ == "__main__":
    unittest.main()
