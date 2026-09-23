"""The substrate vocabulary must not let an unachieved result read as achieved.

This is the file that answers "how do you build the substrates from which life
begins" without answering it dishonestly. Abiogenesis has never been
demonstrated. The tests here exist so that fact stays stated in the system
rather than becoming a silence a later cycle fills with a guess.

The Pañca Mahābhūta structure is tested as a structure -- accumulation order
and derivation depth -- and never as a physical identification. Ākāśa is not
asserted to be the vacuum, and nothing here tests that it is.
"""

import unittest

from src.brahma.resources import QuantityKind
from src.brahma.schemas import EvidenceState
from src.om_dsl.substrate import (
    LIFE_PRECONDITIONS,
    SUBSTRATE,
    Mahabhuta,
    OriginClaim,
    SubstrateLevel,
    preconditions_summary,
)


class DerivationOrderTests(unittest.TestCase):
    """ākāśa -> vāyu -> agni -> jala -> pṛthvī, and qualities accumulate."""

    def test_the_five_elements_are_in_samkhya_order(self):
        self.assertEqual(
            [level.element for level in SUBSTRATE],
            [
                Mahabhuta.AKASHA,
                Mahabhuta.VAYU,
                Mahabhuta.AGNI,
                Mahabhuta.JALA,
                Mahabhuta.PRITHVI,
            ],
        )

    def test_depth_is_one_based_and_matches_quality_count(self):
        self.assertEqual(Mahabhuta.AKASHA.depth, 1)
        self.assertEqual(Mahabhuta.PRITHVI.depth, 5)

    def test_each_level_inherits_every_level_before_it(self):
        self.assertEqual(Mahabhuta.AKASHA.inherits, ())
        self.assertEqual(
            Mahabhuta.PRITHVI.inherits,
            (
                Mahabhuta.AKASHA,
                Mahabhuta.VAYU,
                Mahabhuta.AGNI,
                Mahabhuta.JALA,
            ),
        )

    def test_inheritance_is_strictly_cumulative(self):
        for element in Mahabhuta:
            with self.subTest(element=element.name):
                self.assertEqual(len(element.inherits), element.depth - 1)
                for ancestor in element.inherits:
                    self.assertLess(ancestor.depth, element.depth)

    def test_an_element_is_not_its_own_name(self):
        """Plain Enum: a level must not compare equal to a string."""
        self.assertNotEqual(Mahabhuta.JALA, "jala")
        self.assertNotEqual(Mahabhuta.AKASHA, 1)

    def test_elements_are_not_orderable_by_accident(self):
        with self.assertRaises(TypeError):
            Mahabhuta.AKASHA < Mahabhuta.PRITHVI  # noqa: B015


class BoundToMeasurementTests(unittest.TestCase):
    """Each level binds to what it measures, never to what it "is"."""

    def test_every_level_binds_to_an_existing_quantity_kind(self):
        for level in SUBSTRATE:
            with self.subTest(element=level.element.name):
                self.assertIsInstance(level.measures, QuantityKind)

    def test_a_level_cannot_bind_to_an_invented_quantity(self):
        with self.assertRaises(ValueError) as caught:
            SubstrateLevel(Mahabhuta.AGNI, "rupa", "PRANA", "invented")
        self.assertIn("QuantityKind", str(caught.exception))

    def test_only_jala_binds_to_the_signed_quantity(self):
        signed = [l for l in SUBSTRATE if l.measures is QuantityKind.ENERGY_DELTA]
        self.assertEqual([l.element for l in signed], [Mahabhuta.JALA])

    def test_only_prithvi_binds_to_mass(self):
        massive = [l for l in SUBSTRATE if l.measures is QuantityKind.MASS]
        self.assertEqual([l.element for l in massive], [Mahabhuta.PRITHVI])

    def test_every_level_records_its_tanmatra(self):
        self.assertEqual(
            [level.tanmatra for level in SUBSTRATE],
            ["shabda", "sparsha", "rupa", "rasa", "gandha"],
        )


class GradeIsMandatoryTests(unittest.TestCase):
    """A claim above SPECULATIVE must link a source. Same rule as pathways."""

    def test_a_graded_claim_without_a_source_is_refused(self):
        for grade in (
            EvidenceState.DEMONSTRATED,
            EvidenceState.ENGINEERING_FEASIBLE,
            EvidenceState.FRONTIER,
        ):
            with self.subTest(grade=grade.name):
                with self.assertRaises(ValueError) as caught:
                    OriginClaim("CLM:X:Y:v1", "s", grade, "b")
                self.assertIn("claiming it is not", str(caught.exception))

    def test_a_speculative_claim_needs_no_source(self):
        claim = OriginClaim("CLM:X:Y:v1", "s", EvidenceState.SPECULATIVE, "b")
        self.assertEqual(claim.source_ids, ())

    def test_a_grade_lookalike_is_refused(self):
        for bad in ("DEMONSTRATED", "", 1, None):
            with self.subTest(grade=repr(bad)):
                with self.assertRaises(ValueError):
                    OriginClaim("CLM:X:Y:v1", "s", bad, "b")

    def test_a_bare_string_of_source_ids_is_refused(self):
        with self.assertRaises(ValueError):
            OriginClaim(
                "CLM:X:Y:v1", "s", EvidenceState.DEMONSTRATED, "b", "SRC:A:B:v1"
            )


class AbiogenesisIsNotClaimedTests(unittest.TestCase):
    """The load-bearing test. If this ever passes wrongly, the system lies."""

    def claim(self, claim_id):
        return next(c for c in LIFE_PRECONDITIONS if c.claim_id == claim_id)

    def test_abiogenesis_is_recorded_and_graded_speculative(self):
        claim = self.claim("CLM:LIFE:ABIOGENESIS_ACHIEVED:v1")
        self.assertIs(claim.grade, EvidenceState.SPECULATIVE)
        self.assertEqual(claim.source_ids, ())
        self.assertIn("NOT DEMONSTRATED", claim.basis)

    def test_the_summary_says_abiogenesis_is_not_demonstrated(self):
        self.assertFalse(preconditions_summary()["abiogenesis_demonstrated"])

    def test_nothing_in_the_list_claims_life_was_created(self):
        demonstrated = [
            c for c in LIFE_PRECONDITIONS if c.grade is EvidenceState.DEMONSTRATED
        ]
        for claim in demonstrated:
            with self.subTest(claim=claim.claim_id):
                self.assertNotIn("ABIOGENESIS", claim.claim_id)

    def test_the_contested_hypotheses_are_graded_frontier_not_demonstrated(self):
        for claim_id in ("CLM:LIFE:RNA_WORLD:v1", "CLM:LIFE:COMPARTMENT:v1"):
            with self.subTest(claim=claim_id):
                self.assertIs(self.claim(claim_id).grade, EvidenceState.FRONTIER)

    def test_miller_urey_is_demonstrated_but_scoped(self):
        """A step is not a path, and the basis has to say so."""
        claim = self.claim("CLM:LIFE:PREBIOTIC_SYNTHESIS:v1")
        self.assertIs(claim.grade, EvidenceState.DEMONSTRATED)
        self.assertIn("not life", claim.basis.lower())

    def test_every_demonstrated_claim_links_a_source(self):
        for claim in LIFE_PRECONDITIONS:
            with self.subTest(claim=claim.claim_id):
                if claim.grade is not EvidenceState.SPECULATIVE:
                    self.assertTrue(claim.source_ids)

    def test_the_summary_grades_every_claim(self):
        summary = preconditions_summary()
        counted = sum(len(v) for v in summary["by_grade"].values())
        self.assertEqual(counted, summary["total"])
        self.assertEqual(counted, len(LIFE_PRECONDITIONS))


class NoPhysicalIdentificationTests(unittest.TestCase):
    """Ākāśa is not asserted to be the vacuum, and nothing may say it is."""

    def test_no_level_names_a_physical_substance(self):
        forbidden = ("vacuum", "spacetime", "soil", "oxygen", "atmosphere")
        for level in SUBSTRATE:
            with self.subTest(element=level.element.name):
                lowered = level.note.lower()
                for word in forbidden:
                    if word in lowered:
                        # Permitted only as an explicit denial.
                        self.assertIn("nothing is asserted", lowered)

    def test_notes_are_present_and_explain_the_binding(self):
        for level in SUBSTRATE:
            with self.subTest(element=level.element.name):
                self.assertGreater(len(level.note), 20)


if __name__ == "__main__":
    unittest.main()
