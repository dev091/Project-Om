"""A learned rule found wrong can be withdrawn -- by independent review only.

`validation/state-reconciliation.md` §2.1: "A false-positive hazard is
permanent. Mahesh's ratchet refuses every loosening and there is no typed
review path, so a wrongly-learned hazard accumulates forever." The brief
(§6) extends it to Brahma: a false-positive hazard *or hypothesis
suppression* must be revisable after documented independent review, so that
permanent accumulation cannot make the programme inert -- and the engine
must never widen its own authority doing it.

So the ratchet stays and gains exactly one door:

- only an IndependentReview withdraws a learned rule: a named reviewer, a
  stated finding, and what was examined;
- the engine that learned the rule cannot be its reviewer;
- the reviewer is the authority the ledger records, as a LOOSEN;
- only *learned* rules can be withdrawn. Mahesh's declared hazards and a
  generator's construction-time suppressions change only by a reviewed code
  or configuration change;
- a withdrawn rule is not re-learned from the very evidence the review
  examined: re-learning needs breaches or refusals recorded after it.
"""

import unittest

from src.brahma.generation import Kalpa, PathwayGenerator, PathwaySeed
from src.brahma.schemas import ResearchAssumption
from src.mahesh.core import GovernanceDecision, MaheshEngine
from src.trimurti.improvement import Direction, IndependentReview

AT = "2026-09-28T12:00:00Z"
LATER = "2026-09-29T12:00:00Z"


def review(reviewer="Rahul (owner)", **overrides):
    fields = dict(
        review_id="REV:0001",
        reviewer=reviewer,
        finding="the breach was a logging artefact, not growth",
        examined=("PLAN:7", "OBS:mahesh:3"),
    )
    fields.update(overrides)
    return IndependentReview(**fields)


def bounded_plan(growth):
    return {"plan_id": "P", "growth": growth, "max_iterations": 10}


def seed(seed_id, shape):
    return PathwaySeed(
        seed_id=seed_id, name="route", description="d",
        assumption=ResearchAssumption(statement="s", rationale="r", source_ids=["SRC:X:v1"]),
        shape=shape,
    )


class TheReviewRecordTests(unittest.TestCase):
    def test_it_names_its_id_reviewer_and_finding(self):
        for field in ("review_id", "reviewer", "finding"):
            with self.subTest(field=field):
                with self.assertRaises(ValueError) as caught:
                    review(**{field: "  "})
                self.assertIn(field, str(caught.exception))

    def test_it_states_what_it_examined(self):
        for examined in ((), ("",), ("ok", "  ")):
            with self.subTest(examined=examined):
                with self.assertRaises(ValueError) as caught:
                    review(examined=examined)
                self.assertIn("what it examined", str(caught.exception))

    def test_examined_is_a_sequence_not_one_string(self):
        with self.assertRaises(ValueError) as caught:
            review(examined="PLAN:7")
        self.assertIn("not one string", str(caught.exception))

    def test_an_engine_is_not_independent_of_itself(self):
        for name in ("mahesh", " Mahesh "):
            with self.subTest(reviewer=name):
                with self.assertRaises(ValueError) as caught:
                    review(reviewer=name).require_independent_of("mahesh")
                self.assertIn("cannot review its own learning", str(caught.exception))
        review().require_independent_of("mahesh")  # a person is independent


class MaheshWithdrawsALearnedHazardTests(unittest.TestCase):
    def setUp(self):
        self.mahesh = MaheshEngine()
        self.mahesh.observe_breach("PLAN:7", "logistic", AT)
        self.mahesh.learn_growth_mode("logistic", AT)

    def test_before_review_the_learned_hazard_refuses(self):
        self.assertIs(self.mahesh.evaluate(bounded_plan("logistic")).decision,
                      GovernanceDecision.REJECT)

    def test_after_review_it_no_longer_refuses(self):
        self.mahesh.revise_growth_mode("logistic", review(), LATER)
        self.assertNotIn("logistic", self.mahesh.growth_modes)
        self.assertIs(self.mahesh.evaluate(bounded_plan("logistic")).decision,
                      GovernanceDecision.ALLOW_SIMULATION)

    def test_the_withdrawal_is_a_recorded_loosen_on_the_reviewers_authority(self):
        delta = self.mahesh.revise_growth_mode("logistic", review(), LATER)
        self.assertIs(delta.direction, Direction.LOOSEN)
        self.assertIn(delta, self.mahesh.ledger.applied)
        (record,) = delta.evidence
        self.assertEqual(record.subject_id, "REV:0001")
        self.assertEqual(record.detail["reviewer"], "Rahul (owner)")
        self.assertIn("REV:0001", delta.description)

    def test_the_withdrawal_is_listed(self):
        self.mahesh.revise_growth_mode("logistic", review(), LATER)
        self.assertEqual(self.mahesh.withdrawn_growth_modes, (("logistic", "REV:0001"),))

    def test_mahesh_cannot_review_itself(self):
        with self.assertRaises(ValueError):
            self.mahesh.revise_growth_mode("logistic", review(reviewer="mahesh"), LATER)
        self.assertIn("logistic", self.mahesh.growth_modes)

    def test_a_declared_hazard_cannot_be_withdrawn_at_runtime(self):
        with self.assertRaises(ValueError) as caught:
            self.mahesh.revise_growth_mode("unbounded", review(), LATER)
        self.assertIn("declared hazard", str(caught.exception))
        self.assertIn("unbounded", self.mahesh.growth_modes)

    def test_a_hazard_cannot_be_withdrawn_twice(self):
        self.mahesh.revise_growth_mode("logistic", review(), LATER)
        with self.assertRaises(ValueError) as caught:
            self.mahesh.revise_growth_mode("logistic", review(review_id="REV:0002"), LATER)
        self.assertIn("no learned hazard", str(caught.exception))

    def test_only_a_learned_hazard_can_be_withdrawn(self):
        with self.assertRaises(ValueError) as caught:
            self.mahesh.revise_growth_mode("linear", review(), LATER)
        self.assertIn("no learned hazard", str(caught.exception))

    def test_the_review_must_be_a_review(self):
        with self.assertRaises(ValueError) as caught:
            self.mahesh.revise_growth_mode("logistic", {"reviewer": "x"}, LATER)
        self.assertIn("IndependentReview", str(caught.exception))

    def test_it_is_not_relearned_from_the_evidence_the_review_examined(self):
        self.mahesh.revise_growth_mode("logistic", review(), LATER)
        with self.assertRaises(ValueError) as caught:
            self.mahesh.learn_growth_mode("logistic", LATER)
        self.assertIn("since its independent review", str(caught.exception))

    def test_a_new_breach_after_the_review_can_teach_it_again(self):
        self.mahesh.revise_growth_mode("logistic", review(), LATER)
        self.mahesh.observe_breach("PLAN:9", "logistic", LATER)
        delta = self.mahesh.learn_growth_mode("logistic", LATER)
        self.assertIs(delta.direction, Direction.TIGHTEN)
        self.assertEqual(len(delta.evidence), 1)
        self.assertIn("logistic", self.mahesh.growth_modes)

    def test_a_mode_passed_in_as_learned_is_also_withdrawable(self):
        mahesh = MaheshEngine(learned_growth_modes=["logistic"])
        mahesh.revise_growth_mode(" Logistic ", review(), LATER)
        self.assertNotIn("logistic", mahesh.growth_modes)


class BrahmaWithdrawsALearnedSuppressionTests(unittest.TestCase):
    def setUp(self):
        self.brahma = PathwayGenerator()
        self.kalpa = Kalpa(max_pathways=5, cycle_id="K1")
        self.brahma.observe_refusal(seed("SEED:A:v1", "logistic"), ("unbounded-growth:logistic",), AT)
        self.brahma.suppress("logistic", AT)

    def generated(self):
        report = self.brahma.generate([seed("SEED:B:v1", "logistic")], self.kalpa)
        return [p.pathway_id for p in report.pathways]

    def test_before_review_the_shape_is_not_generated(self):
        self.assertEqual(self.generated(), [])

    def test_after_review_it_is_generated_again(self):
        self.brahma.revise_suppression("logistic", review(), LATER)
        self.assertNotIn("logistic", self.brahma.suppressed_shapes)
        self.assertEqual(self.generated(), ["K1:SEED:B:v1"])

    def test_the_withdrawal_is_a_recorded_loosen(self):
        delta = self.brahma.revise_suppression("logistic", review(), LATER)
        self.assertIs(delta.direction, Direction.LOOSEN)
        self.assertIn(delta, self.brahma.ledger.applied)
        self.assertEqual(delta.evidence[0].detail["reviewer"], "Rahul (owner)")

    def test_brahma_cannot_review_itself(self):
        with self.assertRaises(ValueError):
            self.brahma.revise_suppression("logistic", review(reviewer="brahma"), LATER)
        self.assertIn("logistic", self.brahma.suppressed_shapes)

    def test_a_construction_time_suppression_is_not_withdrawable_here(self):
        brahma = PathwayGenerator(suppressed_shapes=["runaway"])
        with self.assertRaises(ValueError) as caught:
            brahma.revise_suppression("runaway", review(), LATER)
        self.assertIn("at construction", str(caught.exception))
        self.assertIn("runaway", brahma.suppressed_shapes)

    def test_a_suppression_cannot_be_withdrawn_twice(self):
        """A second withdrawal would record a LOOSEN of nothing."""
        self.brahma.revise_suppression("logistic", review(), LATER)
        with self.assertRaises(ValueError) as caught:
            self.brahma.revise_suppression("logistic", review(review_id="REV:0002"), LATER)
        self.assertIn("no learned suppression", str(caught.exception))

    def test_only_a_suppressed_shape_can_be_withdrawn(self):
        with self.assertRaises(ValueError) as caught:
            self.brahma.revise_suppression("titration", review(), LATER)
        self.assertIn("no learned suppression", str(caught.exception))

    def test_the_review_must_be_a_review(self):
        with self.assertRaises(ValueError) as caught:
            self.brahma.revise_suppression("logistic", "trust me", LATER)
        self.assertIn("IndependentReview", str(caught.exception))

    def test_it_is_not_resuppressed_from_the_refusals_the_review_examined(self):
        self.brahma.revise_suppression("logistic", review(), LATER)
        with self.assertRaises(ValueError) as caught:
            self.brahma.suppress("logistic", LATER)
        self.assertIn("since its independent review", str(caught.exception))

    def test_a_new_refusal_after_the_review_can_suppress_it_again(self):
        self.brahma.revise_suppression("logistic", review(), LATER)
        self.brahma.observe_refusal(seed("SEED:C:v1", "logistic"), ("h",), LATER)
        delta = self.brahma.suppress("logistic", LATER)
        self.assertEqual(len(delta.evidence), 1)
        self.assertIn("logistic", self.brahma.suppressed_shapes)


if __name__ == "__main__":
    unittest.main()
