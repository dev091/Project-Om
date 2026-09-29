"""Tolerance is the specification's; uncertainty is the measurement's.

`validation/state-reconciliation.md` §2.1: "Vishnu conflates acceptance
tolerance with measurement uncertainty. Tightening-only is right for
tolerance. An honest increase in uncertainty on new evidence is a different
thing and is currently refused along with it." The brief (§6) adds: never
widen a tolerance to fit a failing output; do allow an honest uncertainty
update; allow a reviewed tolerance change tied to a declared specification
revision.

The decision rule is guard-banded, as in conformity assessment (JCGM
106:2012): with expanded uncertainty U, a deviation d against limit L is
WITHIN only if d + U <= L, EXCEEDED only if d - U > L, and otherwise
INCONCLUSIVE -- the measurement cannot tell, which is neither a pass nor a
failure.

Under that rule a larger U makes acceptance stricter. So an uncertainty
increase is a TIGHTEN and applies on evidence -- the honest update is never
refused -- while a decrease claims a better measurement, loosens acceptance,
and needs an authority the engine cannot grant itself. A tolerance still
never widens on the engine's own say-so; it widens only through a declared
SpecificationRevision naming who approved it.

Undeclared uncertainty keeps today's behaviour -- the deviation is judged as
if U were zero -- because changing what "verified" means everywhere is the
owner's decision. It is no longer silent: the result lists every key judged
that way, and the daily report says so.
"""

import unittest
from decimal import Decimal

from src.trimurti.improvement import Direction, LoosenRequiresAuthority
from src.vishnu.core import (
    Deviation,
    MeasurementOutcome,
    MeasurementUncertainty,
    SpecificationRevision,
    Tolerance,
    VerificationResult,
    VishnuEngine,
)

AT = "2026-09-28T12:00:00Z"
LIMIT = Tolerance("mass_g", Decimal("0.5"), "g")


def u(expanded, unit="g", key="mass_g", basis="repeatability, n=10, k=2"):
    return MeasurementUncertainty(key=key, expanded=Decimal(expanded), unit=unit, basis=basis)


def engine(uncertainty=None):
    return VishnuEngine(
        {"mass_g": LIMIT},
        {"mass_g": uncertainty} if uncertainty is not None else None,
    )


def outcome(result):
    (deviation,) = result.deviations
    return deviation.outcome


class TheUncertaintyIsItsOwnTypeTests(unittest.TestCase):
    def test_every_field_is_required(self):
        for field, value in (("key", " "), ("unit", ""), ("basis", "  ")):
            with self.subTest(field=field):
                kwargs = dict(key="mass_g", expanded=Decimal("0.1"), unit="g", basis="b")
                kwargs[field] = value
                with self.assertRaises(ValueError) as caught:
                    MeasurementUncertainty(**kwargs)
                self.assertIn(field, str(caught.exception))

    def test_it_is_exact(self):
        for bad in (0.1, True, "0.1"):
            with self.subTest(expanded=repr(bad)):
                with self.assertRaises(ValueError) as caught:
                    MeasurementUncertainty(key="k", expanded=bad, unit="g", basis="b")
                self.assertIn("exact", str(caught.exception))

    def test_it_is_finite(self):
        for bad in ("NaN", "Infinity"):
            with self.subTest(expanded=bad):
                with self.assertRaises(ValueError) as caught:
                    u(bad)
                self.assertIn("finite", str(caught.exception))

    def test_it_is_not_negative(self):
        with self.assertRaises(ValueError) as caught:
            u("-0.1")
        self.assertIn("negative", str(caught.exception))

    def test_its_unit_must_match_the_tolerance(self):
        with self.assertRaises(ValueError) as caught:
            engine(u("0.1", unit="kg"))
        self.assertIn("unit", str(caught.exception))

    def test_the_engine_accepts_only_uncertainty_records(self):
        with self.assertRaises(ValueError) as caught:
            VishnuEngine({"mass_g": LIMIT}, {"mass_g": Decimal("0.1")})
        self.assertIn("MeasurementUncertainty records", str(caught.exception))

    def test_a_deviation_carries_only_an_uncertainty_record(self):
        with self.assertRaises(ValueError) as caught:
            Deviation(key="mass_g", expected=Decimal(18), observed=Decimal(18),
                      magnitude=Decimal(0), tolerance=LIMIT,
                      outcome=MeasurementOutcome.WITHIN, uncertainty="0.2")
        self.assertIn("must be a MeasurementUncertainty", str(caught.exception))

    def test_it_is_filed_under_its_own_key(self):
        with self.assertRaises(ValueError) as caught:
            VishnuEngine({"mass_g": LIMIT}, {"mass_g": u("0.1", key="temp_k")})
        self.assertIn("filed under", str(caught.exception))


class GuardBandedDecisionTests(unittest.TestCase):
    """d = |expected - observed|, L = 0.5 g throughout."""

    def verdict(self, observed, expanded):
        return outcome(engine(u(expanded)).verify({"mass_g": 18}, {"mass_g": observed}))

    def test_d_plus_u_within_the_limit_is_within(self):
        self.assertIs(self.verdict(Decimal("18.2"), "0.2"), MeasurementOutcome.WITHIN)

    def test_d_plus_u_exactly_at_the_limit_is_within(self):
        self.assertIs(self.verdict(Decimal("18.3"), "0.2"), MeasurementOutcome.WITHIN)

    def test_straddling_the_limit_is_inconclusive(self):
        self.assertIs(self.verdict(Decimal("18.4"), "0.2"), MeasurementOutcome.INCONCLUSIVE)

    def test_d_minus_u_exactly_at_the_limit_is_still_inconclusive(self):
        self.assertIs(self.verdict(Decimal("18.7"), "0.2"), MeasurementOutcome.INCONCLUSIVE)

    def test_d_minus_u_beyond_the_limit_is_exceeded(self):
        self.assertIs(self.verdict(Decimal("18.8"), "0.2"), MeasurementOutcome.EXCEEDED)

    def test_the_same_deviation_can_pass_without_uncertainty_and_not_with_it(self):
        """The whole point: d = 0.4 passes when U is taken as zero."""
        self.assertIs(
            outcome(engine().verify({"mass_g": 18}, {"mass_g": Decimal("18.4")})),
            MeasurementOutcome.WITHIN,
        )

    def test_inconclusive_is_neither_a_pass_nor_an_exceedance(self):
        result = engine(u("0.2")).verify({"mass_g": 18}, {"mass_g": Decimal("18.4")})
        self.assertFalse(result.passed)
        self.assertEqual(result.exceeded, ())
        self.assertEqual(len(result.inconclusive), 1)
        self.assertTrue(any("inconclusive" in r for r in result.recommendations))

    def test_the_deviation_carries_the_uncertainty_it_was_judged_with(self):
        result = engine(u("0.2")).verify({"mass_g": 18}, {"mass_g": Decimal("18.2")})
        self.assertEqual(result.deviations[0].uncertainty, u("0.2"))

    def test_an_infinite_deviation_is_still_exceeded(self):
        self.assertIs(self.verdict(float("inf"), "0.2"), MeasurementOutcome.EXCEEDED)


class UndeclaredUncertaintyIsNamedTests(unittest.TestCase):
    def test_a_pass_judged_as_if_u_were_zero_says_so(self):
        result = engine().verify({"mass_g": 18}, {"mass_g": 18})
        self.assertTrue(result.passed)
        self.assertEqual(result.uncertainty_undeclared, ("mass_g",))
        self.assertTrue(any("judged as if zero" in r for r in result.recommendations))

    def test_a_declared_zero_is_declared(self):
        result = engine(u("0")).verify({"mass_g": 18}, {"mass_g": 18})
        self.assertTrue(result.passed)
        self.assertEqual(result.uncertainty_undeclared, ())

    def test_an_unmeasured_key_is_not_listed_as_judged(self):
        result = engine().verify({"mass_g": 18}, {"temp_k": 300})
        self.assertNotIn("temp_k", result.uncertainty_undeclared)


class ResultInvariantsTests(unittest.TestCase):
    def inconclusive_deviation(self, uncertainty=u("0.2")):
        return Deviation(
            key="mass_g", expected=Decimal(18), observed=Decimal("18.4"),
            magnitude=Decimal("0.4"), tolerance=LIMIT,
            outcome=MeasurementOutcome.INCONCLUSIVE, uncertainty=uncertainty,
        )

    def test_a_result_cannot_pass_while_inconclusive(self):
        with self.assertRaises(ValueError) as caught:
            VerificationResult(passed=True, deviations=(self.inconclusive_deviation(),))
        self.assertIn("inconclusive", str(caught.exception))

    def test_an_inconclusive_verdict_needs_the_uncertainty_behind_it(self):
        with self.assertRaises(ValueError) as caught:
            self.inconclusive_deviation(uncertainty=None)
        self.assertIn("uncertainty", str(caught.exception))

    def test_inconclusive_alone_does_not_call_for_intervention(self):
        """Intervention is on a measured decline. 'Cannot tell' is not one."""
        vishnu = engine(u("0.2"))
        result = vishnu.verify({"mass_g": 18}, {"mass_g": Decimal("18.4")})
        self.assertFalse(vishnu.should_intervene(result))
        exceeded = vishnu.verify({"mass_g": 18}, {"mass_g": Decimal("18.8")})
        self.assertTrue(vishnu.should_intervene(exceeded))


class AnHonestUncertaintyIncreaseIsNeverRefusedTests(unittest.TestCase):
    def setUp(self):
        self.vishnu = engine(u("0.1"))
        result = self.vishnu.verify({"mass_g": 18}, {"mass_g": Decimal("18.1")})
        self.vishnu.record("P1", result, AT)

    def test_an_increase_applies_on_evidence_as_a_tighten(self):
        delta = self.vishnu.revise_uncertainty(u("0.3", basis="new instrument drift study"), AT)
        self.assertIs(delta.direction, Direction.TIGHTEN)
        self.assertEqual(self.vishnu.uncertainties["mass_g"].expanded, Decimal("0.3"))
        self.assertTrue(delta.evidence)

    def test_a_first_declaration_is_a_tighten(self):
        vishnu = engine()
        vishnu.record("P1", vishnu.verify({"mass_g": 18}, {"mass_g": 18}), AT)
        self.assertIs(vishnu.revise_uncertainty(u("0.1"), AT).direction, Direction.TIGHTEN)

    def test_a_decrease_without_authority_is_refused_and_changes_nothing(self):
        with self.assertRaises(LoosenRequiresAuthority):
            self.vishnu.revise_uncertainty(u("0.05"), AT)
        self.assertEqual(self.vishnu.uncertainties["mass_g"].expanded, Decimal("0.1"))
        self.assertEqual(len(self.vishnu.ledger.refused), 1)

    def test_a_decrease_with_authority_applies_as_a_loosen(self):
        delta = self.vishnu.revise_uncertainty(u("0.05"), AT, authority="metrology review 7")
        self.assertIs(delta.direction, Direction.LOOSEN)
        self.assertEqual(self.vishnu.uncertainties["mass_g"].expanded, Decimal("0.05"))

    def test_an_estimate_must_cite_a_measurement(self):
        with self.assertRaises(ValueError) as caught:
            engine(u("0.1")).revise_uncertainty(u("0.3"), AT)
        self.assertIn("cite what was measured", str(caught.exception))

    def test_a_revised_estimate_must_match_the_tolerance_unit(self):
        with self.assertRaises(ValueError) as caught:
            self.vishnu.revise_uncertainty(u("0.3", unit="kg"), AT)
        self.assertIn("unit", str(caught.exception))

    def test_a_first_estimate_must_match_the_tolerance_unit(self):
        """No current estimate: only the tolerance can catch the unit."""
        vishnu = engine()
        vishnu.record("P1", vishnu.verify({"mass_g": 18}, {"mass_g": 18}), AT)
        with self.assertRaises(ValueError) as caught:
            vishnu.revise_uncertainty(u("0.3", unit="kg"), AT)
        self.assertIn("tolerance unit", str(caught.exception))

    def test_a_revised_estimate_must_match_the_declared_unit(self):
        """No tolerance: only the current estimate can catch the unit."""
        vishnu = VishnuEngine({}, {"mass_g": u("0.1")})
        vishnu.record("P1", vishnu.verify({"mass_g": 18}, {"mass_g": 18}), AT)
        with self.assertRaises(ValueError) as caught:
            vishnu.revise_uncertainty(u("0.3", unit="kg"), AT)
        self.assertIn("does not match the declared", str(caught.exception))

    def test_an_uncertainty_must_be_an_uncertainty(self):
        with self.assertRaises(ValueError) as caught:
            self.vishnu.revise_uncertainty({"key": "mass_g"}, AT)
        self.assertIn("MeasurementUncertainty", str(caught.exception))


class AToleranceWidensOnlyByADeclaredRevisionTests(unittest.TestCase):
    def setUp(self):
        self.vishnu = engine()
        self.revision = SpecificationRevision(
            revision_id="SPEC:WATER:v2", reason="target redefined to 1 L batch",
            approved_by="Rahul (owner)",
        )

    def test_the_engine_still_cannot_widen_on_its_own(self):
        self.vishnu.record("P1", self.vishnu.verify({"mass_g": 18}, {"mass_g": 18}), AT)
        with self.assertRaises(LoosenRequiresAuthority):
            self.vishnu.tighten(Tolerance("mass_g", Decimal("0.9"), "g"), AT)
        self.assertEqual(self.vishnu.tolerances["mass_g"].limit, Decimal("0.5"))

    def test_a_declared_revision_can_widen(self):
        delta = self.vishnu.revise_tolerance(
            Tolerance("mass_g", Decimal("0.9"), "g"), self.revision, AT)
        self.assertIs(delta.direction, Direction.LOOSEN)
        self.assertEqual(self.vishnu.tolerances["mass_g"].limit, Decimal("0.9"))

    def test_the_revision_is_the_recorded_evidence(self):
        delta = self.vishnu.revise_tolerance(
            Tolerance("mass_g", Decimal("0.9"), "g"), self.revision, AT)
        (record,) = delta.evidence
        self.assertEqual(record.subject_id, "SPEC:WATER:v2")
        self.assertEqual(record.outcome, "specification-revised")
        self.assertEqual(record.detail["approved_by"], "Rahul (owner)")
        self.assertIn("SPEC:WATER:v2", delta.description)

    def test_a_revision_can_also_tighten(self):
        delta = self.vishnu.revise_tolerance(
            Tolerance("mass_g", Decimal("0.2"), "g"), self.revision, AT)
        self.assertIs(delta.direction, Direction.TIGHTEN)

    def test_a_revision_record_is_not_a_measurement(self):
        """tighten() cites measurements. A paperwork event must not count."""
        self.vishnu.revise_tolerance(Tolerance("mass_g", Decimal("0.9"), "g"), self.revision, AT)
        with self.assertRaises(ValueError) as caught:
            self.vishnu.tighten(Tolerance("mass_g", Decimal("0.4"), "g"), AT)
        self.assertIn("no observation recorded", str(caught.exception))

    def test_a_revision_that_changes_nothing_is_refused(self):
        with self.assertRaises(ValueError) as caught:
            self.vishnu.revise_tolerance(LIMIT, self.revision, AT)
        self.assertIn("changes nothing", str(caught.exception))

    def test_only_a_declared_tolerance_can_be_revised(self):
        with self.assertRaises(ValueError) as caught:
            self.vishnu.revise_tolerance(Tolerance("temp_k", Decimal("1"), "K"), self.revision, AT)
        self.assertIn("no tolerance declared", str(caught.exception))

    def test_the_revised_tolerance_must_be_a_tolerance(self):
        with self.assertRaises(ValueError) as caught:
            self.vishnu.revise_tolerance({"key": "mass_g"}, self.revision, AT)
        self.assertIn("must be a Tolerance", str(caught.exception))

    def test_the_revision_must_be_a_revision(self):
        with self.assertRaises(ValueError) as caught:
            self.vishnu.revise_tolerance(
                Tolerance("mass_g", Decimal("0.9"), "g"), {"approved_by": "x"}, AT)
        self.assertIn("SpecificationRevision", str(caught.exception))

    def test_a_revision_names_its_id_reason_and_approver(self):
        for field in ("revision_id", "reason", "approved_by"):
            with self.subTest(field=field):
                kwargs = dict(revision_id="R", reason="r", approved_by="a")
                kwargs[field] = "  "
                with self.assertRaises(ValueError) as caught:
                    SpecificationRevision(**kwargs)
                self.assertIn(field, str(caught.exception))


class TheDailyReportSaysHowItJudgedTests(unittest.TestCase):
    """The one surface a person reads states the assumption and the verdict."""

    def report(self, run_overrides):
        import json
        from pathlib import Path
        from tempfile import TemporaryDirectory

        from src.trimurti.autonomy import DailyRunner
        from tests.test_autonomy import CHARTERS, EVIDENCE, RUN

        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, payload in (("run.json", {**RUN, **run_overrides}),
                                  ("evidence.json", EVIDENCE),
                                  ("charters.json", CHARTERS)):
                (root / name).write_text(json.dumps(payload), encoding="utf-8")
            return DailyRunner(root).run_once("2026-09-28")

    UNCERTAIN = {"uncertainties": {"molar_mass_g": {
        "expanded": "0.005", "unit": "g/mol", "basis": "stated for the test"}}}

    def test_a_pass_judged_as_if_u_were_zero_says_so(self):
        report = self.report({})
        self.assertIn(
            "within tolerance — measurement uncertainty undeclared for "
            "molar_mass_g, judged as if zero", report)

    def test_a_declared_uncertainty_is_loaded_and_used(self):
        report = self.report(self.UNCERTAIN)
        self.assertIn("— within tolerance\n", report)
        self.assertNotIn("judged as if zero", report)

    def test_a_straddling_measurement_is_reported_inconclusive(self):
        observed = {"observations": {"OM-TEST:CLM:WAT:MOLAR_MASS:v1": {"molar_mass_g": 18.023}}}
        report = self.report({**self.UNCERTAIN, **observed})
        self.assertIn("inconclusive: molar_mass_g", report)
        self.assertNotIn("within tolerance", report)
        self.assertNotIn("deviation", report)

    def test_an_uncertainty_record_missing_a_field_names_it(self):
        with self.assertRaises(ValueError) as caught:
            self.report({"uncertainties": {"molar_mass_g": {"expanded": "0.005",
                                                            "unit": "g/mol"}}})
        self.assertIn("basis", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
