"""A review panel's escape rate: computed, or honestly refused.

`QuorumPolicy.min_agents = 3` is a number with nothing behind it. Below a
single-checker accuracy of 0.5 more checkers make a panel worse, so without a
measured rate even the *sign* of that 3 is unknown. These tests pin that the
engine says so rather than letting a structural pass read as a sufficiency
claim.
"""

import importlib.util
import sys
import unittest
from pathlib import Path

from src.council.calibration import CalibrationPoint, calibration_report
from src.council.executor import AgentResult
from src.council.panel import (
    MeasuredRate,
    PanelAssessment,
    Sufficiency,
    Zone,
    assess_panel,
    escape_rate,
    wilson_bounds,
)
from src.council.quorum import evaluate_quorum


def reviewer(failures=9, trials=200):
    return MeasuredRate(failures, trials, "reviewer false-approve")


def pairwise(failures=1, trials=200):
    return MeasuredRate(failures, trials, "pairwise error correlation")


class UnmeasuredIsNotAPassTests(unittest.TestCase):
    """The current true state of this project's Council."""

    def test_nothing_measured_gives_unmeasured(self):
        self.assertIs(assess_panel(3, 0.05).sufficiency, Sufficiency.UNMEASURED)

    def test_unmeasured_does_not_permit_a_claim(self):
        self.assertFalse(assess_panel(3, 0.05).sufficiency.permits_claim)

    def test_half_measured_is_still_unmeasured(self):
        for kwargs in ({"false_approve": reviewer()}, {"correlation": pairwise()}):
            with self.subTest(**kwargs):
                self.assertIs(
                    assess_panel(3, 0.05, **kwargs).sufficiency,
                    Sufficiency.UNMEASURED,
                )

    def test_the_refusal_names_both_missing_rates(self):
        detail = assess_panel(3, 0.05).detail
        self.assertIn("false-approve rate", detail)
        self.assertIn("error correlation", detail)
        self.assertIn("including its sign", detail)

    def test_an_unmeasured_panel_carries_no_escape_rate(self):
        """A number here reads as a measurement two pages later."""
        self.assertIsNone(assess_panel(3, 0.05).escape_rate)
        with self.assertRaises(ValueError) as caught:
            PanelAssessment(
                checkers=3, target=0.05, sufficiency=Sufficiency.UNMEASURED,
                detail="x", escape_rate=0.01,
            )
        self.assertIn("cannot carry an escape rate", str(caught.exception))

    def test_sufficient_must_carry_the_rate_it_asserts(self):
        with self.assertRaises(ValueError) as caught:
            PanelAssessment(
                checkers=3, target=0.05, sufficiency=Sufficiency.SUFFICIENT,
                detail="x",
            )
        self.assertIn("must carry it", str(caught.exception))

    def test_a_verdict_without_a_reason_is_refused(self):
        with self.assertRaises(ValueError):
            PanelAssessment(
                checkers=3, target=0.05, sufficiency=Sufficiency.UNMEASURED,
                detail="   ",
            )


class ClaimsUseTheUpperBoundTests(unittest.TestCase):
    """A claim that survives only the flattering end of its interval is not one."""

    def test_the_assessment_uses_the_bound_not_the_point_estimate(self):
        rate = reviewer(failures=9, trials=200)
        self.assertGreater(rate.upper, rate.point)
        assessment = assess_panel(1, 0.06, rate, pairwise(0, 200))
        # At the point estimate 4.5% this would pass a 6% target; at the
        # upper bound it does not.
        self.assertLess(rate.point, 0.06)
        self.assertGreater(rate.upper, 0.06)
        self.assertIs(assessment.sufficiency, Sufficiency.INSUFFICIENT)

    def test_zero_observed_failures_still_bounds_above_zero(self):
        rate = MeasuredRate(0, 10, "clean run")
        self.assertEqual(rate.point, 0.0)
        self.assertAlmostEqual(rate.upper, 0.2775, places=4)

    def test_the_interval_contains_its_own_point_estimate_at_the_ends(self):
        """Exact equality, at a sample size where the residue is real.

        `places=15` is not strict enough here: the residue is ~7e-18, so an
        almost-equal check passes on a bound that is above the observed 0%.
        It is also absent at some n and present at others, so the sizes are
        pinned rather than picked.
        """
        for trials in (10, 30, 200, 457):
            with self.subTest(trials=trials):
                self.assertEqual(MeasuredRate(0, trials, "clean").lower, 0.0)
                self.assertEqual(
                    MeasuredRate(trials, trials, "all bad").upper, 1.0
                )

    def test_the_correlation_bound_is_used_and_not_its_point_estimate(self):
        """Pins rho separately from q: a clean correlation run still costs.

        With correlation observed 0/200 the point estimate is exactly zero,
        so at the point estimate there is no floor at all and this target is
        comfortably reachable. Its upper bound is 1.88%, which puts a floor
        of 0.16% under the panel and the 0.1% target below it.
        """
        clean = pairwise(0, 200)
        self.assertEqual(clean.point, 0.0)
        self.assertGreater(clean.upper, 0.018)

        at_point = escape_rate(reviewer().upper, 3, clean.point)
        self.assertEqual(clean.point * reviewer().upper, 0.0)  # no floor at all
        self.assertLess(at_point, 0.001)  # would read as reachable

        assessment = assess_panel(3, 0.001, reviewer(), clean)
        self.assertIs(assessment.sufficiency, Sufficiency.BELOW_FLOOR)
        self.assertGreater(assessment.floor, 0.001)

    def test_a_rate_names_what_was_measured(self):
        with self.assertRaises(ValueError) as caught:
            MeasuredRate(1, 20, "  ")
        self.assertIn("cannot be attributed", str(caught.exception))

    def test_impossible_counts_are_refused_by_message(self):
        cases = (
            ((5, 3), "is not between 0 and trials"),
            ((-1, 10), "is not between 0 and trials"),
            ((0, 0), "trials must be positive"),
        )
        for (failures, trials), expected in cases:
            with self.subTest(failures=failures, trials=trials):
                with self.assertRaises(ValueError) as caught:
                    MeasuredRate(failures, trials, "x")
                self.assertIn(expected, str(caught.exception))

    def test_a_flag_is_not_a_count(self):
        with self.assertRaises(ValueError) as caught:
            wilson_bounds(True, 10)
        self.assertIn("not flags", str(caught.exception))


class CorrelationSetsAFloorTests(unittest.TestCase):
    def test_independent_checkers_reduce_to_the_product(self):
        for k in (1, 3, 5):
            with self.subTest(k=k):
                self.assertAlmostEqual(escape_rate(0.45, k, 0.0), 0.45**k, places=12)

    def test_total_correlation_makes_extra_checkers_worthless(self):
        for k in (1, 3, 50):
            with self.subTest(k=k):
                self.assertAlmostEqual(escape_rate(0.45, k, 1.0), 0.45, places=12)

    def test_a_target_below_the_floor_is_named_as_such(self):
        assessment = assess_panel(3, 0.05, reviewer(9, 20), pairwise(8, 20))
        self.assertIs(assessment.sufficiency, Sufficiency.BELOW_FLOOR)
        self.assertGreater(assessment.floor, 0.05)
        self.assertIn("no number of checkers", assessment.detail)

    def test_below_the_floor_no_panel_size_is_proposed(self):
        assessment = assess_panel(3, 0.05, reviewer(9, 20), pairwise(8, 20))
        self.assertIsNone(assessment.required_checkers)

    def test_a_reachable_target_is_reached(self):
        assessment = assess_panel(3, 0.05, reviewer(), pairwise())
        self.assertIs(assessment.sufficiency, Sufficiency.SUFFICIENT)
        self.assertLess(assessment.escape_rate, 0.05)

    def test_a_small_panel_is_told_how_many_it_needs(self):
        assessment = assess_panel(1, 0.02, reviewer(), pairwise())
        self.assertIs(assessment.sufficiency, Sufficiency.INSUFFICIENT)
        self.assertGreater(assessment.required_checkers, 1)
        self.assertLess(
            escape_rate(reviewer().upper, assessment.required_checkers,
                        pairwise().upper),
            0.02,
        )


class ZonesAreRecordedNotInferredTests(unittest.TestCase):
    """A zone label is wiring. rho is a measurement. Neither reads the other."""

    def test_a_panel_of_nobody_is_refused(self):
        """Zero checkers would otherwise return a tidy UNMEASURED verdict."""
        for checkers in (0, -1):
            with self.subTest(checkers=checkers):
                with self.assertRaises(ValueError) as caught:
                    assess_panel(checkers, 0.05)
                self.assertIn("positive integer count", str(caught.exception))

    def test_a_flag_is_not_a_checker_count(self):
        with self.assertRaises(ValueError):
            assess_panel(True, 0.05)

    def test_an_impossible_target_is_refused(self):
        for target in (0.0, 1.0, -0.2, 5.0):
            with self.subTest(target=target):
                with self.assertRaises(ValueError) as caught:
                    assess_panel(3, target)
                self.assertIn("strictly between 0 and 1", str(caught.exception))

    def test_a_panel_with_half_its_wiring_recorded_is_refused(self):
        with self.assertRaises(ValueError) as caught:
            assess_panel(3, 0.05, zones=(Zone.SHARED,))
        self.assertIn("half-known", str(caught.exception))

    def test_a_panel_with_no_recorded_wiring_is_not_called_all_shared(self):
        """Unknown wiring is not a finding about the wiring."""
        self.assertFalse(assess_panel(3, 0.05).all_shared)

    def test_an_all_shared_panel_is_identifiable(self):
        assessment = assess_panel(2, 0.05, zones=(Zone.SHARED, Zone.SHARED))
        self.assertTrue(assessment.all_shared)

    def test_one_separated_checker_makes_the_panel_not_all_shared(self):
        assessment = assess_panel(
            2, 0.05, zones=(Zone.SHARED, Zone.SEPARATE_EVIDENCE)
        )
        self.assertFalse(assessment.all_shared)

    def test_recording_zones_does_not_by_itself_measure_anything(self):
        """The zone labels are the *best* case and still yield UNMEASURED."""
        assessment = assess_panel(
            2, 0.05, zones=(Zone.SEPARATE_EVIDENCE, Zone.SEPARATE_EVIDENCE)
        )
        self.assertIs(assessment.sufficiency, Sufficiency.UNMEASURED)

    def test_a_non_zone_is_refused(self):
        with self.assertRaises(ValueError):
            assess_panel(1, 0.05, zones=("shared",))


class QuorumReportsItsOwnLimitTests(unittest.TestCase):
    @staticmethod
    def result(agent_id, team="chemistry_molecular", role="theorist"):
        return AgentResult(agent_id, team, role, "fixture", 0.5, ["src"], [], [])

    def panel(self):
        return [
            self.result("researcher"),
            self.result("reviewer"),
            self.result("skeptic", "metrology_verification", "skeptic_red_team"),
        ]

    def test_the_structural_check_is_unchanged(self):
        report = evaluate_quorum(self.panel())
        self.assertTrue(report["passed"])
        self.assertEqual(report["passed"], report["structural_pass"])

    def test_a_structural_pass_does_not_claim_sufficiency(self):
        report = evaluate_quorum(self.panel())
        self.assertTrue(report["passed"])
        self.assertEqual(report["sufficiency"], Sufficiency.UNMEASURED.value)
        self.assertIsNone(report["escape_rate"])

    def test_the_report_says_why_rather_than_staying_silent(self):
        detail = evaluate_quorum(self.panel())["sufficiency_detail"]
        self.assertIn("unmeasured", detail)
        self.assertIn("including its sign", detail)

    def test_a_supplied_assessment_is_carried_through(self):
        assessment = assess_panel(3, 0.05, reviewer(), pairwise())
        report = evaluate_quorum(self.panel(), assessment=assessment)
        self.assertEqual(report["sufficiency"], Sufficiency.SUFFICIENT.value)
        self.assertAlmostEqual(report["escape_rate"], assessment.escape_rate, places=15)

    def test_duplicate_identities_still_fail_structurally(self):
        first = self.result("same")
        report = evaluate_quorum([first, first, self.result("other")])
        self.assertFalse(report["passed"])


class CalibrationReportsItsBoundTests(unittest.TestCase):
    def test_zero_observed_errors_reports_a_nonzero_bound(self):
        report = calibration_report([CalibrationPoint(0.8, True)] * 10)
        self.assertTrue(report["passed"])
        self.assertEqual(report["high_confidence_errors"], 0)
        self.assertAlmostEqual(report["high_confidence_error_upper_bound"],
                               0.2775, places=4)

    def test_the_bound_tightens_with_more_points(self):
        few = calibration_report([CalibrationPoint(0.8, True)] * 10)
        many = calibration_report([CalibrationPoint(0.8, True)] * 300)
        self.assertLess(
            many["high_confidence_error_upper_bound"],
            few["high_confidence_error_upper_bound"],
        )

    def test_the_sample_size_is_reported(self):
        self.assertEqual(
            calibration_report([CalibrationPoint(0.8, True)] * 7)["points"], 7
        )


class OneArithmeticInTwoPlacesTests(unittest.TestCase):
    """The engine cannot import the skill's CLI, so a test keeps them in step."""

    @staticmethod
    def skill_tool():
        path = (Path(__file__).resolve().parent.parent
                / "skills/fidelity-calibration/calibrate.py")
        spec = importlib.util.spec_from_file_location("_calibrate_parity", path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        return module

    def test_the_engine_and_the_skill_agree_on_every_interval(self):
        tool = self.skill_tool()
        for failures, trials in ((0, 10), (0, 300), (1, 20), (7, 120), (50, 100),
                                 (30, 30), (3, 7)):
            with self.subTest(failures=failures, trials=trials):
                low, high = wilson_bounds(failures, trials)
                reference = tool.wilson(failures, trials)
                self.assertAlmostEqual(low, reference.lo, places=15)
                self.assertAlmostEqual(high, reference.hi, places=15)


if __name__ == "__main__":
    unittest.main()
