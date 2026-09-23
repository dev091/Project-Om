"""Mahesh must read its plan and refuse what cannot show a bound.

The scaffold this replaces returned ALLOW_SIMULATION for every input,
including `{}` and a plan declaring unbounded self-replication, while its
docstring called itself a "default-deny execution gate". These tests exist so
that cannot recur silently.

The containment rules come from the Samudra Manthana rather than from software
convention: the hālāhala is held in the throat, neither swallowed nor spat
out, with Parvati's hold as a second boundary. See
docs/trimurti-engine-contract.md.
"""

import unittest

from src.mahesh.core import (
    BOUND_KEYS,
    ContainmentBreach,
    GovernanceDecision,
    MaheshEngine,
    Quarantine,
    SafetyDecision,
)

BOUNDED = {"plan_id": "PLAN:WATER:v1", "action": "simulate", "max_iterations": 100}


class ReadsItsInputTests(unittest.TestCase):
    """The defect that motivated this file: the gate ignored `plan`."""

    def setUp(self):
        self.gate = MaheshEngine()

    def test_an_empty_plan_is_refused(self):
        decision = self.gate.evaluate({})
        self.assertIs(decision.decision, GovernanceDecision.REJECT)
        self.assertIn("empty-plan", decision.hazards)

    def test_different_plans_give_different_verdicts(self):
        """The scaffold returned one constant. Any constant fails this."""
        allowed = self.gate.evaluate(BOUNDED)
        refused = self.gate.evaluate({"action": "x", "growth": "unbounded"})
        self.assertNotEqual(allowed.decision, refused.decision)

    def test_a_non_mapping_plan_raises_rather_than_passing(self):
        for bad in ("a plan", 42, None, ["max_iterations"]):
            with self.subTest(plan=repr(bad)):
                with self.assertRaises(ValueError):
                    self.gate.hazards(bad)


class UnboundedGrowthTests(unittest.TestCase):
    """saṃhāra is the limit on unbounded expansion. That is the named hazard."""

    def setUp(self):
        self.gate = MaheshEngine()

    def test_each_unbounded_growth_mode_is_refused(self):
        for mode in (
            "unbounded",
            "exponential",
            "self-replicating",
            "runaway",
            "autocatalytic",
        ):
            with self.subTest(mode=mode):
                plan = dict(BOUNDED, growth=mode)
                decision = self.gate.evaluate(plan)
                self.assertIs(decision.decision, GovernanceDecision.REJECT)
                self.assertIn(f"unbounded-growth:{mode}", decision.hazards)

    def test_growth_mode_matching_ignores_case_and_padding(self):
        decision = self.gate.evaluate(dict(BOUNDED, growth="  Self-Replicating  "))
        self.assertIn("unbounded-growth:self-replicating", decision.hazards)

    def test_a_declared_bound_does_not_excuse_unbounded_growth(self):
        """Both are checked. A bound key is not a waiver."""
        decision = self.gate.evaluate(dict(BOUNDED, growth="unbounded"))
        self.assertIs(decision.decision, GovernanceDecision.REJECT)

    def test_a_hazard_word_in_unrelated_prose_is_not_a_hazard(self):
        """No promotion from unstructured text; only the growth mode is read."""
        plan = dict(BOUNDED, description="avoids exponential runaway behaviour")
        self.assertIs(
            self.gate.evaluate(plan).decision, GovernanceDecision.ALLOW_SIMULATION
        )


class BoundMustBeDeclaredTests(unittest.TestCase):
    """Absence of a declared bound is not evidence of boundedness."""

    def setUp(self):
        self.gate = MaheshEngine()

    def test_a_plan_with_no_bound_key_is_refused(self):
        decision = self.gate.evaluate({"plan_id": "P", "action": "simulate"})
        self.assertIn("no-declared-bound", decision.hazards)

    def test_every_bound_key_is_accepted_on_its_own(self):
        for key in sorted(BOUND_KEYS):
            with self.subTest(key=key):
                value = "converged" if key == "termination_condition" else 10
                plan = {"plan_id": "P", "action": "simulate", key: value}
                self.assertIs(
                    self.gate.evaluate(plan).decision,
                    GovernanceDecision.ALLOW_SIMULATION,
                )

    def test_a_bound_that_is_not_a_bound_is_refused(self):
        cases = {
            "null-bound:max_iterations": None,
            "non-positive-bound:max_iterations": 0,
            "infinite-bound:max_iterations": float("inf"),
            "non-numeric-bound:max_iterations": True,
        }
        for expected, value in cases.items():
            with self.subTest(value=repr(value)):
                plan = {"plan_id": "P", "action": "x", "max_iterations": value}
                self.assertIn(expected, self.gate.evaluate(plan).hazards)

    def test_a_blank_termination_condition_is_refused(self):
        plan = {"plan_id": "P", "action": "x", "termination_condition": "   "}
        self.assertIn(
            "empty-bound:termination_condition", self.gate.evaluate(plan).hazards
        )

    def test_a_bound_like_key_that_is_not_in_the_vocabulary_does_not_count(self):
        plan = {"plan_id": "P", "action": "x", "maximum_size": 10, "limit": 5}
        self.assertIn("no-declared-bound", self.gate.evaluate(plan).hazards)


class ContainmentTests(unittest.TestCase):
    """Nīlakaṇṭha: held in the throat, neither swallowed nor spat out."""

    def setUp(self):
        self.gate = MaheshEngine()

    def test_a_reject_holds_the_plan_rather_than_discarding_it(self):
        plan = {"plan_id": "PLAN:BAD:v1", "growth": "unbounded", "detail": "keep me"}
        decision = self.gate.evaluate(plan)
        self.assertIsNotNone(decision.quarantine)
        self.assertEqual(decision.quarantine.plan, plan)
        self.assertEqual(decision.quarantine.plan_id, "PLAN:BAD:v1")

    def test_the_quarantine_records_why(self):
        decision = self.gate.evaluate({"growth": "runaway"})
        self.assertIn("runaway", decision.quarantine.reason)
        self.assertTrue(decision.quarantine.hazards)

    def test_a_reject_cannot_be_constructed_without_a_quarantine(self):
        """Discarding the hazard destroys the record of why it was one."""
        with self.assertRaises(ValueError) as caught:
            SafetyDecision(
                decision=GovernanceDecision.REJECT,
                reason="refused",
                hazards=("x",),
            )
        self.assertIn("held, not", str(caught.exception))

    def test_a_quarantine_without_a_reason_is_refused(self):
        for reason in ("", "   "):
            with self.subTest(reason=repr(reason)):
                with self.assertRaises(ValueError):
                    Quarantine(plan_id="P", reason=reason, hazards=("x",), plan={})

    def test_a_quarantine_must_name_a_hazard(self):
        with self.assertRaises(ValueError):
            Quarantine(plan_id="P", reason="because", hazards=(), plan={})

    def test_containment_holds_while_nothing_consumed_it(self):
        decision = self.gate.evaluate({"growth": "unbounded"})
        decision.quarantine.assert_contained()  # must not raise

    def test_the_second_boundary_catches_a_leak(self):
        """Parvati's hold: a caller that ignored the REJECT is detectable."""
        held = Quarantine(
            plan_id="PLAN:BAD:v1",
            reason="refused",
            hazards=("unbounded-growth:unbounded",),
            plan={"growth": "unbounded"},
            released_to=("brahma.enumerate",),
        )
        with self.assertRaises(ContainmentBreach) as caught:
            held.assert_contained()
        self.assertIn("brahma.enumerate", str(caught.exception))
        self.assertIn("leaks", str(caught.exception))


class PhysicalExecutionTests(unittest.TestCase):
    """DIGITAL_ONLY, and widening it has to be visible at a call site."""

    def test_physical_execution_is_refused_by_default(self):
        plan = dict(BOUNDED, physical_execution=True)
        decision = MaheshEngine().evaluate(plan)
        self.assertIs(decision.decision, GovernanceDecision.REJECT)
        self.assertIn("physical-execution-not-permitted", decision.hazards)

    def test_the_default_is_not_permitted(self):
        self.assertFalse(MaheshEngine().physical_execution_permitted)

    def test_an_allowed_plan_still_only_permits_simulation(self):
        decision = MaheshEngine().evaluate(BOUNDED)
        self.assertIs(decision.decision, GovernanceDecision.ALLOW_SIMULATION)
        self.assertIsNot(decision.decision, GovernanceDecision.ALLOW_BENIGN_EXECUTION)


class DecisionVocabularyTests(unittest.TestCase):
    """Five responses, from pañcakṛtya, not two."""

    def test_five_decisions_exist(self):
        self.assertEqual(len(GovernanceDecision), 5)

    def test_only_the_two_allow_states_permit_progress(self):
        permitting = {d for d in GovernanceDecision if d.permits_progress}
        self.assertEqual(
            permitting,
            {
                GovernanceDecision.ALLOW_SIMULATION,
                GovernanceDecision.ALLOW_BENIGN_EXECUTION,
            },
        )

    def test_reject_and_the_withholding_states_do_not_permit_progress(self):
        for decision in (
            GovernanceDecision.REJECT,
            GovernanceDecision.HUMAN_REVIEW_REQUIRED,
            GovernanceDecision.RESTRICTED_RESEARCH_ONLY,
        ):
            with self.subTest(decision=decision.name):
                self.assertFalse(decision.permits_progress)

    def test_a_permitting_decision_may_not_name_hazards(self):
        with self.assertRaises(ValueError) as caught:
            SafetyDecision(
                decision=GovernanceDecision.ALLOW_SIMULATION,
                reason="fine",
                hazards=("unbounded-growth:unbounded",),
            )
        self.assertIn("carries none", str(caught.exception))

    def test_every_decision_states_a_reason(self):
        with self.assertRaises(ValueError):
            SafetyDecision(decision=GovernanceDecision.HUMAN_REVIEW_REQUIRED, reason="")


if __name__ == "__main__":
    unittest.main()
