"""The build ladder must not let an unbuilt rung read as built.

The direction was "DNA, then tissue, then anything". The useful finding is
that DNA was never the hard part, and that every rung still unsolved is
blocked on transport rather than on information. These tests keep both facts
stated, and keep the unsolved rungs unsolved.
"""

import unittest

from src.brahma.schemas import EvidenceState
from src.om_dsl.biosynthesis import (
    BUILD_LADDER,
    Barrier,
    BuildRung,
    RungStatus,
    first_unsolved_rung,
    ladder_summary,
)


def status(rung):
    return next(s for s in BUILD_LADDER if s.rung is rung)


class LadderShapeTests(unittest.TestCase):
    def test_every_rung_appears_exactly_once(self):
        rungs = [s.rung for s in BUILD_LADDER]
        self.assertEqual(len(set(rungs)), len(rungs))
        self.assertEqual(set(rungs), set(BuildRung))

    def test_the_ladder_is_in_ascending_order(self):
        positions = [s.rung.rung for s in BUILD_LADDER]
        self.assertEqual(positions, sorted(positions))

    def test_a_rung_is_not_its_own_name(self):
        self.assertNotEqual(BuildRung.CELL, "cell from non-living parts")
        self.assertNotEqual(Barrier.TRANSPORT, "transport")


class DnaWasNeverTheHardPartTests(unittest.TestCase):
    """The correction the direction needed."""

    def test_oligonucleotide_synthesis_is_demonstrated(self):
        self.assertIs(status(BuildRung.MOLECULE).grade, EvidenceState.DEMONSTRATED)
        self.assertIs(status(BuildRung.MOLECULE).barrier, Barrier.NONE)

    def test_whole_genome_synthesis_is_demonstrated(self):
        self.assertIs(status(BuildRung.GENOME).grade, EvidenceState.DEMONSTRATED)

    def test_the_genome_finding_records_the_unknown_genes(self):
        """473 genes, 149 of unknown function. A built thing not understood."""
        self.assertIn("149", status(BuildRung.GENOME).finding)
        self.assertIn("unknown function", status(BuildRung.GENOME).finding)


class TheCellIsNotBuiltTests(unittest.TestCase):
    """The crux: the cytoplasm was never synthesised."""

    def test_the_cell_rung_is_not_demonstrated(self):
        self.assertIsNot(status(BuildRung.CELL).grade, EvidenceState.DEMONSTRATED)

    def test_the_cell_finding_names_what_was_not_synthesised(self):
        finding = status(BuildRung.CELL).finding
        self.assertIn("NOT DEMONSTRATED", finding)
        self.assertIn("cytoplasm", finding)
        self.assertIn("ribosomes", finding)

    def test_the_cell_is_the_frontier(self):
        self.assertIs(first_unsolved_rung().rung, BuildRung.CELL)

    def test_no_rung_above_the_frontier_claims_to_be_solved_by_it(self):
        """A later rung being demonstrated must not imply the cell was built."""
        thin = status(BuildRung.THIN_TISSUE)
        self.assertIs(thin.grade, EvidenceState.DEMONSTRATED)
        self.assertNotIn("cell from non-living", thin.finding)


class TransportIsTheBarrierTests(unittest.TestCase):
    """The finding the whole module exists to state."""

    def test_every_solved_rung_names_no_barrier(self):
        for rung_status in BUILD_LADDER:
            if rung_status.is_solved:
                with self.subTest(rung=rung_status.rung.name):
                    self.assertIs(rung_status.barrier, Barrier.NONE)

    def test_no_unsolved_rung_is_blocked_on_information(self):
        blocked_on_information = [
            s.rung.name
            for s in BUILD_LADDER
            if not s.is_solved and s.barrier is Barrier.INFORMATION
        ]
        self.assertEqual(blocked_on_information, [])

    def test_the_named_barriers_are_transport_or_unknown(self):
        for rung_status in BUILD_LADDER:
            if not rung_status.is_solved:
                with self.subTest(rung=rung_status.rung.name):
                    self.assertIn(
                        rung_status.barrier, (Barrier.TRANSPORT, Barrier.UNKNOWN)
                    )

    def test_thick_tissue_is_blocked_on_vascularisation(self):
        finding = status(BuildRung.THICK_TISSUE).finding
        self.assertIs(status(BuildRung.THICK_TISSUE).barrier, Barrier.TRANSPORT)
        self.assertIn("vascularisation", finding)

    def test_the_summary_reports_the_pattern(self):
        summary = ladder_summary()
        self.assertTrue(summary["every_solved_rung_is_information"])
        self.assertEqual(summary["frontier"], "CELL")
        self.assertNotIn("INFORMATION", summary["unsolved_by_barrier"])


class GradesAreDisciplinedTests(unittest.TestCase):
    """The same rule as everywhere else: claiming a grade requires a source."""

    def test_a_demonstrated_rung_without_a_source_is_refused(self):
        with self.assertRaises(ValueError) as caught:
            RungStatus(
                rung=BuildRung.CELL,
                grade=EvidenceState.DEMONSTRATED,
                barrier=Barrier.NONE,
                finding="built it",
            )
        self.assertIn("claiming it is not", str(caught.exception))

    def test_a_demonstrated_rung_may_not_also_name_a_barrier(self):
        with self.assertRaises(ValueError) as caught:
            RungStatus(
                rung=BuildRung.CELL,
                grade=EvidenceState.DEMONSTRATED,
                barrier=Barrier.TRANSPORT,
                finding="built it",
                source_ids=("SRC:X:Y:v1",),
            )
        self.assertIn("a solved rung has none", str(caught.exception))

    def test_an_unsolved_rung_must_name_its_barrier(self):
        with self.assertRaises(ValueError) as caught:
            RungStatus(
                rung=BuildRung.CELL,
                grade=EvidenceState.FRONTIER,
                barrier=Barrier.NONE,
                finding="not done",
            )
        self.assertIn("the reason is", str(caught.exception))

    def test_a_grade_or_barrier_lookalike_is_refused(self):
        for grade, barrier in (
            ("DEMONSTRATED", Barrier.NONE),
            (EvidenceState.FRONTIER, "transport"),
            (None, Barrier.TRANSPORT),
        ):
            with self.subTest(grade=grade, barrier=barrier):
                with self.assertRaises(ValueError):
                    RungStatus(BuildRung.CELL, grade, barrier, "f", ("SRC:X:Y:v1",))

    def test_every_demonstrated_rung_in_the_ladder_links_a_source(self):
        for rung_status in BUILD_LADDER:
            if rung_status.is_solved:
                with self.subTest(rung=rung_status.rung.name):
                    self.assertTrue(rung_status.source_ids)


class ArbitraryMatterIsNotClaimedTests(unittest.TestCase):
    """The last rung is the one most likely to be crossed by assumption."""

    def test_arbitrary_matter_is_speculative(self):
        self.assertIs(
            status(BuildRung.ARBITRARY_MATTER).grade, EvidenceState.SPECULATIVE
        )

    def test_arbitrary_matter_names_no_source_and_claims_no_path(self):
        rung_status = status(BuildRung.ARBITRARY_MATTER)
        self.assertEqual(rung_status.source_ids, ())
        self.assertIn("NOT DEMONSTRATED", rung_status.finding)
        self.assertIn("not on a path", rung_status.finding)

    def test_the_gap_below_it_is_left_visible(self):
        """ORGAN is also unsolved, so nothing bridges to arbitrary matter."""
        self.assertFalse(status(BuildRung.ORGAN).is_solved)


class NoProtocolTests(unittest.TestCase):
    """This module records what is published, not how to do it."""

    def test_no_finding_reads_as_a_procedure(self):
        imperative = ("add ", "incubate", "mix ", "heat to", "protocol", "step 1")
        for rung_status in BUILD_LADDER:
            with self.subTest(rung=rung_status.rung.name):
                lowered = rung_status.finding.lower()
                for word in imperative:
                    self.assertNotIn(word, lowered)


if __name__ == "__main__":
    unittest.main()
