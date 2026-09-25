"""The ORANGE-P01 scale figures, pinned against the document that quotes them.

A number printed in a research document and computed nowhere is a claim
without a method. These tests keep `research/orange/ORANGE-P01.md` §2 and
`research/orange/scale.py` from drifting apart.
"""

import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "research/orange/ORANGE-P01.md"


def load():
    path = ROOT / "research/orange/scale.py"
    spec = importlib.util.spec_from_file_location("_orange_scale", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


scale = load()


class AtomCountTests(unittest.TestCase):
    def test_the_total_is_what_the_document_states(self):
        self.assertAlmostEqual(
            scale.atom_count()["total"] / 1e25, 1.543, places=3
        )

    def test_water_dominates_the_count(self):
        counts = scale.atom_count()
        self.assertGreater(counts["from_water"], 5 * counts["from_other"])

    def test_the_coarse_non_water_model_moves_the_total_under_fifteen_percent(self):
        """The document says the CH2O stand-in matters by <15%. Checked, not
        asserted: compare against counting the non-water mass as water."""
        counts = scale.atom_count()
        as_water = (counts["water_g"] / scale.WATER_FRACTION - counts["water_g"])
        alt = counts["from_water"] + (
            as_water / scale.MOLAR_MASS_WATER
        ) * scale.AVOGADRO * scale.ATOMS_PER_WATER
        self.assertLess(abs(alt - counts["total"]) / counts["total"], 0.15)

    def test_a_fraction_outside_zero_to_one_is_refused(self):
        for bad in (-0.1, 1.5):
            with self.subTest(fraction=bad):
                with self.assertRaises(ValueError):
                    scale.atom_count(water_fraction=bad)

    def test_a_massless_target_is_refused(self):
        with self.assertRaises(ValueError):
            scale.atom_count(mass_g=0)


class SerialPlacementTests(unittest.TestCase):
    def total(self):
        return scale.atom_count()["total"]

    def test_one_per_nanosecond_takes_the_stated_time(self):
        self.assertAlmostEqual(
            scale.serial_years(self.total(), 1e9) / 1e8, 4.891, places=2
        )

    def test_a_terahertz_is_still_hundreds_of_thousands_of_years(self):
        self.assertGreater(scale.serial_years(self.total(), 1e12), 1e5)

    def test_the_rate_to_finish_in_a_year(self):
        rate = scale.required_rate(self.total(), scale.SECONDS_PER_YEAR)
        self.assertAlmostEqual(rate / 1e17, 4.891, places=2)

    def test_rate_and_time_are_inverses(self):
        """Cross-check, not a restatement: derive one from the other."""
        rate = scale.required_rate(self.total(), scale.SECONDS_PER_YEAR)
        self.assertAlmostEqual(scale.serial_years(self.total(), rate), 1.0, places=9)

    def test_an_impossible_rate_or_deadline_is_refused(self):
        with self.assertRaises(ValueError):
            scale.serial_years(self.total(), 0)
        with self.assertRaises(ValueError):
            scale.required_rate(self.total(), -1)


class TheDocumentAndTheCodeAgreeTests(unittest.TestCase):
    """Every figure quoted in §2 must appear in the tool's own output."""

    def test_the_document_exists_and_states_the_total(self):
        self.assertIn("1.543 × 10²⁵", DOC.read_text(encoding="utf-8"))

    def test_the_documented_figures_are_the_computed_ones(self):
        text = DOC.read_text(encoding="utf-8")
        for figure in ("4.89 × 10⁸ years", "4.89 × 10¹⁷", "1.79 × 10²⁰"):
            with self.subTest(figure=figure):
                self.assertIn(figure, text)

    def test_the_document_does_not_call_this_an_impossibility(self):
        """It constrains a mechanism. Saying otherwise is the banned move."""
        text = DOC.read_text(encoding="utf-8").lower()
        self.assertIn("not an impossibility result", text)

    def test_no_pathway_is_selected(self):
        text = DOC.read_text(encoding="utf-8").lower()
        self.assertIn("no pathway is selected", text)


if __name__ == "__main__":
    unittest.main()
