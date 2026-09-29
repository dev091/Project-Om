"""The measured self-improvement loop: the evaluator must be stronger than
the generator, and the loop must keep running without being asked.

What these tests hold:

- the baseline is the production rule, not a paraphrase of it;
- the holdout is touched once, after every dev score, or not at all;
- a candidate is retained only when its gain survives both intervals;
- the proposer learns only from spent evidence, and only ever gets stricter;
- the ledger is append-only and every entry replays from its own record;
- cycle 1's REJECT stays a REJECT.
"""

import io
import json
import math
import random
import tempfile
import unittest
from contextlib import redirect_stdout
from decimal import Decimal
from pathlib import Path

from src.trimurti.selfimprove import (
    RULE,
    AcceptanceRule,
    Decision,
    DriftBenchmark,
    MannKendallDetector,
    MonotonicDetector,
    RefiningProposer,
    Score,
    SlopeTDetector,
    advance,
    champion,
    cycle_0001,
    default_candidates,
    detector_from_spec,
    main,
    next_cycle,
    read_ledger,
    render_status,
    run_cycle,
    score_detector,
    seeds_for,
    verify_ledger,
)
from src.vishnu.memory import DriftVerdict, VerificationHistory


# Cases whose category is written into the first value, so a fake detector
# can be told exactly which categories to flag.
def cases(n_drift_a, n_drift_b, n_stable_a, n_stable_b):
    out = []
    out += [([1.0], True)] * n_drift_a
    out += [([2.0], True)] * n_drift_b
    out += [([3.0], False)] * n_stable_a
    out += [([4.0], False)] * n_stable_b
    return out


class Fake:
    def __init__(self, name, flag_codes, log=None):
        self.name = name
        self.spec = {"family": "fake", "name": name}
        self.codes = set(flag_codes)
        self.log = log

    def flags(self, series):
        if self.log is not None:
            self.log.append(("score", self.name))
        return series[0] in self.codes


def fake_cycle(baseline, candidates, dev, held, rule=RULE, margin=0.0, log=None):
    calls = []

    def holdout():
        calls.append(1)
        if log is not None:
            log.append(("holdout", None))
        return held

    record = run_cycle(
        baseline, candidates, dev, holdout, rule,
        cycle_id="T", improvement_kind="test", dev_seed=1, holdout_seed=2,
        benchmark={}, dev_margin=margin,
    )
    return record, len(calls)


class BaselineIsProduction(unittest.TestCase):
    def test_monotonic_three_equals_vishnu_drift_on_random_series(self):
        rng = random.Random(4)
        disagreements = 0
        approaching = 0
        for trial in range(3000):
            values = [round(rng.random(), 1) for _ in range(rng.randint(3, 6))]
            history = VerificationHistory()
            for i, v in enumerate(values):
                history.record("s", "k", Decimal(str(v)), Decimal("2"), f"t{i}")
            vishnu = history.drift("s", "k") is DriftVerdict.APPROACHING
            approaching += vishnu
            if vishnu != MonotonicDetector(3).flags(values):
                disagreements += 1
        self.assertEqual(disagreements, 0)
        # The comparison is only worth something if both outcomes occurred;
        # ties (rounded to one decimal) exercise the non-strict steps.
        self.assertGreater(approaching, 100)
        self.assertLess(approaching, 2900)

    def test_cycle_starts_from_the_production_spec(self):
        self.assertEqual(champion([]), {"family": "monotonic", "window": 3})


class Detectors(unittest.TestCase):
    def test_slope_flags_a_rise_that_one_noisy_step_hides_from_monotonic(self):
        series = [0.0, 1.0, 2.0, 1.9, 4.0, 5.0]
        self.assertTrue(SlopeTDetector(6, 2.0).flags(series))
        self.assertFalse(MonotonicDetector(6).flags(series))

    def test_slope_ignores_flat_and_falling(self):
        self.assertFalse(SlopeTDetector(4, 1.5).flags([1.0, 1.0, 1.0, 1.0]))
        self.assertFalse(SlopeTDetector(4, 1.5).flags([4.0, 3.0, 2.0, 1.0]))

    def test_slope_perfect_line_flags(self):
        self.assertTrue(SlopeTDetector(4, 3.5).flags([1.0, 2.0, 3.0, 4.0]))

    def test_slope_threshold_is_a_real_boundary(self):
        # slope 0.26, t = 2.1602 for this series; exact value checked below.
        series = [0.0, 0.5, 0.2, 0.9, 1.0]
        n, mt = 5, 2.0
        my = sum(series) / n
        sxx = sum((i - mt) ** 2 for i in range(n))
        b = sum((i - mt) * (v - my) for i, v in enumerate(series)) / sxx
        rss = sum((v - my - b * (i - mt)) ** 2 for i, v in enumerate(series))
        t = b / math.sqrt(rss / (n - 2) / sxx)
        self.assertTrue(SlopeTDetector(5, t - 1e-6).flags(series))
        self.assertFalse(SlopeTDetector(5, t + 1e-6).flags(series))

    def test_mann_kendall_statistic(self):
        rising = [1.0, 2.0, 3.0, 4.0, 5.0]  # S = 10, z = 9 / sqrt(50/3) = 2.2045
        self.assertTrue(MannKendallDetector(5, 2.2).flags(rising))
        self.assertFalse(MannKendallDetector(5, 2.21).flags(rising))
        self.assertFalse(MannKendallDetector(5, 0.1).flags(rising[::-1]))
        self.assertFalse(MannKendallDetector(5, 0.1).flags([1.0] * 5))

    def test_mann_kendall_is_rank_based(self):
        a = [1.0, 2.0, 3.0, 4.0, 5.0]
        b = [1.0, 2.0, 3.0, 4.0, 5000.0]
        for t in (1.0, 2.0, 2.2):
            self.assertEqual(MannKendallDetector(5, t).flags(a),
                             MannKendallDetector(5, t).flags(b))

    def test_short_series_never_flag(self):
        for d in (MonotonicDetector(4), SlopeTDetector(5, 1.0),
                  MannKendallDetector(5, 1.0)):
            self.assertFalse(d.flags([1.0, 2.0, 3.0]))

    def test_constructors_refuse_bad_parameters(self):
        for bad in (lambda: MonotonicDetector(2), lambda: MonotonicDetector(True),
                    lambda: MonotonicDetector(3.0),
                    lambda: SlopeTDetector(3, 2.0), lambda: SlopeTDetector(True, 2.0),
                    lambda: SlopeTDetector(5.0, 2.0), lambda: MannKendallDetector(5.0, 2.0),
                    lambda: SlopeTDetector(5, 0), lambda: SlopeTDetector(5, True),
                    lambda: MannKendallDetector(3, 2.0),
                    lambda: MannKendallDetector(5, -1.0),
                    lambda: MannKendallDetector(5, True),
                    lambda: MannKendallDetector(False, 1.0)):
            with self.assertRaises(ValueError):
                bad()

    def test_specs_round_trip(self):
        for d in default_candidates() + (MannKendallDetector(6, 2.5),):
            self.assertEqual(detector_from_spec(d.spec).name, d.name)

    def test_unknown_spec_is_refused(self):
        for spec in ({"family": "oracle"}, {"window": 3}, "monotonic", None):
            with self.assertRaises(ValueError):
                detector_from_spec(spec)


class Benchmark(unittest.TestCase):
    def test_deterministic_and_labelled(self):
        bench = DriftBenchmark(n_each=50)
        a, b = bench.generate(9), bench.generate(9)
        self.assertEqual(a, b)
        self.assertNotEqual(a, bench.generate(10))
        self.assertEqual(sum(1 for _, drift in a if drift), 50)
        self.assertEqual(sum(1 for _, drift in a if not drift), 50)
        self.assertTrue(all(len(s) == bench.length for s, _ in a))

    def test_drifting_series_rise_on_average(self):
        bench = DriftBenchmark(n_each=400)
        rise = {True: 0.0, False: 0.0}
        for series, drift in bench.generate(3):
            rise[drift] += series[-1] - series[0]
        self.assertGreater(rise[True] / 400, 0.9)   # mean slope 0.15 x 9 steps
        self.assertLess(abs(rise[False] / 400), 0.1)

    def test_refuses_degenerate_benchmarks(self):
        for kwargs in ({"length": 3}, {"sigma": 0}, {"slope_lo": 0},
                       {"slope_lo": 0.3, "slope_hi": 0.2}, {"n_each": 0}):
            with self.assertRaises(ValueError):
                DriftBenchmark(**kwargs)


class Rule(unittest.TestCase):
    def test_eligibility_is_on_the_upper_bound_not_the_point_rate(self):
        # 0/60 has a point rate of zero and an upper bound of 6.02%.
        s = Score(detected=1, drifting=1, false_alarms=0, stable=60)
        self.assertFalse(AcceptanceRule(0.05).eligible(s))
        self.assertTrue(AcceptanceRule(0.07).eligible(s))

    def test_confirms_needs_intervals_to_separate(self):
        rule = AcceptanceRule(0.05)
        base = Score(500, 1000, 0, 1000)
        # 0.55 point rate, but its lower bound sits inside the baseline's.
        near = Score(550, 1000, 0, 1000)
        far = Score(600, 1000, 0, 1000)
        self.assertLess(near.tpr_bounds[0], base.tpr_bounds[1])
        self.assertFalse(rule.confirms(near, base))
        self.assertTrue(rule.confirms(far, base))

    def test_confirms_needs_eligibility(self):
        rule = AcceptanceRule(0.05)
        self.assertFalse(rule.confirms(Score(1000, 1000, 100, 1000),
                                       Score(0, 1000, 0, 1000)))

    def test_alpha_bounds(self):
        for alpha in (0, 1, -0.1, 1.5):
            with self.assertRaises(ValueError):
                AcceptanceRule(alpha)


class Cycle(unittest.TestCase):
    base = Fake("base", {1.0})          # catches half the drift, no alarms
    better = Fake("better", {1.0, 2.0})  # catches all drift, no alarms
    noisy = Fake("noisy", {1.0, 2.0, 3.0})

    def test_retain_when_the_gain_survives_the_holdout(self):
        data = cases(500, 500, 1000, 0)
        record, calls = fake_cycle(self.base, [self.better], data, data)
        self.assertIs(record.decision, Decision.RETAIN)
        self.assertEqual(calls, 1)
        self.assertEqual(record.holdout_passes, 1)
        self.assertEqual(record.chosen, "better")

    def test_reject_when_holdout_false_alarms_exceed_alpha(self):
        dev = cases(500, 500, 1000, 0)
        held = cases(500, 500, 900, 100)
        leaky = Fake("leaky", {1.0, 2.0, 4.0})
        record, calls = fake_cycle(self.base, [leaky], dev, held)
        self.assertIs(record.decision, Decision.REJECT)
        self.assertEqual(calls, 1)
        self.assertIn("false-alarm upper bound", record.reason)

    def test_reject_when_detection_gain_does_not_separate(self):
        dev = cases(500, 500, 1000, 0)
        held = cases(500, 5, 1000, 0)   # 505/505 vs 500/505: inside the interval
        record, _ = fake_cycle(self.base, [self.better], dev, held)
        self.assertIs(record.decision, Decision.REJECT)
        self.assertIn("does not clear", record.reason)

    def test_no_change_without_an_eligible_candidate_never_opens_holdout(self):
        data = cases(500, 500, 500, 500)
        record, calls = fake_cycle(self.base, [self.noisy], data, data)
        self.assertIs(record.decision, Decision.NO_CHANGE)
        self.assertEqual(calls, 0)
        self.assertIsNone(record.chosen)

    def test_no_change_when_baseline_is_not_beaten_never_opens_holdout(self):
        data = cases(500, 500, 1000, 0)
        worse = Fake("worse", set())
        record, calls = fake_cycle(self.base, [worse], data, data)
        self.assertIs(record.decision, Decision.NO_CHANGE)
        self.assertEqual(calls, 0)

    def test_holdout_is_opened_after_every_dev_score(self):
        log = []
        data = cases(500, 500, 1000, 0)
        cands = [Fake(f"c{i}", {1.0, 2.0}, log) for i in range(4)]
        fake_cycle(Fake("base", {1.0}, log), cands, data, data, log=log)
        first_holdout = log.index(("holdout", None))
        dev_scores = 5 * len(data)
        self.assertEqual(first_holdout, dev_scores)
        self.assertEqual(log.count(("holdout", None)), 1)

    def test_ties_go_to_the_earlier_simpler_entry(self):
        data = cases(500, 500, 1000, 0)
        first, second = Fake("first", {1.0, 2.0}), Fake("second", {1.0, 2.0})
        record, _ = fake_cycle(self.base, [first, second], data, data)
        self.assertEqual(record.chosen, "first")

    def test_baseline_and_duplicates_are_not_candidates(self):
        data = cases(500, 500, 1000, 0)
        record, _ = fake_cycle(self.base, [self.base, self.better, self.better],
                               data, data)
        self.assertEqual(record.candidates_evaluated, 1)

    def test_dev_margin_tightens_selection_only(self):
        # "leaky" has a dev FA upper bound of 4.63%: inside alpha, outside
        # alpha - 0.01. With the margin the safer "better" must be chosen.
        dev = cases(500, 500, 970, 30)
        leaky = Fake("leaky", {1.0, 2.0, 4.0})
        half = Fake("half", {2.0})
        without, _ = fake_cycle(self.base, [half, leaky], dev, dev)
        with_margin, _ = fake_cycle(self.base, [half, leaky], dev, dev, margin=0.01)
        self.assertEqual(without.chosen, "leaky")
        self.assertEqual(with_margin.chosen, "half")

    def test_dev_margin_is_validated(self):
        data = cases(5, 5, 5, 5)
        # False is 0 and True is 1: only False reaches the type check.
        for bad in (-0.01, 0.05, 0.2, True, False, "0"):
            with self.assertRaises(ValueError):
                fake_cycle(self.base, [], data, data, margin=bad)

    def test_rule_must_be_declared(self):
        data = cases(5, 5, 5, 5)
        with self.assertRaises(ValueError):
            run_cycle(self.base, [], data, lambda: data, 0.05, cycle_id="T",
                      improvement_kind="t", dev_seed=1, holdout_seed=2,
                      benchmark={})

    def test_scoring_needs_both_classes(self):
        with self.assertRaises(ValueError):
            score_detector(self.base, [([1.0], True)])


class CycleOne(unittest.TestCase):
    """The first cycle was reported as REJECT. It stays one."""

    @classmethod
    def setUpClass(cls):
        cls.record = cycle_0001()

    def test_is_a_reject_on_the_false_alarm_bound(self):
        r = self.record
        self.assertIs(r.decision, Decision.REJECT)
        self.assertEqual(r.chosen, "slope_t(w=10,t>2)")
        self.assertEqual((r.chosen_holdout.detected, r.chosen_holdout.false_alarms),
                         (1772, 96))
        self.assertEqual((r.baseline_holdout.detected,
                          r.baseline_holdout.false_alarms), (659, 346))
        self.assertGreater(r.chosen_holdout.fpr_bounds[1], 0.05)

    def test_uses_its_original_seeds(self):
        self.assertEqual(seeds_for(1), (20260927, 72906202))
        self.assertEqual((self.record.dev_seed, self.record.holdout_seed),
                         seeds_for(1))


class Seeds(unittest.TestCase):
    def test_fresh_and_fixed_per_cycle(self):
        seen = {seeds_for(n) for n in range(1, 50)}
        self.assertEqual(len(seen), 49)
        self.assertEqual(seeds_for(7), seeds_for(7))
        for n in range(1, 50):
            dev, held = seeds_for(n)
            self.assertNotEqual(dev, held)

    def test_refuses_non_cycles(self):
        for bad in (0, -1, True, 1.0):
            with self.assertRaises(ValueError):
                seeds_for(bad)


def spent(decision, dev_fa=0, held_fa=None, chosen=None, stable=2000):
    record = {"decision": decision, "chosen_spec": chosen,
              "chosen_dev": {"false_alarms": dev_fa, "stable": stable},
              "chosen_holdout": None, "candidate_specs": [], "dev_table": [],
              "baseline_dev": {"stable": stable}}
    if held_fa is not None:
        record["chosen_holdout"] = {"false_alarms": held_fa, "stable": stable}
    return record


class Proposer(unittest.TestCase):
    bench = DriftBenchmark()

    def plan(self, history):
        return RefiningProposer().plan(history, RULE, self.bench)

    def test_first_plan_is_the_declared_space(self):
        plan = self.plan([])
        self.assertEqual([d.name for d in plan.candidates],
                         [d.name for d in default_candidates()])
        self.assertEqual(plan.dev_margin, 0.0)

    def test_margin_is_the_observed_optimism(self):
        from src.council.panel import wilson_bounds
        plan = self.plan([spent("reject", dev_fa=68, held_fa=96)])
        gap = wilson_bounds(96, 2000)[1] - wilson_bounds(68, 2000)[1]
        self.assertAlmostEqual(plan.dev_margin, round(gap, 6))

    def test_margin_only_ratchets_up(self):
        big = spent("reject", dev_fa=68, held_fa=96)
        small = spent("reject", dev_fa=60, held_fa=62)
        pessimism = spent("reject", dev_fa=90, held_fa=40)
        self.assertEqual(self.plan([big, small, pessimism]).dev_margin,
                         self.plan([big]).dev_margin)

    def test_margin_is_capped_below_alpha(self):
        plan = self.plan([spent("reject", dev_fa=0, held_fa=1000)])
        self.assertEqual(plan.dev_margin, RULE.alpha / 2)

    def test_two_cycles_without_retain_unlock_the_next_family(self):
        def families(history):
            return {d.spec["family"] for d in self.plan(history).candidates}

        one = [spent("no_change")]
        two = one + [spent("no_change")]
        self.assertNotIn("mann_kendall", families(one))
        self.assertIn("mann_kendall", families(two))
        # Unlocked stays unlocked after a later RETAIN.
        self.assertIn("mann_kendall", families(two + [spent("retain")]))
        # A RETAIN in between resets the streak.
        self.assertNotIn("mann_kendall",
                         families([spent("no_change"), spent("retain"),
                                   spent("no_change")]))

    def test_refines_around_top_entries_that_pass_the_margin(self):
        good = SlopeTDetector(8, 2.0)
        leaky = SlopeTDetector(4, 1.5)
        last = spent("reject", dev_fa=68, held_fa=96)
        last["candidate_specs"] = [good.spec, leaky.spec]
        # leaky detects more, but 90/2000 has an upper bound (5.49%) above
        # the ceiling; only good's neighbourhood should be added.
        last["dev_table"] = [[good.name, 1500, 40], [leaky.name, 1900, 90]]
        names = {d.name for d in self.plan([last]).candidates}
        default = {d.name for d in default_candidates()}
        self.assertIn("slope_t(w=9,t>2.25)", names)
        self.assertIn("slope_t(w=7,t>2.5)", names)
        self.assertNotIn("slope_t(w=9,t>2.25)", default)
        self.assertNotIn("slope_t(w=3,t>1.75)", names)
        self.assertNotIn("slope_t(w=5,t>1.75)", names)

    def test_refines_around_the_top_three_not_just_the_best(self):
        top = [SlopeTDetector(8, 2.0), SlopeTDetector(6, 3.0),
               SlopeTDetector(5, 3.5), SlopeTDetector(10, 3.0)]
        last = spent("reject", dev_fa=68, held_fa=68)
        last["candidate_specs"] = [d.spec for d in top]
        last["dev_table"] = [[d.name, 1500 - 10 * i, 10]
                             for i, d in enumerate(top)]
        names = {d.name for d in self.plan([last]).candidates}
        self.assertIn("slope_t(w=6,t>3.75)", names)   # third
        self.assertNotIn("slope_t(w=9,t>3.25)", names)  # fourth

    def test_plan_never_receives_seeds(self):
        import inspect
        params = inspect.signature(RefiningProposer.plan).parameters
        self.assertEqual(list(params), ["self", "history", "rule", "bench"])

    def test_champion_is_last_retain(self):
        a = {"family": "slope_t", "window": 8, "threshold": 2.0}
        b = {"family": "slope_t", "window": 10, "threshold": 2.5}
        history = [spent("retain", chosen=a), spent("reject", chosen=b),
                   spent("no_change", chosen=b)]
        self.assertEqual(champion(history), a)
        self.assertEqual(champion(history + [spent("retain", chosen=b)]), b)


class Ledger(unittest.TestCase):
    """Real cycles, three of them, shared across the class."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dir = Path(cls.tmp.name)
        cls.ledger = cls.dir / "ledger.jsonl"
        cls.snapshots = []
        for day in ("2026-09-27", "2026-09-28", "2026-09-29"):
            advance(cls.ledger, cls.dir, day)
            cls.snapshots.append(cls.ledger.read_text(encoding="utf-8"))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_append_only(self):
        for earlier, later in zip(self.snapshots, self.snapshots[1:]):
            self.assertTrue(later.startswith(earlier))
            self.assertEqual(later.count("\n"), earlier.count("\n") + 1)

    def test_same_date_does_not_run_twice(self):
        before = self.ledger.read_text(encoding="utf-8")
        self.assertIsNone(advance(self.ledger, self.dir, "2026-09-28"))
        self.assertEqual(self.ledger.read_text(encoding="utf-8"), before)

    def test_refuses_malformed_dates(self):
        for bad in ("2026-9-28", "today", "2026-09-28x"):
            with self.assertRaises(ValueError):
                advance(self.ledger, self.dir, bad)

    def test_the_loop_learns_and_compounds(self):
        h = read_ledger(self.ledger)
        self.assertEqual([r["decision"] for r in h], ["reject", "retain", "no_change"])
        self.assertGreater(h[1]["dev_margin"], 0)          # learned from cycle 1
        self.assertEqual(h[2]["baseline_spec"], h[1]["chosen_spec"])  # compounds

    def test_reports_and_status_are_written(self):
        for n in (1, 2, 3):
            self.assertTrue((self.dir / f"SELFIMPROVE-{n:04d}.md").exists())
        self.assertEqual((self.dir / "STATUS.md").read_text(encoding="utf-8"),
                         render_status(read_ledger(self.ledger)))

    def test_verify_replays_every_entry(self):
        self.assertEqual(verify_ledger(self.ledger), 3)

    def tampered(self, index, edit):
        lines = self.ledger.read_text(encoding="utf-8").splitlines()
        record = json.loads(lines[index])
        edit(record)
        lines[index] = json.dumps(record, sort_keys=True)
        path = self.dir / "tampered.jsonl"
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return path

    def test_verify_catches_edited_scores(self):
        def edit(r):
            r["chosen_holdout"]["false_alarms"] -= 20
        with self.assertRaisesRegex(ValueError, "does not reproduce"):
            verify_ledger(self.tampered(0, edit))

    def test_verify_catches_relabelled_decision(self):
        def edit(r):
            r["decision"] = "retain"
        with self.assertRaisesRegex(ValueError, "does not reproduce"):
            verify_ledger(self.tampered(0, edit))

    def test_verify_catches_a_swapped_baseline(self):
        def edit(r):
            r["baseline_spec"] = {"family": "monotonic", "window": 3}
        with self.assertRaisesRegex(ValueError, "champion"):
            verify_ledger(self.tampered(2, edit))

    def test_verify_catches_chosen_seeds(self):
        def edit(r):
            r["holdout_seed"] += 1
        with self.assertRaisesRegex(ValueError, "own seeds"):
            verify_ledger(self.tampered(1, edit))

    def test_verify_catches_a_loosened_alpha(self):
        def edit(r):
            r["alpha"] = 0.06
        with self.assertRaisesRegex(ValueError, "alpha"):
            verify_ledger(self.tampered(0, edit))

    def test_verify_catches_a_dropped_entry(self):
        lines = self.ledger.read_text(encoding="utf-8").splitlines()
        path = self.dir / "dropped.jsonl"
        path.write_text(lines[0] + "\n" + lines[2] + "\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "entry 2"):
            verify_ledger(path)

    def test_cli(self):
        out = io.StringIO()
        with redirect_stdout(out):
            code = main(["--ledger", str(self.ledger), "--out", str(self.dir),
                         "verify"])
        self.assertEqual(code, 0)
        self.assertIn("3 ledger entries reproduce", out.getvalue())
        out = io.StringIO()
        with redirect_stdout(out):
            main(["--ledger", str(self.ledger), "--out", str(self.dir),
                  "advance", "2026-09-29"])
        self.assertIn("already in the ledger", out.getvalue())


class Saturation(unittest.TestCase):
    def test_reported_after_three_no_change(self):
        base = {"cycle_id": "X", "date": "d", "baseline": "b", "chosen": None,
                "chosen_holdout": None, "chosen_spec": None}
        three = [dict(base, decision="no_change")] * 3
        two = [dict(base, decision="reject")] + three[:2]
        self.assertIn("Saturated", render_status(three))
        self.assertNotIn("Saturated", render_status(two))


class NextCycleIsSelfContained(unittest.TestCase):
    def test_next_cycle_number_and_baseline_come_from_history(self):
        first = json.loads(cycle_0001().to_json())
        second = next_cycle([first], "2026-09-28")
        self.assertEqual(second.cycle_id, "SELFIMPROVE-0002")
        self.assertEqual((second.dev_seed, second.holdout_seed), seeds_for(2))
        self.assertEqual(second.baseline_spec, champion([first]))


if __name__ == "__main__":
    unittest.main()
