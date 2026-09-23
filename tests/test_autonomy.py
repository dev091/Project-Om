"""The daily cycle runs with no model, no network, and reports honestly.

Two properties carry this file.

**Determinism.** The runner must produce the same bytes from the same files.
A report that drifts between runs cannot be compared against yesterday's, and
a backend nobody watches is exactly where an undetected drift lives. `date` is
an argument rather than a clock read for the same reason.

**Unmeasured is not a deviation.** The first version of `render_report` wrote
`"within tolerance" if verification.passed else "deviation"`, which prints
"deviation" for a pathway nothing measured. That is the conflation the rest of
the project refuses everywhere else, arriving through the one surface a person
actually reads.
"""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.trimurti.autonomy import (
    AutonomousCharter,
    DailyRunner,
    load_charter,
    render_report,
)

DATE = "2026-09-23"

RUN = {
    "question": "what is the reaction enthalpy of this compound?",
    "cycle_id": "OM-TEST",
    "max_pathways": 4,
    "tolerances": {"molar_mass_g": {"limit": "0.01", "unit": "g/mol"}},
    "specification": {"molar_mass_g": 18.015},
    "observations": {"OM-TEST:CLM:WAT:MOLAR_MASS:v1": {"molar_mass_g": 18.015}},
}

EVIDENCE = {
    "sources": [
        {
            "source_id": "SRC:WAT:PNA:PERIODIC:v1",
            "citation": "IUPAC standard atomic weights",
            "attestation": "identifier_only",
        }
    ],
    "claims": [
        {
            "claim_id": "CLM:WAT:MOLAR_MASS:v1",
            "statement": "the molar mass of water is 18.015 g/mol",
        },
        {
            "claim_id": "CLM:WAT:UNSUPPORTED:v1",
            "statement": "a claim nothing backs",
        },
    ],
    "edges": [
        {
            "claim_id": "CLM:WAT:MOLAR_MASS:v1",
            "source_id": "SRC:WAT:PNA:PERIODIC:v1",
            "modality": "calculation",
        }
    ],
}

CHARTERS = {
    "teams": [
        {
            "team_id": "chemistry_molecular",
            "claim_ids": ["CLM:WAT:MOLAR_MASS:v1", "CLM:WAT:UNSUPPORTED:v1"],
            "shape": "stoichiometric",
        }
    ]
}


class RunnerTestCase(unittest.TestCase):
    def setUp(self):
        self._tmp = TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.write_config()
        self.addCleanup(self._tmp.cleanup)

    def write_config(self, run=None, evidence=None, charters=None):
        for name, payload in (
            ("run.json", run or RUN),
            ("evidence.json", evidence or EVIDENCE),
            ("charters.json", charters or CHARTERS),
        ):
            (self.root / name).write_text(json.dumps(payload), encoding="utf-8")


class DeterminismTests(RunnerTestCase):
    def test_two_runs_produce_identical_bytes(self):
        runner = DailyRunner(self.root)
        first = runner.run_once(DATE)
        second = runner.run_once(DATE)
        self.assertEqual(first, second)

    def test_the_date_is_an_argument_not_a_clock(self):
        runner = DailyRunner(self.root)
        self.assertIn("2020-01-01", runner.run_once("2020-01-01"))
        self.assertNotIn("2020-01-01", runner.run_once(DATE))

    def test_a_blank_date_is_refused_by_the_guard_itself(self):
        """Pin the message: "" also raises from Observation further down, so
        an unmessaged assertRaises(ValueError) passed with the guard deleted.
        """
        for bad in ("", "   ", None, 20260923):
            with self.subTest(date=repr(bad)):
                with self.assertRaises(ValueError) as caught:
                    DailyRunner(self.root).run_once(bad)
                self.assertIn("not by a clock", str(caught.exception))


class NoModelInThePathTests(RunnerTestCase):
    """Nothing in the runner may reach a model or the network."""

    def test_the_module_imports_no_network_or_model_client(self):
        source = Path("src/trimurti/autonomy.py").read_text(encoding="utf-8")
        for forbidden in (
            "import requests",
            "import httpx",
            "urllib.request",
            "import anthropic",
            "import openai",
            "socket",
            "import random",
        ):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, source)

    def test_the_report_states_that_no_evidence_was_added(self):
        report = DailyRunner(self.root).run_once(DATE)
        self.assertIn("This run added no evidence", report)


class HonestVerdictTests(RunnerTestCase):
    """Unmeasured is not a deviation, and the report is where that shows."""

    def test_a_measured_pass_reads_as_within_tolerance(self):
        report = DailyRunner(self.root).run_once(DATE)
        self.assertIn("within tolerance", report)
        self.assertNotIn("deviation", report)

    def test_an_unmeasured_key_is_not_reported_as_a_deviation(self):
        run = dict(RUN, specification={"molar_mass_g": 18.015, "undeclared": 1})
        run["observations"] = {
            "OM-TEST:CLM:WAT:MOLAR_MASS:v1": {"molar_mass_g": 18.015, "undeclared": 1}
        }
        self.write_config(run=run)
        report = DailyRunner(self.root).run_once(DATE)
        self.assertIn("unmeasured", report.lower())
        self.assertNotIn("deviation", report)

    def test_a_real_deviation_is_reported_with_its_numbers(self):
        run = dict(RUN)
        run["observations"] = {
            "OM-TEST:CLM:WAT:MOLAR_MASS:v1": {"molar_mass_g": 99.0}
        }
        self.write_config(run=run)
        report = DailyRunner(self.root).run_once(DATE)
        self.assertIn("deviation", report)
        self.assertIn("99", report)

    def test_a_claim_with_no_support_is_explained_not_omitted(self):
        report = DailyRunner(self.root).run_once(DATE)
        self.assertIn("CLM:WAT:UNSUPPORTED:v1", report)
        self.assertIn("no substantive support", report)


class JournalIsAppendOnlyTests(RunnerTestCase):
    def test_a_report_is_written_once(self):
        runner = DailyRunner(self.root)
        path = runner.write(DATE, runner.run_once(DATE))
        self.assertTrue(path.exists())
        with self.assertRaises(FileExistsError) as caught:
            runner.write(DATE, "a different report")
        self.assertIn("append-only", str(caught.exception))

    def test_the_original_report_survives_a_second_attempt(self):
        runner = DailyRunner(self.root)
        original = runner.run_once(DATE)
        path = runner.write(DATE, original)
        try:
            runner.write(DATE, "overwritten")
        except FileExistsError:
            pass
        self.assertEqual(path.read_text(encoding="utf-8"), original)


class ConfigurationIsDeclaredTests(RunnerTestCase):
    """The backend runs from files and does not invent its own inputs."""

    def test_a_missing_file_fails_with_the_guards_own_message(self):
        """Pin the message: open() raises FileNotFoundError naming the path
        too, so an unmessaged assertRaises passed with the guard deleted.
        """
        for name in ("run.json", "evidence.json", "charters.json"):
            with self.subTest(missing=name):
                self.setUp()
                (self.root / name).unlink()
                with self.assertRaises(FileNotFoundError) as caught:
                    load_charter(self.root)
                message = str(caught.exception)
                self.assertIn(name, message)
                self.assertIn("will not invent its own inputs", message)

    def test_a_charter_with_no_team_is_refused(self):
        with self.assertRaises(ValueError) as caught:
            AutonomousCharter(
                question="q", cycle_id="C", max_pathways=1,
                index=load_charter(self.root).index, sources=(),
                tolerances={}, specification={}, observations={},
            )
        self.assertIn("looks like a finding", str(caught.exception))

    def test_the_loaded_charter_carries_the_declared_teams(self):
        charter = load_charter(self.root)
        self.assertEqual(
            [s.team_id for s in charter.sources], ["chemistry_molecular"]
        )


class StandingLimitsAreRestatedTests(RunnerTestCase):
    """Every report repeats what the run did not authorise."""

    def test_the_authority_limits_appear_in_every_report(self):
        report = DailyRunner(self.root).run_once(DATE)
        self.assertIn("DIGITAL_ONLY", report)
        self.assertIn("NOT_GRANTED", report)
        self.assertIn("No physical execution", report)

    def test_the_report_states_everything_emitted_is_speculative(self):
        report = DailyRunner(self.root).run_once(DATE)
        self.assertIn("SPECULATIVE", report)


class QuarantineAndUnmeasuredAppearInTheReportTests(RunnerTestCase):
    """A section omitted from a report is a finding nobody reads."""

    def test_a_held_pathway_is_named_in_the_report(self):
        charters = {
            "teams": [
                dict(CHARTERS["teams"][0], shape="autocatalytic")
            ]
        }
        self.write_config(charters=charters)
        report = DailyRunner(self.root).run_once(DATE)
        self.assertIn("Held by Mahesh", report)
        self.assertIn("CLM:WAT:MOLAR_MASS:v1", report)
        self.assertIn("unbounded-growth:autocatalytic", report)

    def test_an_admitted_but_unobserved_pathway_is_named(self):
        run = dict(RUN, observations={})
        self.write_config(run=run)
        report = DailyRunner(self.root).run_once(DATE)
        self.assertIn("Admitted but not measured", report)
        self.assertIn("OM-TEST:CLM:WAT:MOLAR_MASS:v1", report)
        self.assertIn("not verified is not a failure", report)

    def test_the_counts_line_matches_the_sections(self):
        run = dict(RUN, observations={})
        self.write_config(run=run)
        report = DailyRunner(self.root).run_once(DATE)
        self.assertIn("- admitted: 1", report)
        self.assertIn("- verified: 0", report)
        self.assertIn("- observed but unmeasured: 1", report)

if __name__ == "__main__":
    unittest.main()
