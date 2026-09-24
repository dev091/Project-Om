"""Drift that no single cycle can see. Gītā 4.7's *yuge yuge*.

Every verification was independent, so a measurement could walk steadily
toward its tolerance for weeks and each day's report would read "within
tolerance" — correctly, and uselessly. The decline is real and no single
measurement shows it.

Two rules, both deliberately simple, because a statistic nobody can justify
is worse than no statistic:

**Monotonic approach.** Consecutive measurements moving toward the limit,
never away, with the last one closer than the first. That is a direction, not
a threshold, and it does not depend on a distribution nobody has established.

**Drift only ever adds an intervention.** It can never say "this is fine" for
something a single measurement already failed. Preservation tightens; it does
not negotiate. Same ratchet as everywhere else.
"""

import unittest
from decimal import Decimal

from src.vishnu.core import Tolerance, VishnuEngine
from src.vishnu.memory import DriftVerdict, VerificationHistory

TOL = {"mass_g": Tolerance("mass_g", Decimal("1.0"), "g")}


def history_of(*magnitudes, key="mass_g", subject="P1"):
    history = VerificationHistory()
    for index, magnitude in enumerate(magnitudes):
        history.record(
            subject_id=subject,
            key=key,
            magnitude=Decimal(str(magnitude)),
            limit=Decimal("1.0"),
            at=f"2026-09-{index + 1:02d}",
        )
    return history


class HistoryIsAppendOnlyTests(unittest.TestCase):
    def test_measurements_are_kept_in_order(self):
        history = history_of("0.1", "0.2", "0.3")
        self.assertEqual(
            [str(m.magnitude) for m in history.series("P1", "mass_g")],
            ["0.1", "0.2", "0.3"],
        )

    def test_a_later_measurement_never_replaces_an_earlier_one(self):
        history = history_of("0.1", "0.1", "0.1")
        self.assertEqual(len(history.series("P1", "mass_g")), 3)

    def test_series_are_separated_by_subject_and_key(self):
        history = VerificationHistory()
        for subject in ("P1", "P2"):
            for key in ("mass_g", "energy_j"):
                history.record(
                    subject_id=subject, key=key, magnitude=Decimal("0.1"),
                    limit=Decimal("1.0"), at="2026-09-01",
                )
        self.assertEqual(len(history.series("P1", "mass_g")), 1)
        self.assertEqual(len(history.series("P2", "energy_j")), 1)

    def test_an_unknown_series_is_empty_not_an_error(self):
        self.assertEqual(history_of("0.1").series("nobody", "nothing"), ())

    def test_a_magnitude_above_its_own_limit_is_refused(self):
        """That is an exceedance, which `verify` already reports. Not drift."""
        history = VerificationHistory()
        with self.assertRaises(ValueError) as caught:
            history.record(
                subject_id="P1", key="mass_g", magnitude=Decimal("2.0"),
                limit=Decimal("1.0"), at="2026-09-01",
            )
        self.assertIn("already an exceedance", str(caught.exception))

    def test_a_float_magnitude_is_refused(self):
        with self.assertRaises(ValueError):
            VerificationHistory().record(
                subject_id="P1", key="mass_g", magnitude=0.5,
                limit=Decimal("1.0"), at="2026-09-01",
            )


class DriftDetectionTests(unittest.TestCase):
    """Direction, not a threshold. No distribution is assumed."""

    def verdict(self, *magnitudes, window=3):
        return history_of(*magnitudes).drift("P1", "mass_g", window=window)

    def test_a_steady_approach_to_the_limit_is_drift(self):
        self.assertIs(self.verdict("0.1", "0.4", "0.7"), DriftVerdict.APPROACHING)

    def test_every_one_of_those_was_within_tolerance(self):
        """The point: each day's report said 'within tolerance', correctly."""
        engine = VishnuEngine(TOL)
        for observed in (18.1, 18.4, 18.7):
            self.assertTrue(engine.verify({"mass_g": 18}, {"mass_g": observed}).passed)

    def test_moving_away_from_the_limit_is_not_drift(self):
        self.assertIs(self.verdict("0.7", "0.4", "0.1"), DriftVerdict.RECEDING)

    def test_a_flat_series_is_stable(self):
        self.assertIs(self.verdict("0.3", "0.3", "0.3"), DriftVerdict.STABLE)

    def test_a_single_step_backward_breaks_the_monotonic_claim(self):
        self.assertIs(self.verdict("0.1", "0.5", "0.4"), DriftVerdict.STABLE)

    def test_too_few_measurements_is_insufficient_not_stable(self):
        """Absence of evidence is not evidence. Two points are not a trend."""
        self.assertIs(self.verdict("0.1", "0.4"), DriftVerdict.INSUFFICIENT)

    def test_the_window_is_the_most_recent_measurements(self):
        """An old approach that has since flattened is not current drift."""
        self.assertIs(
            self.verdict("0.1", "0.4", "0.7", "0.7", "0.7"), DriftVerdict.STABLE
        )

    def test_a_window_below_three_is_refused(self):
        with self.assertRaises(ValueError) as caught:
            self.verdict("0.1", "0.2", "0.3", window=2)
        self.assertIn("at least three", str(caught.exception))

    def test_the_last_must_be_closer_than_the_first(self):
        """Non-decreasing is not enough; the series has to have moved."""
        self.assertIs(self.verdict("0.3", "0.3", "0.3"), DriftVerdict.STABLE)


class DriftOnlyTightensTests(unittest.TestCase):
    """Preservation tightens. It does not negotiate."""

    def test_drift_adds_an_intervention_that_no_single_cycle_would_trigger(self):
        engine = VishnuEngine(TOL)
        result = engine.verify({"mass_g": 18}, {"mass_g": 18.7})
        self.assertFalse(engine.should_intervene(result))
        history = history_of("0.1", "0.4", "0.7")
        self.assertTrue(
            engine.should_intervene(result, history=history, subject_id="P1")
        )

    def test_a_failing_measurement_still_intervenes_with_a_receding_history(self):
        """Drift may never argue a real exceedance down to acceptable."""
        engine = VishnuEngine(TOL)
        failing = engine.verify({"mass_g": 18}, {"mass_g": 99})
        self.assertTrue(engine.should_intervene(failing))
        receding = history_of("0.7", "0.4", "0.1")
        self.assertTrue(
            engine.should_intervene(failing, history=receding, subject_id="P1")
        )

    def test_a_stable_history_changes_nothing(self):
        engine = VishnuEngine(TOL)
        passing = engine.verify({"mass_g": 18}, {"mass_g": 18.1})
        self.assertFalse(
            engine.should_intervene(
                passing, history=history_of("0.3", "0.3", "0.3"), subject_id="P1"
            )
        )

    def test_history_without_a_subject_is_refused(self):
        engine = VishnuEngine(TOL)
        result = engine.verify({"mass_g": 18}, {"mass_g": 18.1})
        with self.assertRaises(ValueError) as caught:
            engine.should_intervene(result, history=history_of("0.1"))
        self.assertIn("subject_id", str(caught.exception))

    def test_the_single_cycle_behaviour_is_unchanged_without_a_history(self):
        engine = VishnuEngine(TOL)
        self.assertFalse(
            engine.should_intervene(engine.verify({"mass_g": 18}, {"mass_g": 18.1}))
        )
        self.assertTrue(
            engine.should_intervene(engine.verify({"mass_g": 18}, {"mass_g": 99}))
        )


class DriftVerdictIsTypedTests(unittest.TestCase):
    def test_a_verdict_is_not_its_own_name(self):
        self.assertNotEqual(DriftVerdict.APPROACHING, "approaching")

    def test_only_approaching_calls_for_intervention(self):
        calling = {v for v in DriftVerdict if v.calls_for_intervention}
        self.assertEqual(calling, {DriftVerdict.APPROACHING})

    def test_insufficient_does_not_call_for_intervention_or_reassure(self):
        self.assertFalse(DriftVerdict.INSUFFICIENT.calls_for_intervention)
        self.assertFalse(DriftVerdict.INSUFFICIENT.is_reassuring)

    def test_only_receding_and_stable_reassure(self):
        reassuring = {v for v in DriftVerdict if v.is_reassuring}
        self.assertEqual(reassuring, {DriftVerdict.RECEDING, DriftVerdict.STABLE})


if __name__ == "__main__":
    unittest.main()
