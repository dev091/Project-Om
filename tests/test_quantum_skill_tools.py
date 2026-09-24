"""The three quantum-architecture tools compute what their skills claim.

A skill that ships a tool and no test is making exactly the mistake
`fidelity-calibration` exists to forbid: a claim nobody demonstrated. All
three tools shipped without one. This closes that.

Each number asserted here is checked against something independent of the
tool: a closed form written out by hand, a published reference interval, or
the definition the skill states in prose.
"""

import importlib.util
import math
import sys
import unittest
from pathlib import Path

SKILLS = Path(__file__).resolve().parent.parent / "skills"


def load(skill: str, module: str):
    """Import a tool that lives outside any package.

    Registering in `sys.modules` before executing is not optional: a
    `@dataclass` in the module looks itself up by `__module__` during class
    creation, and without the entry that lookup returns None and the import
    dies with an AttributeError rather than anything legible.
    """
    path = SKILLS / skill / f"{module}.py"
    spec = importlib.util.spec_from_file_location(f"_skilltool_{module}", path)
    loaded = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = loaded
    spec.loader.exec_module(loaded)
    return loaded


threshold = load("below-threshold-scaling", "threshold")
budget = load("error-budget-composition", "budget")
calibrate = load("fidelity-calibration", "calibrate")


class SkillPackagingTests(unittest.TestCase):
    """A skill that references a tool must ship it."""

    #: `research-council` predates the Claude-Code skill format and is loaded
    #: through `skills/registry.yaml` as a runtime master skill, so it carries
    #: no frontmatter. It is named here rather than skipped by a rule, so a
    #: *new* skill that forgets its frontmatter fails instead of joining it.
    RUNTIME_REGISTRY_SKILLS = frozenset({"research-council"})

    def skill_dirs(self):
        return sorted(d for d in SKILLS.iterdir() if (d / "SKILL.md").is_file())

    def frontmatter_dirs(self):
        return [
            d for d in self.skill_dirs() if d.name not in self.RUNTIME_REGISTRY_SKILLS
        ]

    def test_only_the_known_skill_lacks_frontmatter(self):
        without = {
            d.name
            for d in self.skill_dirs()
            if not (d / "SKILL.md").read_text(encoding="utf-8").startswith("---\n")
        }
        self.assertEqual(without, set(self.RUNTIME_REGISTRY_SKILLS))

    def test_the_five_quantum_skills_are_all_present(self):
        expected = {
            "below-threshold-scaling",
            "zoned-execution",
            "modular-coupling",
            "error-budget-composition",
            "fidelity-calibration",
        }
        self.assertTrue(expected.issubset({d.name for d in self.skill_dirs()}))

    def test_every_skill_declares_its_own_directory_name(self):
        for directory in self.frontmatter_dirs():
            with self.subTest(skill=directory.name):
                text = (directory / "SKILL.md").read_text(encoding="utf-8")
                self.assertTrue(text.startswith("---\n"), "missing frontmatter")
                self.assertIn(f"\nname: {directory.name}\n", text)

    def test_every_skill_has_a_trigger_description(self):
        """A description that does not say when to fire cannot route."""
        for directory in self.frontmatter_dirs():
            with self.subTest(skill=directory.name):
                text = (directory / "SKILL.md").read_text(encoding="utf-8")
                self.assertRegex(text, r"\ndescription: Use (when|before) ")

    def test_every_referenced_tool_exists(self):
        """`python3 foo.py` in a SKILL.md with no foo.py beside it is a lie."""
        import re

        pattern = re.compile(r"python3 ([A-Za-z0-9_]+\.py)")
        checked = 0
        for directory in self.frontmatter_dirs():
            text = (directory / "SKILL.md").read_text(encoding="utf-8")
            for name in set(pattern.findall(text)):
                checked += 1
                with self.subTest(skill=directory.name, tool=name):
                    self.assertTrue((directory / name).is_file())
        self.assertGreaterEqual(checked, 3, "the three tools should be referenced")


class MajorityArithmeticTests(unittest.TestCase):
    """Checked against a closed form written out by hand, not against itself."""

    def test_n3_matches_the_hand_expansion(self):
        for p in (0.3, 0.45, 0.5, 0.55, 0.85):
            with self.subTest(p=p):
                expected = p**3 + 3 * p**2 * (1 - p)
                self.assertAlmostEqual(threshold.majority(p, 3), expected, places=9)

    def test_one_unit_is_its_own_accuracy(self):
        self.assertAlmostEqual(threshold.majority(0.55, 1), 0.55, places=12)

    def test_the_threshold_is_a_fixed_point(self):
        """p=0.5 is where redundancy stops having a sign."""
        for n in (1, 3, 7, 101):
            with self.subTest(n=n):
                self.assertAlmostEqual(threshold.majority(0.5, n), 0.5, places=9)

    def test_below_threshold_more_units_is_worse(self):
        previous = threshold.majority(0.45, 1)
        for n in (3, 7, 15, 101):
            current = threshold.majority(0.45, n)
            with self.subTest(n=n):
                self.assertLess(current, previous)
            previous = current

    def test_above_threshold_more_units_is_better(self):
        previous = threshold.majority(0.55, 1)
        for n in (3, 7, 15, 101):
            current = threshold.majority(0.55, n)
            with self.subTest(n=n):
                self.assertGreater(current, previous)
            previous = current

    def test_the_skill_table_is_the_tool_s_output(self):
        """The numbers printed in SKILL.md, recomputed."""
        self.assertAlmostEqual(threshold.majority(0.45, 101), 0.156, places=3)
        self.assertAlmostEqual(threshold.majority(0.55, 7), 0.608, places=3)
        self.assertAlmostEqual(threshold.majority(0.55, 101), 0.844, places=3)

    def test_an_even_panel_is_refused(self):
        with self.assertRaises(ValueError):
            threshold.majority(0.6, 4)


class RedundancyPlanningTests(unittest.TestCase):
    def test_no_n_reaches_a_target_at_or_below_threshold(self):
        for p in (0.3, 0.45, 0.5):
            with self.subTest(p=p):
                self.assertIsNone(threshold.required_n(p, 0.05))

    def test_the_required_n_is_the_smallest_that_works(self):
        need = threshold.required_n(0.55, 0.05)
        self.assertEqual(need, 269)
        self.assertLess(1 - threshold.majority(0.55, need), 0.05)
        self.assertGreaterEqual(1 - threshold.majority(0.55, need - 2), 0.05)

    def test_seven_suffice_at_high_accuracy(self):
        self.assertLessEqual(threshold.required_n(0.85, 0.05), 7)

    def test_correlation_shrinks_the_panel(self):
        self.assertAlmostEqual(threshold.effective_n(7, 0.5), 1.75, places=9)
        self.assertAlmostEqual(threshold.effective_n(7, 0.0), 7.0, places=12)

    def test_full_correlation_is_refused(self):
        """rho=1 means one opinion; the formula divides by nothing useful."""
        with self.assertRaises(ValueError):
            threshold.effective_n(7, 1.0)

    def test_veto_beats_majority_at_the_same_unit_quality(self):
        """The claim the skill makes: 4 vetoers beat 7 clone voters ~10x."""
        veto_escape = 0.45**4
        majority_escape = 1 - threshold.majority(0.55, 7)
        self.assertAlmostEqual(veto_escape, 0.041, places=3)
        self.assertAlmostEqual(majority_escape, 0.392, places=3)
        self.assertGreater(majority_escape / veto_escape, 9.0)


class SampleSizeAgreesAcrossToolsTests(unittest.TestCase):
    """Two tools, one number. If they disagree, one of the skills is wrong."""

    def test_both_size_a_five_percent_rate_at_two_points_the_same(self):
        self.assertEqual(threshold.sample_size(0.05, 0.02), 457)
        self.assertEqual(calibrate.sample_size(0.05, 0.02), 457)

    def test_precision_costs_quadratically(self):
        coarse = calibrate.sample_size(0.05, 0.04)
        fine = calibrate.sample_size(0.05, 0.02)
        self.assertAlmostEqual(fine / coarse, 4.0, delta=0.05)


class ErrorBudgetCompositionTests(unittest.TestCase):
    def chain(self, *pairs):
        return [budget.Stage(name=n, p=p) for n, p in pairs]

    def test_a_chain_multiplies(self):
        result = budget.compose(self.chain(("a", 0.9), ("b", 0.9)))
        self.assertAlmostEqual(result.point_error, 1 - 0.81, places=12)

    def test_per_gate_fidelity_is_not_circuit_fidelity(self):
        """The headline claim: 99.9% per gate over 100 gates is 90.5%."""
        stages = self.chain(*((f"g{i}", 0.999) for i in range(100)))
        self.assertAlmostEqual(budget.compose(stages).point_error, 0.0952, places=4)

    def test_an_unmeasured_stage_yields_no_point_estimate(self):
        result = budget.compose(self.chain(("a", 0.98), ("b", None)))
        self.assertIsNone(result.point_error)
        self.assertFalse(result.is_measured)
        self.assertEqual(result.unmeasured, ("b",))

    def test_an_unmeasured_stage_still_gives_a_floor_on_the_error(self):
        """At least this bad, with no upper bound. Not 'probably fine'."""
        result = budget.compose(self.chain(("a", 0.98), ("b", None)))
        self.assertAlmostEqual(result.lower_bound_error, 0.02, places=12)

    def test_the_worst_link_sets_a_floor_nothing_else_can_beat(self):
        stages = self.chain(("parse", 0.999), ("route", 0.999), ("review", 0.95))
        result = budget.compose(stages)
        self.assertEqual(result.worst.name, "review")
        self.assertAlmostEqual(result.floor_error, 0.05, places=12)
        self.assertGreater(result.point_error, result.floor_error)

    def test_headroom_ranks_the_dominant_stage_first(self):
        stages = self.chain(("parse", 0.999), ("route", 0.999), ("review", 0.95))
        gains = budget.headroom(stages)
        self.assertEqual(gains[0][0], "review")
        self.assertGreater(gains[0][1] / gains[1][1], 50.0)

    def test_perfecting_a_stage_removes_exactly_its_headroom(self):
        """Cross-check: recompose with the stage at 1.0 and compare."""
        stages = self.chain(("a", 0.9), ("b", 0.99))
        before = budget.compose(stages).point_error
        after = budget.compose(self.chain(("a", 1.0), ("b", 0.99))).point_error
        gains = dict(budget.headroom(stages))
        self.assertAlmostEqual(gains["a"], before - after, places=12)

    def test_headroom_skips_unmeasured_stages(self):
        gains = dict(budget.headroom(self.chain(("a", 0.9), ("b", None))))
        self.assertNotIn("b", gains)

    def test_a_dead_stage_is_worth_only_what_the_rest_of_the_chain_allows(self):
        """Perfecting a 0.0 stage leaves the other stages' losses in place."""
        gains = dict(budget.headroom(self.chain(("dead", 0.0), ("b", 0.9))))
        self.assertAlmostEqual(gains["dead"], 0.9, places=12)

    def test_nothing_is_worth_fixing_downstream_of_a_dead_stage(self):
        gains = dict(budget.headroom(self.chain(("dead", 0.0), ("b", 0.9))))
        self.assertAlmostEqual(gains["b"], 0.0, places=12)

    def test_an_empty_chain_is_refused(self):
        with self.assertRaises(ValueError) as caught:
            budget.compose([])
        self.assertIn("name the stages", str(caught.exception))

    def test_two_stages_may_not_share_a_name(self):
        with self.assertRaises(ValueError) as caught:
            budget.compose(self.chain(("a", 0.9), ("a", 0.8)))
        self.assertIn("appears twice", str(caught.exception))

    def test_a_probability_outside_the_unit_interval_is_refused(self):
        for bad in (-0.1, 1.5):
            with self.subTest(p=bad):
                with self.assertRaises(ValueError) as caught:
                    budget.Stage(name="a", p=bad)
                self.assertIn("not a probability", str(caught.exception))

    def test_a_flag_is_not_a_probability(self):
        with self.assertRaises(ValueError):
            budget.Stage(name="a", p=True)

    def test_an_anonymous_stage_is_refused(self):
        with self.assertRaises(ValueError) as caught:
            budget.Stage(name="   ", p=0.9)
        self.assertIn("cannot be fixed", str(caught.exception))


class BudgetParsingTests(unittest.TestCase):
    def test_a_question_mark_means_unmeasured(self):
        self.assertIsNone(budget.parse_stage("review:?").p)

    def test_a_number_is_read_as_the_rate(self):
        self.assertAlmostEqual(budget.parse_stage("review:0.95").p, 0.95, places=12)

    def test_a_stage_without_a_colon_is_refused(self):
        with self.assertRaises(ValueError) as caught:
            budget.parse_stage("review")
        self.assertIn("name:p", str(caught.exception))

    def test_a_blank_value_is_not_silently_unmeasured(self):
        """An empty value is a typo, not a declaration of ignorance."""
        with self.assertRaises(ValueError) as caught:
            budget.parse_stage("review:")
        self.assertIn("neither a probability", str(caught.exception))


class WilsonIntervalTests(unittest.TestCase):
    """Checked against the published reference value, not against itself."""

    def test_one_in_twenty_matches_the_standard_reference(self):
        interval = calibrate.wilson(1, 20)
        self.assertAlmostEqual(interval.lo, 0.0089, places=4)
        self.assertAlmostEqual(interval.hi, 0.2361, places=4)

    def test_the_point_estimate_lies_inside_the_interval(self):
        for k, n in ((1, 20), (7, 120), (50, 100), (0, 30), (30, 30)):
            with self.subTest(k=k, n=n):
                interval = calibrate.wilson(k, n)
                self.assertLessEqual(interval.lo, interval.point)
                self.assertLessEqual(interval.point, interval.hi)

    def test_the_interval_is_reported_at_ninety_five_percent(self):
        self.assertAlmostEqual(calibrate.wilson(1, 20).confidence, 0.95, places=4)

    def test_a_clean_run_never_yields_a_zero_upper_bound(self):
        """The whole point. The normal approximation gives 0 here and is wrong."""
        for n in (1, 10, 100, 10_000):
            with self.subTest(n=n):
                interval = calibrate.wilson(0, n)
                self.assertEqual(interval.point, 0.0)
                self.assertGreater(interval.hi, 0.0)

    def test_the_skill_table_is_the_tool_s_output(self):
        for n, expected in ((10, 0.2775), (30, 0.1135), (100, 0.0370), (300, 0.0126)):
            with self.subTest(n=n):
                self.assertAlmostEqual(calibrate.wilson(0, n).hi, expected, places=4)

    def test_the_bound_tightens_monotonically_with_evidence(self):
        previous = 1.0
        for n in (1, 10, 30, 100, 300, 1000):
            current = calibrate.wilson(0, n).hi
            with self.subTest(n=n):
                self.assertLess(current, previous)
            previous = current

    def test_the_rule_of_three_approximates_the_exact_bound(self):
        for n in (30, 100, 300, 1000):
            with self.subTest(n=n):
                self.assertAlmostEqual(
                    calibrate.rule_of_three(n), calibrate.wilson(0, n).hi, delta=0.02
                )

    def test_impossible_counts_are_refused(self):
        """Pinned by message, not by type.

        Dropping the `k <= n` half of the guard let 5/3 through to
        `math.sqrt` of a negative number -- which also raises ValueError, so
        a bare assertRaises passed and the mutant lived. A crash downstream
        is not the guard doing its job.
        """
        cases = (
            ((5, 3), "is not between 0 and n"),
            ((-1, 10), "is not between 0 and n"),
            ((0, 0), "n must be positive"),
            ((0, -5), "n must be positive"),
        )
        for (k, n), expected in cases:
            with self.subTest(k=k, n=n):
                with self.assertRaises(ValueError) as caught:
                    calibrate.wilson(k, n)
                self.assertIn(expected, str(caught.exception))

    def test_a_flag_is_not_a_count(self):
        with self.assertRaises(ValueError) as caught:
            calibrate.wilson(True, 10)
        self.assertIn("not flags", str(caught.exception))


class CleanRunSizingTests(unittest.TestCase):
    def test_it_returns_the_smallest_sufficient_run(self):
        """Smallest, not merely sufficient: n-1 must fail the ceiling."""
        for ceiling in (0.10, 0.05, 0.01):
            with self.subTest(ceiling=ceiling):
                n = calibrate.clean_runs_for(ceiling)
                self.assertLess(calibrate.wilson(0, n).hi, ceiling)
                self.assertGreaterEqual(calibrate.wilson(0, n - 1).hi, ceiling)

    def test_the_five_percent_claim_costs_seventy_three_clean_cases(self):
        self.assertEqual(calibrate.clean_runs_for(0.05), 73)

    def test_thirty_clean_cases_do_not_support_a_five_percent_claim(self):
        self.assertGreater(calibrate.wilson(0, 30).hi, 0.05)

    def test_a_ceiling_outside_the_unit_interval_is_refused(self):
        for bad in (0.0, 1.0, -0.2, 3.0):
            with self.subTest(ceiling=bad):
                with self.assertRaises(ValueError):
                    calibrate.clean_runs_for(bad)


class ExitCodesGateTests(unittest.TestCase):
    """Both tools are meant to drop into a gate, so exit codes must mean something."""

    def test_budget_misses_a_target_with_a_nonzero_code(self):
        argv = ["a:0.9", "--target", "0.01"]
        self.assertEqual(budget.main(argv), 1)

    def test_budget_meets_a_target_with_zero(self):
        self.assertEqual(budget.main(["a:0.999", "--target", "0.01"]), 0)

    def test_budget_refuses_to_compare_an_unmeasured_chain(self):
        self.assertEqual(budget.main(["a:0.999", "b:?", "--target", "0.5"]), 1)

    def test_calibrate_rejects_an_unsupported_claim(self):
        self.assertEqual(
            calibrate.main(["--observed", "0/30", "--ceiling", "0.05"]), 1
        )

    def test_calibrate_accepts_a_supported_claim(self):
        self.assertEqual(
            calibrate.main(["--observed", "0/100", "--ceiling", "0.05"]), 0
        )

    def test_calibrate_names_the_run_length_a_claim_would_need(self):
        text = self.captured(
            calibrate.main, ["--observed", "0/30", "--ceiling", "0.05"]
        )
        self.assertIn("73 clean cases", text)

    def test_an_unreachable_target_is_named_as_unreachable(self):
        """Distinct from 'missed'. Missed invites more effort; unreachable
        says the effort cannot work, which is different advice."""
        text = self.captured(
            budget.main, ["parse:0.999", "review:0.95", "--target", "0.02"]
        )
        self.assertIn("UNREACHABLE", text)
        self.assertIn("review", text)

    def test_a_merely_missed_target_is_not_called_unreachable(self):
        text = self.captured(
            budget.main, ["a:0.99", "b:0.99", "--target", "0.015"]
        )
        self.assertIn("MISSES", text)
        self.assertNotIn("UNREACHABLE", text)

    def captured(self, function, argv):
        import contextlib
        import io

        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            function(argv)
        return stream.getvalue()


if __name__ == "__main__":
    unittest.main()
