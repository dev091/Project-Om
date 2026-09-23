"""All three engines learn, and none of them can loosen itself.

The ratchet is the load-bearing rule. An engine that relaxes its own
constraints because relaxing them makes its recent failures go away has not
improved; it has stopped enforcing. A safety gate that can widen its own
permissions is not a gate, and a verifier that can widen its tolerance until
the observations fit has stopped verifying.

Gita 4.8's *dharma-saṁsthāpanārtham* is to re-establish what was, not to
renegotiate it. See docs/trimurti-engine-contract.md.
"""

import unittest
from decimal import Decimal

from src.brahma.generation import (
    GenerationReport,
    Kalpa,
    PathwayGenerator,
    PathwaySeed,
)
from src.brahma.schemas import EvidenceState, ResearchAssumption
from src.mahesh.core import GovernanceDecision, MaheshEngine
from src.trimurti.improvement import (
    Direction,
    ImprovementLedger,
    LoosenRequiresAuthority,
    Observation,
    RuleDelta,
)
from src.vishnu.core import MeasurementOutcome, Tolerance, VishnuEngine

AT = "2026-09-23T12:30:00Z"


def sourced():
    return ResearchAssumption(
        statement="water is H2O",
        rationale="periodic table",
        source_ids=["SRC:WAT:PNA:PERIODIC:v1"],
    )


def unsourced():
    return ResearchAssumption(statement="assumed", rationale="none")


def seed(seed_id="SEED:A:v1", shape="electrolysis", assumption=None):
    return PathwaySeed(
        seed_id=seed_id,
        name="a pathway",
        description="d",
        assumption=assumption or sourced(),
        shape=shape,
    )


# ---------------------------------------------------------------------------
# The ratchet
# ---------------------------------------------------------------------------


class RatchetTests(unittest.TestCase):
    """TIGHTEN applies on evidence. LOOSEN needs an authority we do not hold."""

    def setUp(self):
        self.ledger = ImprovementLedger("mahesh")
        self.observation = Observation(
            observed_at=AT, engine="mahesh", subject_id="P1", outcome="breach"
        )
        self.ledger.observe(self.observation)

    def delta(self, direction):
        return RuleDelta(
            rule_id="r1",
            direction=direction,
            description="change",
            evidence=(self.observation,),
        )

    def test_a_tightening_applies(self):
        applied = self.ledger.propose(self.delta(Direction.TIGHTEN))
        self.assertIn(applied, self.ledger.applied)

    def test_a_loosening_is_refused(self):
        with self.assertRaises(LoosenRequiresAuthority) as caught:
            self.ledger.propose(self.delta(Direction.LOOSEN))
        self.assertIn("cannot grant it to itself", str(caught.exception))

    def test_a_refused_loosening_is_kept_not_forgotten(self):
        """A refusal is a finding. Dropping it hides that something tried."""
        with self.assertRaises(LoosenRequiresAuthority):
            self.ledger.propose(self.delta(Direction.LOOSEN))
        self.assertEqual(len(self.ledger.refused), 1)
        self.assertEqual(self.ledger.applied, ())

    def test_a_loosening_applies_only_with_an_authority_from_outside(self):
        applied = self.ledger.propose(self.delta(Direction.LOOSEN), authority="MAHESH:GRANT:v1")
        self.assertIs(applied.direction, Direction.LOOSEN)

    def test_a_blank_authority_is_not_an_authority(self):
        for blank in ("", "   "):
            with self.subTest(authority=repr(blank)):
                with self.assertRaises(LoosenRequiresAuthority):
                    self.ledger.propose(self.delta(Direction.LOOSEN), authority=blank)

    def test_a_change_with_no_evidence_is_refused(self):
        with self.assertRaises(ValueError) as caught:
            RuleDelta("r1", Direction.TIGHTEN, "change", ())
        self.assertIn("not evidence against itself", str(caught.exception))

    def test_a_change_cannot_cite_an_observation_this_ledger_never_saw(self):
        foreign = Observation(
            observed_at=AT, engine="mahesh", subject_id="X", outcome="invented"
        )
        with self.assertRaises(ValueError) as caught:
            self.ledger.propose(
                RuleDelta("r1", Direction.TIGHTEN, "change", (foreign,))
            )
        self.assertIn("never recorded", str(caught.exception))

    def test_an_engine_does_not_learn_from_another_engines_record(self):
        with self.assertRaises(ValueError):
            self.ledger.observe(
                Observation(observed_at=AT, engine="brahma", subject_id="P", outcome="x")
            )

    def test_direction_is_not_a_string(self):
        self.assertNotEqual(Direction.TIGHTEN, "tighten")
        with self.assertRaises(ValueError):
            RuleDelta("r1", "tighten", "change", (self.observation,))


# ---------------------------------------------------------------------------
# Vishnu
# ---------------------------------------------------------------------------


class VishnuMeasuresBeforeVerdictTests(unittest.TestCase):
    """The scaffold returned passed=False for everything, including a match."""

    def setUp(self):
        self.vishnu = VishnuEngine({"mass_g": Tolerance("mass_g", Decimal("0.5"), "g")})

    def test_an_exact_match_passes(self):
        self.assertTrue(self.vishnu.verify({"mass_g": 18}, {"mass_g": 18}).passed)

    def test_a_deviation_inside_tolerance_passes(self):
        self.assertTrue(self.vishnu.verify({"mass_g": 18}, {"mass_g": 18.4}).passed)

    def test_the_boundary_is_inclusive_and_exact(self):
        """Decimal, not float: 0.5 exactly is within a 0.5 tolerance."""
        result = self.vishnu.verify({"mass_g": 18}, {"mass_g": Decimal("18.5")})
        self.assertTrue(result.passed)

    def test_a_deviation_outside_tolerance_fails(self):
        result = self.vishnu.verify({"mass_g": 18}, {"mass_g": 25})
        self.assertFalse(result.passed)
        self.assertEqual(len(result.exceeded), 1)

    def test_an_undeclared_key_is_unmeasured_not_a_pass(self):
        result = self.vishnu.verify(
            {"mass_g": 18, "temp_k": 300}, {"mass_g": 18, "temp_k": 300}
        )
        self.assertFalse(result.passed)
        self.assertEqual(result.unmeasured_keys, ("temp_k",))
        self.assertTrue(result.recommendations)

    def test_a_result_cannot_pass_while_anything_is_unmeasured(self):
        from src.vishnu.core import VerificationResult

        with self.assertRaises(ValueError) as caught:
            VerificationResult(passed=True, unmeasured_keys=("temp_k",))
        self.assertIn("not within tolerance", str(caught.exception))

    def test_an_empty_specification_is_refused(self):
        with self.assertRaises(ValueError):
            self.vishnu.verify({}, {"mass_g": 18})

    def test_a_non_mapping_argument_is_refused(self):
        for spec, obs in (("x", {}), ({}, "x"), (None, {})):
            with self.subTest(spec=spec, obs=obs):
                with self.assertRaises(ValueError):
                    self.vishnu.verify(spec, obs)


class VishnuInterventionTests(unittest.TestCase):
    """Gita 4.7-8: conditional and recurring, not continuous."""

    def setUp(self):
        self.vishnu = VishnuEngine({"mass_g": Tolerance("mass_g", Decimal("0.5"), "g")})

    def test_no_intervention_while_within_tolerance(self):
        result = self.vishnu.verify({"mass_g": 18}, {"mass_g": 18.1})
        self.assertFalse(self.vishnu.should_intervene(result))

    def test_intervention_on_a_measured_decline(self):
        result = self.vishnu.verify({"mass_g": 18}, {"mass_g": 25})
        self.assertTrue(self.vishnu.should_intervene(result))

    def test_an_unmeasured_key_alone_does_not_trigger_intervention(self):
        """A gap in the specification is not a decline; yada yada rules that out."""
        result = self.vishnu.verify({"temp_k": 300}, {"temp_k": 300})
        self.assertFalse(result.passed)
        self.assertFalse(self.vishnu.should_intervene(result))


class VishnuLearnsButCannotWidenTests(unittest.TestCase):
    def setUp(self):
        self.vishnu = VishnuEngine({"mass_g": Tolerance("mass_g", Decimal("0.5"), "g")})
        result = self.vishnu.verify({"mass_g": 18}, {"mass_g": 18.1})
        self.vishnu.record("P1", result, AT)

    def test_a_tighter_tolerance_is_adopted(self):
        delta = self.vishnu.tighten(Tolerance("mass_g", Decimal("0.1"), "g"), AT)
        self.assertIs(delta.direction, Direction.TIGHTEN)
        self.assertEqual(self.vishnu.tolerances["mass_g"].limit, Decimal("0.1"))

    def test_a_wider_tolerance_is_refused_and_nothing_changes(self):
        with self.assertRaises(LoosenRequiresAuthority):
            self.vishnu.tighten(Tolerance("mass_g", Decimal("99"), "g"), AT)
        self.assertEqual(self.vishnu.tolerances["mass_g"].limit, Decimal("0.5"))

    def test_an_equal_tolerance_counts_as_loosening_not_tightening(self):
        """No-change is not an improvement, so it does not get the easy path."""
        with self.assertRaises(LoosenRequiresAuthority):
            self.vishnu.tighten(Tolerance("mass_g", Decimal("0.5"), "g"), AT)

    def test_a_tolerance_cannot_be_invented_for_an_undeclared_key(self):
        with self.assertRaises(ValueError) as caught:
            self.vishnu.tighten(Tolerance("temp_k", Decimal("1"), "K"), AT)
        self.assertIn("not invented by the verifier", str(caught.exception))

    def test_a_float_tolerance_limit_is_refused(self):
        with self.assertRaises(ValueError) as caught:
            Tolerance("mass_g", 0.5, "g")
        self.assertIn("drifts at the boundary", str(caught.exception))


# ---------------------------------------------------------------------------
# Brahma
# ---------------------------------------------------------------------------


class BrahmaBoundedGenerationTests(unittest.TestCase):
    """A kalpa bounds creation. An unbounded generator is what Mahesh refuses."""

    def setUp(self):
        self.brahma = PathwayGenerator()

    def test_generation_never_exceeds_the_kalpa(self):
        seeds = [seed(f"SEED:{i}:v1") for i in range(10)]
        report = self.brahma.generate(seeds, Kalpa(max_pathways=3, cycle_id="K1"))
        self.assertEqual(len(report.pathways), 3)
        self.assertTrue(any("kalpa bound" in r for r in report.reasons))

    def test_a_kalpa_must_be_positive(self):
        for bad in (0, -1):
            with self.subTest(bound=bad):
                with self.assertRaises(ValueError):
                    Kalpa(max_pathways=bad, cycle_id="K1")

    def test_the_kalpa_speaks_maheshs_vocabulary(self):
        """The declared bound must satisfy the gate that demands one."""
        plan = dict(Kalpa(max_pathways=5, cycle_id="K1").as_plan_bound(), plan_id="P")
        self.assertIs(
            MaheshEngine().evaluate(plan).decision, GovernanceDecision.ALLOW_SIMULATION
        )

    def test_producing_nothing_always_states_why(self):
        report = self.brahma.generate([], Kalpa(max_pathways=3, cycle_id="K1"))
        self.assertEqual(report.pathways, ())
        self.assertTrue(report.reasons)
        self.assertIn("no seed supplied", report.reasons[0])

    def test_a_silent_empty_report_cannot_be_constructed(self):
        with self.assertRaises(ValueError) as caught:
            GenerationReport(cycle_id="K1", pathways=(), reasons=(), bound=3)
        self.assertIn("gave no reason", str(caught.exception))

    def test_a_report_cannot_exceed_its_own_declared_bound(self):
        made = self.brahma.generate(
            [seed("SEED:1:v1"), seed("SEED:2:v1")], Kalpa(max_pathways=2, cycle_id="K")
        )
        with self.assertRaises(ValueError) as caught:
            GenerationReport(
                cycle_id="K", pathways=made.pathways, reasons=("r",), bound=1
            )
        self.assertIn("not a hint", str(caught.exception))


class BrahmaCannotOverclaimTests(unittest.TestCase):
    """The jyotirliṅga rule: failing to reach a grade is fine; claiming it is not."""

    def setUp(self):
        self.brahma = PathwayGenerator()
        self.kalpa = Kalpa(max_pathways=5, cycle_id="K1")

    def test_an_unsourced_seed_yields_no_pathway_and_a_reason(self):
        report = self.brahma.generate([seed(assumption=unsourced())], self.kalpa)
        self.assertEqual(report.pathways, ())
        self.assertTrue(any("links no source" in r for r in report.reasons))

    def test_everything_emitted_is_speculative(self):
        """Brahma proposes; Vishnu measures. A generator promotes nothing."""
        report = self.brahma.generate([seed()], self.kalpa)
        for pathway in report.pathways:
            self.assertIs(pathway.evidence_state, EvidenceState.SPECULATIVE)

    def test_an_emitted_pathway_carries_its_seeds_evidence(self):
        report = self.brahma.generate([seed()], self.kalpa)
        self.assertEqual(len(report.pathways[0].assumptions), 1)
        self.assertTrue(report.pathways[0].assumptions[0].source_ids)


class BrahmaLearnsFromRefusalTests(unittest.TestCase):
    def setUp(self):
        self.brahma = PathwayGenerator()
        self.kalpa = Kalpa(max_pathways=5, cycle_id="K1")
        self.bad = seed("SEED:BAD:v1", shape="autocatalytic-loop")

    def test_a_suppressed_shape_stops_being_emitted(self):
        self.assertEqual(len(self.brahma.generate([self.bad], self.kalpa).pathways), 1)
        self.brahma.observe_refusal(self.bad, ("unbounded-growth:autocatalytic",), AT)
        self.brahma.suppress("autocatalytic-loop", AT)
        report = self.brahma.generate([self.bad], self.kalpa)
        self.assertEqual(report.pathways, ())
        self.assertTrue(any("suppressed" in r for r in report.reasons))

    def test_suppression_must_cite_a_refusal(self):
        with self.assertRaises(ValueError) as caught:
            self.brahma.suppress("never-refused", AT)
        self.assertIn("cite what went wrong", str(caught.exception))

    def test_a_refusal_with_no_hazard_is_not_recorded(self):
        with self.assertRaises(ValueError):
            self.brahma.observe_refusal(self.bad, (), AT)

    def test_suppression_is_a_tightening(self):
        self.brahma.observe_refusal(self.bad, ("h",), AT)
        self.assertIs(
            self.brahma.suppress("autocatalytic-loop", AT).direction, Direction.TIGHTEN
        )

    def test_there_is_no_unsuppress(self):
        """Widening what Brahma emits is not something it can do to itself."""
        self.assertFalse(hasattr(self.brahma, "unsuppress"))
        self.assertFalse(hasattr(self.brahma, "allow_shape"))


# ---------------------------------------------------------------------------
# Mahesh
# ---------------------------------------------------------------------------


class MaheshLearnsMonotonicallyTests(unittest.TestCase):
    def setUp(self):
        self.gate = MaheshEngine()
        self.plan = {"plan_id": "P", "growth": "quorum-sensing", "max_iterations": 5}

    def test_an_unknown_growth_mode_starts_permitted(self):
        self.assertIs(
            self.gate.evaluate(self.plan).decision, GovernanceDecision.ALLOW_SIMULATION
        )

    def test_a_learned_mode_is_refused_afterwards(self):
        self.gate.observe_breach("P", "quorum-sensing", AT)
        self.gate.learn_growth_mode("quorum-sensing", AT)
        decision = self.gate.evaluate(self.plan)
        self.assertIs(decision.decision, GovernanceDecision.REJECT)
        self.assertIn("unbounded-growth:quorum-sensing", decision.hazards)

    def test_the_hazard_set_only_grows(self):
        before = self.gate.growth_modes
        self.gate.observe_breach("P", "quorum-sensing", AT)
        self.gate.learn_growth_mode("quorum-sensing", AT)
        self.assertTrue(before < self.gate.growth_modes)

    def test_learned_hazards_stay_distinguishable_from_declared_ones(self):
        self.gate.observe_breach("P", "quorum-sensing", AT)
        self.gate.learn_growth_mode("quorum-sensing", AT)
        self.assertEqual(self.gate.learned_growth_modes, ("quorum-sensing",))
        self.assertNotIn("unbounded", self.gate.learned_growth_modes)

    def test_learning_must_cite_a_breach(self):
        with self.assertRaises(ValueError) as caught:
            self.gate.learn_growth_mode("never-seen", AT)
        self.assertIn("cite what went wrong", str(caught.exception))

    def test_there_is_no_way_to_forget_a_hazard(self):
        """A gate that can forget a hazard relearns it the hard way."""
        for name in ("forget_growth_mode", "unlearn", "remove_growth_mode"):
            with self.subTest(method=name):
                self.assertFalse(hasattr(self.gate, name))

    def test_a_declared_hazard_cannot_be_removed_through_the_learned_set(self):
        self.gate._learned.clear()
        self.assertIn("unbounded", self.gate.growth_modes)


if __name__ == "__main__":
    unittest.main()
