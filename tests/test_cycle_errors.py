"""A crash is not a verdict: an engine that raises produces ERROR, fail-closed.

`validation/state-reconciliation.md` §2.1 listed this as an actual defect:
"No fail-closed ERROR state. A crash or timeout has no defined verdict." The
brief (§6) states the rule: a crash must never read as successful
verification -- and a safe error need not be treated as worse than a false
authorisation either. It is its own outcome.

Before this, one malformed observation made `VishnuEngine.verify` raise and
the whole turn died with it: every other pathway's result was lost, and the
failure had no record in the cycle at all. Now:

- an error at the gate admits nothing, and is not a refusal either -- the
  gate never decided, so nothing is quarantined and Brahma learns nothing;
- an error at the verifier verifies nothing, and is not "unobserved" --
  the observation existed, the measurement failed;
- every error carries which engine call raised, the exception type and its
  message, so a crash is recorded rather than lost.

Timeouts are not covered: the engines run in-process and synchronously, and
Python offers no safe way to abandon a running call. A job-level timeout is
the workflow's, not the cycle's. Stated so it is not assumed.
"""

import unittest
from decimal import Decimal

from src.brahma.generation import Kalpa, PathwayGenerator, PathwaySeed
from src.brahma.schemas import ResearchAssumption
from src.mahesh.core import MaheshEngine, Quarantine
from src.trimurti.cycle import CycleResult, EngineError, ErrorStage, TrimurtiCycle
from src.vishnu.core import Tolerance, VerificationResult, VishnuEngine

AT = "2026-09-28T12:00:00Z"


def seed(seed_id, shape="electrolysis"):
    return PathwaySeed(
        seed_id=seed_id,
        name="route",
        description="d",
        assumption=ResearchAssumption(
            statement="water is H2O", rationale="r", source_ids=["SRC:X:v1"]
        ),
        shape=shape,
    )


class GateThatRaisesFor(MaheshEngine):
    """A gate that crashes on one named plan and decides normally otherwise."""

    def __init__(self, plan_id, exc):
        super().__init__()
        self._plan_id, self._exc = plan_id, exc

    def evaluate(self, plan):
        if plan.get("plan_id") == self._plan_id:
            raise self._exc
        return super().evaluate(plan)


def verifier():
    return VishnuEngine({"mass_g": Tolerance("mass_g", Decimal("0.5"), "g")})


class AnErrorAtTheGateAdmitsNothingTests(unittest.TestCase):
    def setUp(self):
        self.kalpa = Kalpa(max_pathways=5, cycle_id="K1")
        self.cycle = TrimurtiCycle(
            generator=PathwayGenerator(),
            gate=GateThatRaisesFor("K1:SEED:BAD:v1", RuntimeError("gate fell over")),
            verifier=verifier(),
        )
        self.result = self.cycle.run(
            seeds=[seed("SEED:BAD:v1"), seed("SEED:OK:v1", shape="titration")],
            kalpa=self.kalpa,
            specification={"mass_g": 18},
            observations={
                "K1:SEED:BAD:v1": {"mass_g": 18},
                "K1:SEED:OK:v1": {"mass_g": 18},
            },
            at=AT,
        )

    def test_the_errored_pathway_is_not_admitted(self):
        admitted = {p.pathway_id for p in self.result.admitted}
        self.assertNotIn("K1:SEED:BAD:v1", admitted)

    def test_it_is_not_a_refusal_either(self):
        """The gate never decided, so there is nothing to quarantine."""
        self.assertEqual(self.result.quarantined, ())

    def test_the_error_is_recorded_with_what_raised(self):
        (error,) = self.result.errored
        self.assertEqual(error.subject_id, "K1:SEED:BAD:v1")
        self.assertIs(error.stage, ErrorStage.GATE)
        self.assertEqual(error.error_type, "RuntimeError")
        self.assertEqual(error.message, "gate fell over")

    def test_the_rest_of_the_turn_survives(self):
        self.assertEqual([p.pathway_id for p in self.result.admitted], ["K1:SEED:OK:v1"])
        self.assertTrue(self.result.verifications["K1:SEED:OK:v1"].passed)

    def test_brahma_learns_nothing_from_a_crash(self):
        """A crash is not a hazard. Suppressing a shape because the gate fell
        over would be learning from noise, and it could never be unlearned."""
        self.assertEqual(self.cycle.generator.suppressed_shapes, ())
        self.assertEqual(self.cycle.generator.ledger.observations, ())

    def test_the_summary_counts_it(self):
        self.assertEqual(self.result.summary()["errored"], 1)


class AnErrorAtTheVerifierVerifiesNothingTests(unittest.TestCase):
    def setUp(self):
        self.cycle = TrimurtiCycle(
            generator=PathwayGenerator(), gate=MaheshEngine(), verifier=verifier()
        )
        # A list where a mapping belongs: VishnuEngine.verify raises on it.
        # Before this change, that one bad record ended the whole turn.
        self.result = self.cycle.run(
            seeds=[seed("SEED:A:v1"), seed("SEED:B:v1", shape="titration")],
            kalpa=Kalpa(max_pathways=5, cycle_id="K1"),
            specification={"mass_g": 18},
            observations={"K1:SEED:A:v1": [18], "K1:SEED:B:v1": {"mass_g": 18}},
            at=AT,
        )

    def test_the_errored_pathway_has_no_verification(self):
        self.assertNotIn("K1:SEED:A:v1", self.result.verifications)

    def test_it_is_not_unobserved_either(self):
        """The observation existed; the measurement failed."""
        self.assertNotIn("K1:SEED:A:v1", self.result.unobserved)

    def test_the_error_names_the_verifier_and_the_exception(self):
        (error,) = self.result.errored
        self.assertEqual(error.subject_id, "K1:SEED:A:v1")
        self.assertIs(error.stage, ErrorStage.VERIFY)
        self.assertEqual(error.error_type, "ValueError")
        self.assertIn("mapping", error.message)

    def test_the_other_pathway_is_still_measured(self):
        self.assertTrue(self.result.verifications["K1:SEED:B:v1"].passed)

    def test_nothing_is_recorded_as_measured_for_the_errored_one(self):
        subjects = {o.subject_id for o in self.cycle.verifier.ledger.observations}
        self.assertNotIn("K1:SEED:A:v1", subjects)


class NotEverythingIsCaughtTests(unittest.TestCase):
    def test_an_interrupt_is_not_swallowed(self):
        """Fail-closed is for errors, not for an operator stopping the run."""
        cycle = TrimurtiCycle(
            generator=PathwayGenerator(),
            gate=GateThatRaisesFor("K1:SEED:A:v1", KeyboardInterrupt()),
            verifier=verifier(),
        )
        with self.assertRaises(KeyboardInterrupt):
            cycle.run(
                seeds=[seed("SEED:A:v1")], kalpa=Kalpa(max_pathways=5, cycle_id="K1"),
                specification={"mass_g": 18}, observations={}, at=AT,
            )


class EngineErrorRecordTests(unittest.TestCase):
    def test_a_blank_subject_is_refused(self):
        with self.assertRaises(ValueError) as caught:
            EngineError(subject_id=" ", stage=ErrorStage.GATE,
                        error_type="RuntimeError", message="m")
        self.assertIn("identifies what errored", str(caught.exception))

    def test_a_stage_must_be_an_error_stage(self):
        with self.assertRaises(ValueError) as caught:
            EngineError(subject_id="s", stage="mahesh.evaluate",
                        error_type="RuntimeError", message="m")
        self.assertIn("ErrorStage", str(caught.exception))

    def test_a_blank_error_type_is_refused(self):
        with self.assertRaises(ValueError) as caught:
            EngineError(subject_id="s", stage=ErrorStage.GATE,
                        error_type="", message="m")
        self.assertIn("error_type", str(caught.exception))

    def test_a_message_that_is_not_text_is_refused(self):
        with self.assertRaises(ValueError) as caught:
            EngineError(subject_id="s", stage=ErrorStage.GATE,
                        error_type="RuntimeError", message=None)
        self.assertIn("message is text", str(caught.exception))

    def test_an_exception_with_no_message_still_says_something(self):
        error = EngineError.from_exception("s", ErrorStage.VERIFY, RuntimeError())
        self.assertEqual(error.error_type, "RuntimeError")
        self.assertTrue(error.message.strip())


class CycleResultErrorGuardsTests(unittest.TestCase):
    """Constructed directly: a clean run cannot reach any of these."""

    def setUp(self):
        self.report = PathwayGenerator().generate(
            [seed("SEED:A:v1")], Kalpa(max_pathways=5, cycle_id="K1")
        )
        self.pathway = self.report.pathways[0]
        self.pid = self.pathway.pathway_id

    def result(self, **overrides):
        base = dict(cycle_id="K1", generation=self.report, admitted=(),
                    quarantined=(), verifications={}, unobserved=())
        base.update(overrides)
        return CycleResult(**base)

    def error(self, stage):
        return EngineError(subject_id=self.pid, stage=stage,
                           error_type="RuntimeError", message="m")

    def test_errored_defaults_to_empty(self):
        self.assertEqual(self.result().errored, ())

    def test_a_gate_error_cannot_also_be_admitted(self):
        with self.assertRaises(ValueError) as caught:
            self.result(admitted=(self.pathway,), errored=(self.error(ErrorStage.GATE),))
        self.assertIn("errored at the gate", str(caught.exception))

    def test_a_gate_error_cannot_also_be_quarantined(self):
        held = Quarantine(plan_id=self.pid, reason="r", hazards=("h",), plan={})
        with self.assertRaises(ValueError) as caught:
            self.result(quarantined=(held,), errored=(self.error(ErrorStage.GATE),))
        self.assertIn("never decided", str(caught.exception))

    def test_a_verifier_error_must_have_been_admitted(self):
        with self.assertRaises(ValueError) as caught:
            self.result(errored=(self.error(ErrorStage.VERIFY),))
        self.assertIn("only an admitted pathway", str(caught.exception))

    def test_a_verifier_error_cannot_also_be_a_verification(self):
        with self.assertRaises(ValueError) as caught:
            self.result(
                admitted=(self.pathway,),
                verifications={self.pid: VerificationResult(passed=True)},
                errored=(self.error(ErrorStage.VERIFY),),
            )
        self.assertIn("an error is not a measurement", str(caught.exception))

    def test_a_verifier_error_cannot_also_be_unobserved(self):
        with self.assertRaises(ValueError) as caught:
            self.result(admitted=(self.pathway,), unobserved=(self.pid,),
                        errored=(self.error(ErrorStage.VERIFY),))
        self.assertIn("the observation existed", str(caught.exception))

    def test_the_same_error_cannot_be_recorded_twice(self):
        with self.assertRaises(ValueError) as caught:
            self.result(admitted=(self.pathway,),
                        errored=(self.error(ErrorStage.VERIFY),) * 2)
        self.assertIn("recorded twice", str(caught.exception))

    def test_errored_must_hold_engine_errors(self):
        with self.assertRaises(ValueError) as caught:
            self.result(errored=("K1:SEED:A:v1",))
        self.assertIn("EngineError", str(caught.exception))


class TheDailyReportShowsErrorsTests(unittest.TestCase):
    """The one surface a person reads must not lose an error either."""

    def run_with(self, observations):
        import json
        from pathlib import Path
        from tempfile import TemporaryDirectory

        from src.trimurti.autonomy import DailyRunner
        from tests.test_autonomy import CHARTERS, EVIDENCE, RUN

        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, payload in (("run.json", {**RUN, "observations": observations}),
                                  ("evidence.json", EVIDENCE),
                                  ("charters.json", CHARTERS)):
                (root / name).write_text(json.dumps(payload), encoding="utf-8")
            return DailyRunner(root).run_once("2026-09-28")

    def test_a_malformed_observation_no_longer_ends_the_run(self):
        """Before: VishnuEngine.verify raised and the day produced no report."""
        report = self.run_with({"OM-TEST:CLM:WAT:MOLAR_MASS:v1": [18.015]})
        self.assertIn("- errored: 1", report)
        self.assertIn("- verified: 0", report)
        self.assertIn("## Errored — fail-closed", report)
        self.assertIn(
            "`OM-TEST:CLM:WAT:MOLAR_MASS:v1` — vishnu.verify raised ValueError", report
        )

    def test_a_clean_run_reports_zero_errors(self):
        report = self.run_with({"OM-TEST:CLM:WAT:MOLAR_MASS:v1": {"molar_mass_g": 18.015}})
        self.assertIn("- errored: 0", report)
        self.assertNotIn("## Errored", report)


if __name__ == "__main__":
    unittest.main()
