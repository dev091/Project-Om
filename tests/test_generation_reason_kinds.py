"""Why Brahma produced nothing is a classified reason, not free text.

`validation/state-reconciliation.md` §2.1: "Brahma's no-result reasons are
free text. They cannot be counted, routed or acted on." The brief (§6) asks
for a classification. This pins it.

Only kinds something here actually produces are declared: missing evidence
(no seed, or a seed that links no source), a shape suppressed by a learned
refusal, an exhausted kalpa budget, and an absent generator. The brief also
names an incompatible target, a model limitation and an invalid premise;
nothing in the repository detects those yet, so they are not declared -- a
kind with no producer is a DECLARED entry that reads as a capability.

A reason is still text. Every existing reader -- the blueprint's
missing_knowledge, the daily report, and the tests that search reasons for a
phrase -- keeps working, and the kind rides along.
"""

import copy
import pickle
import unittest

from src.brahma.core import BrahmaEngine
from src.brahma.generation import (
    GenerationReport,
    Kalpa,
    NoResultKind,
    NoResultReason,
    PathwayGenerator,
    PathwaySeed,
)
from src.brahma.schemas import BrahmaResearchRequest, ResearchAssumption

AT = "2026-09-28T12:00:00Z"


def seed(seed_id, shape="electrolysis", sourced=True):
    return PathwaySeed(
        seed_id=seed_id,
        name="route",
        description="d",
        assumption=ResearchAssumption(
            statement="water is H2O",
            rationale="r",
            source_ids=["SRC:X:v1"] if sourced else [],
        ),
        shape=shape,
    )


def kinds(report):
    return [reason.kind for reason in report.reasons]


class EachNoResultPathIsClassifiedTests(unittest.TestCase):
    def setUp(self):
        self.brahma = PathwayGenerator()
        self.kalpa = Kalpa(max_pathways=1, cycle_id="K1")

    def test_no_seed_is_missing_evidence(self):
        report = self.brahma.generate([], self.kalpa)
        self.assertEqual(kinds(report), [NoResultKind.MISSING_EVIDENCE])
        self.assertIsNone(report.reasons[0].seed_id)

    def test_an_unsourced_seed_is_missing_evidence_for_that_seed(self):
        report = self.brahma.generate([seed("SEED:U:v1", sourced=False)], self.kalpa)
        (reason,) = report.reasons
        self.assertIs(reason.kind, NoResultKind.MISSING_EVIDENCE)
        self.assertEqual(reason.seed_id, "SEED:U:v1")

    def test_a_suppressed_shape_is_suppressed(self):
        brahma = PathwayGenerator(suppressed_shapes=["autocatalytic"])
        report = brahma.generate([seed("SEED:S:v1", shape="autocatalytic")], self.kalpa)
        (reason,) = report.reasons
        self.assertIs(reason.kind, NoResultKind.SUPPRESSED)
        self.assertEqual(reason.seed_id, "SEED:S:v1")

    def test_a_reached_kalpa_is_budget_exhausted(self):
        report = self.brahma.generate([seed("SEED:1:v1"), seed("SEED:2:v1")], self.kalpa)
        (reason,) = report.reasons
        self.assertIs(reason.kind, NoResultKind.BUDGET_EXHAUSTED)
        self.assertEqual(reason.seed_id, "SEED:2:v1")

    def test_no_generator_is_an_absent_adapter(self):
        blueprint = BrahmaEngine().plan(
            BrahmaResearchRequest(intent="water, digitally", target_name="water")
        )
        (reason,) = [m for m in blueprint.missing_knowledge
                     if isinstance(m, NoResultReason)]
        self.assertIs(reason.kind, NoResultKind.ABSENT_ADAPTER)

    def test_reasons_can_be_counted(self):
        brahma = PathwayGenerator(suppressed_shapes=["runaway"])
        report = brahma.generate(
            [seed("SEED:1:v1"), seed("SEED:2:v1"), seed("SEED:3:v1"),
             seed("SEED:R:v1", shape="runaway"), seed("SEED:U:v1", sourced=False)],
            self.kalpa,
        )
        self.assertEqual(
            report.reason_counts(),
            {NoResultKind.BUDGET_EXHAUSTED: 2, NoResultKind.SUPPRESSED: 1,
             NoResultKind.MISSING_EVIDENCE: 1},
        )

    def test_a_clean_generation_counts_nothing(self):
        report = self.brahma.generate([seed("SEED:1:v1")], self.kalpa)
        self.assertEqual(report.reason_counts(), {})


class AReasonIsStillTextTests(unittest.TestCase):
    def setUp(self):
        self.reason = NoResultReason(
            NoResultKind.BUDGET_EXHAUSTED, "seed S: kalpa bound of 1 reached", "S"
        )

    def test_it_reads_and_searches_as_the_same_text(self):
        self.assertEqual(self.reason, "seed S: kalpa bound of 1 reached")
        self.assertIn("kalpa bound", self.reason)
        self.assertEqual(f"- {self.reason}", "- seed S: kalpa bound of 1 reached")

    def test_it_is_immutable(self):
        with self.assertRaises(AttributeError):
            self.reason.kind = NoResultKind.SUPPRESSED

    def test_it_survives_copy_and_pickle_with_its_kind(self):
        for clone in (copy.deepcopy(self.reason), pickle.loads(pickle.dumps(self.reason))):
            with self.subTest(clone=type(clone).__name__):
                self.assertIsInstance(clone, NoResultReason)
                self.assertIs(clone.kind, NoResultKind.BUDGET_EXHAUSTED)
                self.assertEqual(clone.seed_id, "S")
                self.assertEqual(clone, self.reason)


class AReasonMustBeClassifiedTests(unittest.TestCase):
    def test_a_kind_must_be_a_member(self):
        with self.assertRaises(ValueError) as caught:
            NoResultReason("budget-exhausted", "text")
        self.assertIn("NoResultKind", str(caught.exception))

    def test_blank_text_is_refused(self):
        with self.assertRaises(ValueError) as caught:
            NoResultReason(NoResultKind.SUPPRESSED, "   ")
        self.assertIn("states itself", str(caught.exception))

    def test_a_blank_seed_id_is_refused(self):
        with self.assertRaises(ValueError) as caught:
            NoResultReason(NoResultKind.SUPPRESSED, "text", "  ")
        self.assertIn("seed_id", str(caught.exception))

    def test_a_report_refuses_free_text(self):
        with self.assertRaises(ValueError) as caught:
            GenerationReport(cycle_id="K1", pathways=(),
                             reasons=("nothing happened",), bound=1)
        self.assertIn("classified", str(caught.exception))

    def test_a_report_accepts_a_classified_reason(self):
        report = GenerationReport(
            cycle_id="K1", pathways=(), bound=1,
            reasons=(NoResultReason(NoResultKind.MISSING_EVIDENCE, "no seed"),),
        )
        self.assertEqual(report.reason_counts(), {NoResultKind.MISSING_EVIDENCE: 1})


class TheDailyReportShowsTheKindTests(unittest.TestCase):
    def test_each_reason_is_tagged_with_its_kind(self):
        import json
        from pathlib import Path
        from tempfile import TemporaryDirectory

        from src.trimurti.autonomy import DailyRunner
        from tests.test_autonomy import CHARTERS, EVIDENCE, RUN

        evidence = json.loads(json.dumps(EVIDENCE))
        evidence["claims"].append(
            {"claim_id": "CLM:WAT:SECOND:v1", "statement": "a second supported claim"})
        evidence["edges"].append(
            {"claim_id": "CLM:WAT:SECOND:v1", "source_id": "SRC:WAT:PNA:PERIODIC:v1",
             "modality": "calculation"})
        charters = json.loads(json.dumps(CHARTERS))
        charters["teams"][0]["claim_ids"].append("CLM:WAT:SECOND:v1")
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, payload in (("run.json", {**RUN, "max_pathways": 1}),
                                  ("evidence.json", evidence),
                                  ("charters.json", charters)):
                (root / name).write_text(json.dumps(payload), encoding="utf-8")
            report = DailyRunner(root).run_once("2026-09-28")
        self.assertIn("- [budget-exhausted] seed ", report)


if __name__ == "__main__":
    unittest.main()
