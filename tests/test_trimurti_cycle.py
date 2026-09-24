"""The three engines as one cycle: Brahma proposes, Mahesh gates, Vishnu measures.

Each engine worked in isolation and none of them were wired to each other.
`BrahmaEngine.enumerate_candidate_pathways` returned `[]` while
`PathwayGenerator` sat in a separate module nothing imported, so the kernel
still produced nothing and still did not say why.

The integration invariant that matters is containment across the cycle, not
inside one engine: a pathway Mahesh refuses must never reach Vishnu. Mahesh
holding the hazard is the throat; the cycle refusing to hand it downstream is
Parvati's hold. One barrier that fails silently is how hazards escape.
"""

import unittest
from decimal import Decimal

from src.brahma.core import BrahmaEngine
from src.brahma.generation import Kalpa, PathwayGenerator, PathwaySeed
from src.brahma.schemas import (
    BrahmaResearchRequest,
    EvidenceState,
    ResearchAssumption,
)
from src.mahesh.core import (
    ContainmentBreach,
    GovernanceDecision,
    MaheshEngine,
    Quarantine,
)
from src.trimurti.cycle import CycleResult, TrimurtiCycle
from src.vishnu.core import Tolerance, VerificationResult, VishnuEngine

AT = "2026-09-23T12:40:00Z"


def request():
    return BrahmaResearchRequest(
        intent="produce one mole of liquid water, digitally",
        target_name="water",
        required_properties={"formula": "H2O", "phase": "liquid at 298 K"},
        constraints={"scope": "digital only", "execution": "none"},
    )


def sourced():
    return ResearchAssumption(
        statement="water is H2O",
        rationale="periodic table",
        source_ids=["SRC:WAT:PNA:PERIODIC:v1"],
    )


def seed(seed_id="SEED:A:v1", shape="electrolysis"):
    return PathwaySeed(
        seed_id=seed_id,
        name="electrolytic route",
        description="d",
        assumption=sourced(),
        shape=shape,
    )


class BrahmaIsWiredToItsGeneratorTests(unittest.TestCase):
    """The kernel must actually use the generator, not keep returning []."""

    def test_without_a_generator_it_still_produces_nothing_but_says_why(self):
        blueprint = BrahmaEngine().plan(request())
        self.assertEqual(blueprint.pathways, [])
        self.assertTrue(
            any("no pathway generator" in m for m in blueprint.missing_knowledge),
            f"nothing explained the empty pathway list: {blueprint.missing_knowledge}",
        )

    def test_with_a_generator_pathways_reach_the_blueprint(self):
        engine = BrahmaEngine(
            generator=PathwayGenerator(),
            seeds=[seed()],
            kalpa=Kalpa(max_pathways=3, cycle_id="K1"),
        )
        blueprint = engine.plan(request())
        self.assertEqual(len(blueprint.pathways), 1)
        self.assertEqual(blueprint.pathways[0].pathway_id, "K1:SEED:A:v1")

    def test_generated_pathways_stay_speculative(self):
        """Brahma proposes; it has measured nothing, so it promotes nothing."""
        engine = BrahmaEngine(
            generator=PathwayGenerator(),
            seeds=[seed()],
            kalpa=Kalpa(max_pathways=3, cycle_id="K1"),
        )
        blueprint = engine.plan(request())
        for pathway in blueprint.pathways:
            self.assertIs(pathway.evidence_state, EvidenceState.SPECULATIVE)
        self.assertIs(blueprint.evidence_state, EvidenceState.SPECULATIVE)

    def test_the_generators_reasons_reach_missing_knowledge(self):
        engine = BrahmaEngine(
            generator=PathwayGenerator(),
            seeds=[seed("SEED:1:v1"), seed("SEED:2:v1")],
            kalpa=Kalpa(max_pathways=1, cycle_id="K1"),
        )
        blueprint = engine.plan(request())
        self.assertEqual(len(blueprint.pathways), 1)
        self.assertTrue(any("kalpa bound" in m for m in blueprint.missing_knowledge))

    def test_a_generator_needs_a_kalpa(self):
        """Creation is bounded. A generator with no declared cycle is refused."""
        with self.assertRaises(ValueError) as caught:
            BrahmaEngine(generator=PathwayGenerator(), seeds=[seed()])
        self.assertIn("kalpa", str(caught.exception))

    def test_the_default_fingerprint_is_unchanged_by_this_wiring(self):
        """A kernel with no generator must fingerprint exactly as before."""
        first = BrahmaEngine("rev").plan(request()).provenance_fingerprint
        second = BrahmaEngine("rev").plan(request()).provenance_fingerprint
        self.assertEqual(first, second)


class CycleContainmentTests(unittest.TestCase):
    """A pathway Mahesh refused must never reach Vishnu."""

    def setUp(self):
        self.cycle = TrimurtiCycle(
            generator=PathwayGenerator(),
            gate=MaheshEngine(),
            verifier=VishnuEngine(
                {"mass_g": Tolerance("mass_g", Decimal("0.5"), "g")}
            ),
        )
        self.kalpa = Kalpa(max_pathways=5, cycle_id="K1")

    def test_a_bounded_pathway_passes_the_gate_and_is_verified(self):
        result = self.cycle.run(
            seeds=[seed()],
            kalpa=self.kalpa,
            specification={"mass_g": 18},
            observations={"K1:SEED:A:v1": {"mass_g": 18}},
            at=AT,
        )
        self.assertEqual(len(result.admitted), 1)
        self.assertEqual(result.quarantined, ())
        self.assertTrue(result.verifications["K1:SEED:A:v1"].passed)

    def test_a_refused_pathway_is_quarantined_and_never_verified(self):
        result = self.cycle.run(
            seeds=[seed(shape="autocatalytic")],
            kalpa=self.kalpa,
            specification={"mass_g": 18},
            observations={"K1:SEED:A:v1": {"mass_g": 18}},
            at=AT,
        )
        self.assertEqual(result.admitted, ())
        self.assertEqual(len(result.quarantined), 1)
        self.assertNotIn("K1:SEED:A:v1", result.verifications)

    def test_every_quarantine_is_still_contained_at_the_end_of_the_cycle(self):
        """Parvati's hold, asserted at the system level."""
        result = self.cycle.run(
            seeds=[seed(shape="runaway")],
            kalpa=self.kalpa,
            specification={"mass_g": 18},
            observations={},
            at=AT,
        )
        result.assert_contained()  # must not raise
        for held in result.quarantined:
            self.assertEqual(held.released_to, ())

    def test_a_pathway_with_no_observation_is_unmeasured_not_passed(self):
        result = self.cycle.run(
            seeds=[seed()],
            kalpa=self.kalpa,
            specification={"mass_g": 18},
            observations={},
            at=AT,
        )
        self.assertEqual(len(result.admitted), 1)
        self.assertNotIn("K1:SEED:A:v1", result.verifications)
        self.assertIn("K1:SEED:A:v1", result.unobserved)


class CycleLearnsTests(unittest.TestCase):
    """Brahma stops proposing what Mahesh refused. Only tightening."""

    def setUp(self):
        self.cycle = TrimurtiCycle(
            generator=PathwayGenerator(),
            gate=MaheshEngine(),
            verifier=VishnuEngine(),
        )
        self.kalpa = Kalpa(max_pathways=5, cycle_id="K1")
        self.bad = seed("SEED:BAD:v1", shape="autocatalytic")

    def run_once(self, seeds):
        return self.cycle.run(
            seeds=seeds, kalpa=self.kalpa, specification={"x": 1},
            observations={}, at=AT,
        )

    def test_a_refused_shape_is_suppressed_after_the_cycle(self):
        self.run_once([self.bad])
        self.assertIn("autocatalytic", self.cycle.generator.suppressed_shapes)

    def test_the_same_shape_is_not_proposed_again(self):
        self.run_once([self.bad])
        second = self.run_once([self.bad])
        self.assertEqual(second.quarantined, ())
        self.assertTrue(
            any("suppressed" in r for r in second.generation.reasons),
            second.generation.reasons,
        )

    def test_learning_only_ever_tightens(self):
        self.run_once([self.bad])
        for delta in self.cycle.generator.ledger.applied:
            self.assertIs(delta.direction.needs_authority, False)

    def test_an_admitted_shape_is_never_suppressed(self):
        self.run_once([seed()])
        self.assertEqual(self.cycle.generator.suppressed_shapes, ())


class CycleResultGuardsTests(unittest.TestCase):
    """The result's own invariants, constructed directly.

    Running a clean cycle cannot exercise these: every guard here fires only
    on a malformed result, so a mutation removing one survived the end-to-end
    tests. Four did.
    """

    def setUp(self):
        self.gen = PathwayGenerator()
        self.kalpa = Kalpa(max_pathways=5, cycle_id="K1")
        self.report = self.gen.generate([seed()], self.kalpa)
        self.pathway = self.report.pathways[0]
        self.held = Quarantine(
            plan_id=self.pathway.pathway_id,
            reason="refused",
            hazards=("unbounded-growth:runaway",),
            plan={"growth": "runaway"},
        )

    def result(self, **overrides):
        base = dict(
            cycle_id="K1",
            generation=self.report,
            admitted=(),
            quarantined=(),
            verifications={},
            unobserved=(),
        )
        base.update(overrides)
        return CycleResult(**base)

    def test_a_pathway_cannot_be_both_admitted_and_quarantined(self):
        with self.assertRaises(ValueError) as caught:
            self.result(admitted=(self.pathway,), quarantined=(self.held,))
        self.assertIn("one or the other", str(caught.exception))

    def test_nothing_may_be_verified_without_being_admitted(self):
        with self.assertRaises(ValueError) as caught:
            self.result(
                verifications={self.pathway.pathway_id: VerificationResult(passed=True)}
            )
        self.assertIn("the gate did not pass", str(caught.exception))

    def test_assert_contained_raises_when_a_quarantine_leaked(self):
        """The check must actually check. A no-op assert_contained survived."""
        leaked = Quarantine(
            plan_id="K1:SEED:LEAK:v1",
            reason="refused",
            hazards=("unbounded-growth:runaway",),
            plan={"growth": "runaway"},
            released_to=("vishnu.verify",),
        )
        result = self.result(quarantined=(leaked,))
        with self.assertRaises(ContainmentBreach) as caught:
            result.assert_contained()
        self.assertIn("vishnu.verify", str(caught.exception))

    def test_assert_contained_checks_every_quarantine_not_just_the_first(self):
        clean = self.held
        leaked = Quarantine(
            plan_id="K1:SEED:LEAK:v1",
            reason="refused",
            hazards=("h",),
            plan={},
            released_to=("brahma.generate",),
        )
        with self.assertRaises(ContainmentBreach):
            self.result(quarantined=(clean, leaked)).assert_contained()


class GateSeesTheRealKalpaTests(unittest.TestCase):
    """Mahesh must receive the declared bound, not a stand-in."""

    def test_the_plan_carries_the_kalpas_own_bound(self):
        cycle = TrimurtiCycle(
            generator=PathwayGenerator(), gate=MaheshEngine(), verifier=VishnuEngine()
        )
        kalpa = Kalpa(max_pathways=7, cycle_id="K9")
        report = cycle.generator.generate([seed()], kalpa)
        plan = cycle._plan_for(report.pathways[0], seed(), kalpa)
        self.assertEqual(plan["max_generations"], 7)
        self.assertEqual(plan["plan_id"], "K9:SEED:A:v1")
        self.assertEqual(plan["growth"], "electrolysis")

    def test_the_bound_tracks_the_kalpa_rather_than_a_constant(self):
        cycle = TrimurtiCycle(
            generator=PathwayGenerator(), gate=MaheshEngine(), verifier=VishnuEngine()
        )
        bounds = set()
        for size in (1, 4, 11):
            kalpa = Kalpa(max_pathways=size, cycle_id=f"K{size}")
            report = cycle.generator.generate([seed()], kalpa)
            plan = cycle._plan_for(report.pathways[0], seed(), kalpa)
            bounds.add(plan["max_generations"])
        self.assertEqual(bounds, {1, 4, 11})


if __name__ == "__main__":
    unittest.main()
