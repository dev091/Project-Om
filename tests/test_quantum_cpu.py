"""CPU quantum toolkit: exact state-vector, MPS, and quantum-inspired annealing.

Each simulator is held to an independent check -- the MPS to the
state-vector, the planted ground energy to brute force -- and every claim of
advantage goes through a sealed holdout rather than being asserted.
"""

import json
import math
import random
import tempfile
import unittest
from pathlib import Path

from src.quantum.anneal import (
    SA, SQA, Ising, Replicas, brute_force, planted_instance,
)
from src.quantum.improve import (
    Bench,
    Tally,
    advance,
    baseline_for,
    annealer_from_spec,
    champion,
    default_candidates,
    run_cycle,
    seeds_for,
    verify_ledger,
)
from src.quantum.linalg import svd
from src.quantum.mps import MPS
from src.quantum.statevector import (
    CNOT, CZ, H, S, SWAP, T, X, Y, Z, StateVector, memory_bytes, rx, ry, rz,
)
from src.trimurti.selfimprove import Decision


def random_circuit(n, depth, seed, two_qubit=(CNOT, CZ, SWAP)):
    rng = random.Random(seed)
    ops = []
    for _ in range(depth):
        if rng.random() < 0.5:
            gate = rng.choice([H, X, Y, Z, S, T, rx(rng.random() * 6),
                               ry(rng.random() * 6), rz(rng.random() * 6)])
            ops.append((gate, (rng.randrange(n),)))
        else:
            ops.append((rng.choice(two_qubit), tuple(rng.sample(range(n), 2))))
    return ops


def distance(sv, mps):
    total = 0.0
    for i, a in enumerate(sv.amps):
        total += abs(a - mps.amplitude(i)) ** 2
    return math.sqrt(total)


class StateVectorTests(unittest.TestCase):
    def test_bell_state(self):
        s = StateVector(2).apply(H, 0).apply(CNOT, 0, 1)
        p = s.probabilities()
        self.assertAlmostEqual(p[0], 0.5)
        self.assertAlmostEqual(p[3], 0.5)
        self.assertAlmostEqual(s.expectation("ZZ"), 1.0)
        self.assertAlmostEqual(s.expectation("XX"), 1.0)
        self.assertAlmostEqual(s.expectation("YY"), -1.0)
        self.assertAlmostEqual(s.expectation("ZI"), 0.0)

    def test_y_expectation_sign(self):
        # S H |0> = |+i>, the +1 eigenstate of Y.
        self.assertAlmostEqual(StateVector(1).apply(H, 0).apply(S, 0)
                               .expectation("Y"), 1.0)

    def test_qubit_order_and_control(self):
        s = StateVector(2).apply(X, 0).apply(CNOT, 0, 1)
        self.assertAlmostEqual(s.probabilities()[0b11], 1.0)
        s = StateVector(2).apply(X, 0).apply(CNOT, 1, 0)
        self.assertAlmostEqual(s.probabilities()[0b01], 1.0)

    def test_norm_is_preserved(self):
        s = StateVector(5)
        for gate, qubits in random_circuit(5, 60, 1):
            s.apply(gate, *qubits)
        self.assertAlmostEqual(s.norm(), 1.0, places=12)

    def test_sampling_is_seeded_and_supported(self):
        s = StateVector(3).apply(H, 0).apply(CNOT, 0, 1).apply(CNOT, 1, 2)
        counts = s.sample(500, seed=3)
        self.assertEqual(set(counts), {0, 7})
        self.assertEqual(counts, s.sample(500, seed=3))
        self.assertGreater(min(counts.values()), 200)

    def test_refusals(self):
        with self.assertRaisesRegex(ValueError, "bytes"):
            StateVector(23)
        self.assertEqual(memory_bytes(20), 16 * 2 ** 20)
        s = StateVector(2)
        for bad in (lambda: s.apply(((1, 1), (0, 1)), 0),
                    lambda: s.apply(((1, 0), (0, 1.001)), 0),
                    lambda: s.apply(H, 2), lambda: s.apply(H, True),
                    lambda: s.apply(CNOT, 1, 1), lambda: s.apply(H, 0, 1, 1),
                    lambda: s.apply(H, 0, 1),
                    lambda: s.expectation("ZQ"), lambda: s.expectation("Z"),
                    lambda: s.sample(0, 1), lambda: StateVector(0),
                    lambda: StateVector(True)):
            with self.assertRaises(ValueError):
                bad()


class SVDTests(unittest.TestCase):
    def test_reconstructs_tall_wide_and_rank_deficient(self):
        rng = random.Random(2)
        shapes = [(4, 4), (6, 3), (3, 7), (8, 8), (1, 5), (5, 1)]
        for m, n in shapes:
            a = [[complex(rng.random() - .5, rng.random() - .5) for _ in range(n)]
                 for _ in range(m)]
            if m == 8:  # rank 2
                a = [[a[i % 2][j] * (i + 1) for j in range(n)] for i in range(m)]
            u, s, vh = svd(a)
            self.assertEqual(s, sorted(s, reverse=True))
            for i in range(m):
                for j in range(n):
                    rebuilt = sum(u[i][k] * s[k] * vh[k][j] for k in range(len(s)))
                    self.assertAlmostEqual(abs(rebuilt - a[i][j]), 0.0, places=12)
            for k in range(len(s)):
                if s[k] > 1e-9:
                    col = sum(abs(u[i][k]) ** 2 for i in range(m))
                    self.assertAlmostEqual(col, 1.0, places=12)
        u, s, vh = svd([[1, 1], [1, 1]])
        self.assertAlmostEqual(s[0], 2.0)
        self.assertAlmostEqual(s[1], 0.0)

    def test_refuses_ragged(self):
        for bad in ([], [[]], [[1, 2], [3]]):
            with self.assertRaises(ValueError):
                svd(bad)


class MPSTests(unittest.TestCase):
    def test_matches_state_vector_exactly_when_uncapped(self):
        for seed in range(4):
            sv, mp = StateVector(6), MPS(6, chi=64)
            for gate, qubits in random_circuit(6, 50, seed):
                sv.apply(gate, *qubits)
                mp.apply(gate, *qubits)
            self.assertLess(distance(sv, mp), 1e-10)
            self.assertLess(mp.distance_bound, 1e-6)

    def test_truncation_error_never_exceeds_the_reported_bound(self):
        for chi in (1, 2, 4, 8):
            sv, mp = StateVector(8), MPS(8, chi=chi)
            for gate, qubits in random_circuit(8, 70, 11, two_qubit=(CNOT,)):
                sv.apply(gate, *qubits)
                mp.apply(gate, *qubits)
            actual = distance(sv, mp)
            self.assertLessEqual(actual, mp.distance_bound + 1e-9)
            if chi <= 2:
                # The cap bit: something was dropped, and it was reported.
                self.assertGreater(actual, 0.1)
                self.assertGreater(mp.distance_bound, 0.1)
            self.assertLessEqual(max(mp.bond_dims), chi)

    def test_a_hundred_qubit_ghz_state_on_a_cpu(self):
        m = MPS(100, chi=4).apply(H, 0)
        for q in range(99):
            m.apply(CNOT, q, q + 1)
        self.assertEqual(set(m.bond_dims), {2})
        self.assertEqual(m.distance_bound, 0.0)
        counts = m.sample(200, seed=1)
        self.assertEqual(set(counts), {0, 2 ** 100 - 1})
        self.assertGreater(min(counts.values()), 70)
        self.assertLess(m.memory_amplitudes(), 1000)
        self.assertAlmostEqual(abs(m.amplitude(0)) ** 2, 0.5)

    def test_sampling_matches_probabilities(self):
        sv, mp = StateVector(4), MPS(4, chi=16)
        for gate, qubits in random_circuit(4, 30, 5):
            sv.apply(gate, *qubits)
            mp.apply(gate, *qubits)
        counts = mp.sample(4000, seed=2)
        for i, p in enumerate(sv.probabilities()):
            self.assertAlmostEqual(counts.get(i, 0) / 4000, p, delta=0.03)

    def test_sampling_is_right_wherever_the_centre_was_left(self):
        # The last gate leaves the orthogonality centre at the right end;
        # sampling from the left must still give the true marginals.
        sv, mp = StateVector(3), MPS(3, chi=8)
        for gate, q in ((ry(1.1), (0,)), (CNOT, (0, 1)), (ry(0.7), (2,)),
                        (ry(2.0), (1,)), (CNOT, (1, 2))):
            sv.apply(gate, *q)
            mp.apply(gate, *q)
        self.assertEqual(mp.center, 2)
        counts = mp.sample(6000, seed=4)
        for i, p in enumerate(sv.probabilities()):
            self.assertAlmostEqual(counts.get(i, 0) / 6000, p, delta=0.02)

    def test_refusals(self):
        m = MPS(3)
        for bad in (lambda: MPS(1), lambda: MPS(3, chi=0), lambda: MPS(3, chi=True),
                    lambda: MPS(2.0), lambda: m.apply(H, 3), lambda: m.apply(CNOT, 0, 0),
                    lambda: m.apply(((1, 0), (0, 2)), 0), lambda: m.amplitude(8),
                    lambda: m.sample(0, 1), lambda: m.apply(CNOT, 0, 1, 2)):
            with self.assertRaises(ValueError):
                bad()


class AnnealTests(unittest.TestCase):
    def test_planted_energy_is_the_true_minimum(self):
        for seed in range(8):
            inst = planted_instance(4, 6, seed)
            self.assertEqual(brute_force(inst), inst.ground_energy)

    def test_construction_checks_itself(self):
        # The planted configuration must reach the claimed energy; if the
        # construction were wrong, the instance is refused, not shipped.
        from unittest import mock
        with mock.patch.object(Ising, "energy", lambda self, s: 10 ** 6):
            with self.assertRaisesRegex(AssertionError, "planted"):
                planted_instance(4, 3, 1)

    def test_brute_force_on_a_hand_instance(self):
        frustrated = Ising(3, ((0, 1, 1), (1, 2, 1), (0, 2, -1)))
        self.assertEqual(brute_force(frustrated), -1)
        self.assertIsNone(frustrated.ground_energy)

    def test_both_annealers_solve_an_easy_instance(self):
        inst = planted_instance(4, 3, 1)
        self.assertEqual(SA(200).run(inst, 1), inst.ground_energy)
        self.assertEqual(SQA(4, 50).run(inst, 1), inst.ground_energy)

    def test_runs_are_reproducible(self):
        inst = planted_instance(6, 20, 4)
        for alg in (SA(20), SQA(4, 5)):
            self.assertEqual(alg.run(inst, 9), alg.run(inst, 9))

    def test_a_starved_annealer_can_miss(self):
        # One sweep cannot solve a dense instance reliably; a success rate
        # that is always 1 would mean the benchmark measures nothing.
        inst = planted_instance(8, 48, 2)
        hits = sum(SA(1).run(inst, s) == inst.ground_energy for s in range(20))
        self.assertLess(hits, 20)

    def test_replicas_follow_the_exact_transverse_field_correlation(self):
        # With no couplings, each spin's P replicas form an Ising ring with
        # coupling Jperp; its nearest-neighbour correlation is exact:
        # (t + t**(P-1)) / (1 + t**P), t = tanh(Jperp). A wrong sign, a wrong
        # Jperp or a non-ergodic update rule all miss it.
        p, beta = 8, 2.0
        for gamma in (0.3, 1.0):
            alg = SQA(p, 400, beta=beta, gamma0=gamma, gamma1=gamma)
            total, count = 0.0, 0
            for seed in range(30):
                _, reps = alg.anneal(Ising(10, ()), seed)
                for i in range(10):
                    for k in range(p):
                        total += reps[k][i] * reps[(k + 1) % p][i]
                    count += p
            t = math.tanh(0.5 * math.log(1 / math.tanh(beta * gamma / p)))
            exact = (t + t ** (p - 1)) / (1 + t ** p)
            self.assertAlmostEqual(total / count, exact, delta=0.04)

    def test_sa_climbs_out_of_local_minima(self):
        # A greedy descent solves 19 of these 40; SA must do clearly better.
        insts = [planted_instance(6, 24, 50 + i) for i in range(10)]
        hits = sum(SA(100).run(inst, s) == inst.ground_energy
                   for inst in insts for s in range(4))
        self.assertGreaterEqual(hits, 25)

    def test_replicas_are_uncoupled(self):
        # Adjacent replicas of a free spin are independent: correlation ~0.
        # Any coupling left in would pull it toward tanh(Jperp).
        total, count = 0.0, 0
        for seed in range(30):
            _, reps = Replicas(8, 50, 2.0).anneal(Ising(10, ()), seed)
            for i in range(10):
                for k in range(8):
                    total += reps[k][i] * reps[(k + 1) % 8][i]
                    count += 1
        self.assertLess(abs(total / count), 0.1)

    def test_replicas_control(self):
        inst = planted_instance(4, 3, 1)
        self.assertEqual(Replicas(4, 50).run(inst, 1), inst.ground_energy)
        self.assertEqual(Replicas(4, 5).run(inst, 3), Replicas(4, 5).run(inst, 3))
        self.assertEqual(Replicas(4, 25).updates(64), 6400)
        for bad in (lambda: Replicas(1, 5), lambda: Replicas(4, 0),
                    lambda: Replicas(4, 5, 0.0), lambda: Replicas(True, 5)):
            with self.assertRaises(ValueError):
                bad()

    def test_budget_accounting(self):
        self.assertEqual(SA(100).updates(64), 6400)
        self.assertEqual(SQA(4, 25).updates(64), 6400)

    def test_refusals(self):
        for bad in (lambda: SA(0), lambda: SA(10, 3.0, 1.0), lambda: SA(True),
                    lambda: SQA(1, 10), lambda: SQA(4, 0), lambda: SQA(4, 10, 0.0),
                    lambda: SQA(4, 10, 3.0, 0.01, 1.0), lambda: SQA(4, 10, 3.0, 1.0, 0.0),
                    lambda: planted_instance(2, 3, 1), lambda: planted_instance(4, 0, 1),
                    lambda: brute_force(planted_instance(5, 3, 1))):
            with self.assertRaises(ValueError):
                bad()


SMALL = Bench(side=4, loops=8, sweeps_equivalent=20, dev_instances=4,
              holdout_instances=6, restarts=2)


class Fixed:
    """An annealer whose success is set per instance index."""

    family = "sa"

    def __init__(self, name, wins, family="sa", budget=SMALL.budget):
        self.name, self.wins, self.family = name, wins, family
        self.spec = {"family": family, "name": name}
        self._budget = budget

    def updates(self, n):
        return self._budget

    def run(self, instance, seed):
        return instance.ground_energy if instance.n in self.wins else 0


def fixed_cases(n_good, n_bad, restarts=10, n_third=0):
    good = Ising(1, (), ground_energy=-1)
    bad = Ising(2, (), ground_energy=-1)
    third = Ising(3, (), ground_energy=-1)
    return [(good, list(range(restarts)))] * n_good + \
        [(bad, list(range(restarts)))] * n_bad + \
        [(third, list(range(restarts)))] * n_third


class ImproveCycleTests(unittest.TestCase):
    def cycle(self, baseline, cands, dev, held):
        calls = []

        def holdout():
            calls.append(1)
            return held
        record = run_cycle(baseline, cands, dev, holdout, cycle_id="T", date="d",
                           dev_seed=1, holdout_seed=2, bench=SMALL)
        return record, len(calls)

    def test_retain_and_tuned_classical_rival(self):
        data = fixed_cases(20, 20)
        base = Fixed("base", set())
        sa_good = Fixed("sa_good", {1})
        sqa_best = Fixed("sqa_best", {1, 2}, family="sqa")
        record, calls = self.cycle(base, [sa_good, sqa_best], data, data)
        self.assertIs(record.decision, Decision.RETAIN)
        self.assertEqual(calls, 1)
        self.assertEqual(record.best_classical, "sa_good")
        self.assertEqual(record.best_quantum, "sqa_best")
        self.assertEqual(record.verdict, "quantum_inspired_ahead")

    def test_no_advantage_when_tuned_classical_keeps_up(self):
        data = fixed_cases(20, 20)
        base = Fixed("base", set())
        sa_good = Fixed("sa_good", {1, 2})
        sqa = Fixed("sqa", {1, 2}, family="sqa")
        record, _ = self.cycle(base, [sqa, sa_good], data, data)
        self.assertEqual(record.chosen, "sqa")  # tie goes to the earlier entry
        self.assertEqual(record.verdict, "overlap")

    def test_without_a_quantum_entrant_the_question_is_not_tested(self):
        data = fixed_cases(20, 20)
        record, _ = self.cycle(Fixed("base", set()), [Fixed("sa", {1})], data, data)
        self.assertIsNone(record.best_quantum)
        self.assertEqual(record.verdict, "not_tested")

    def test_classical_ahead_is_recorded_even_when_classical_is_chosen(self):
        data = fixed_cases(20, 20)
        record, _ = self.cycle(
            Fixed("base", set()),
            [Fixed("sqa", set(), family="sqa"), Fixed("rep", {1}, family="replicas")],
            data, data)
        self.assertEqual(record.chosen, "rep")
        self.assertEqual(record.best_quantum, "sqa")
        self.assertEqual(record.best_quantum_holdout.successes, 0)
        self.assertEqual(record.verdict, "classical_ahead")

    def test_reject_when_holdout_does_not_separate(self):
        dev = fixed_cases(20, 20)
        held = fixed_cases(0, 40)   # nobody solves anything here
        record, calls = self.cycle(Fixed("base", set()), [Fixed("c", {1})], dev, held)
        self.assertIs(record.decision, Decision.REJECT)
        self.assertEqual(calls, 1)

    def test_a_higher_rate_inside_the_intervals_is_not_retained(self):
        dev = fixed_cases(20, 20, n_third=10)
        held = fixed_cases(10, 29, n_third=1)   # 110/400 vs 100/400
        record, _ = self.cycle(Fixed("base", {1}), [Fixed("c", {1, 3})],
                               dev, held)
        self.assertGreater(record.chosen_holdout.rate, record.baseline_holdout.rate)
        self.assertIs(record.decision, Decision.REJECT)

    def test_advantage_needs_separation_not_a_higher_rate(self):
        dev = fixed_cases(20, 20, n_third=10)
        held = fixed_cases(10, 29, n_third=1)
        base = Fixed("base", set())
        rival = Fixed("rival", {1})
        sqa = Fixed("sqa", {1, 3}, family="sqa")
        record, _ = self.cycle(base, [rival, sqa], dev, held)
        self.assertEqual(record.chosen, "sqa")
        self.assertGreater(record.chosen_holdout.rate,
                           record.best_classical_holdout.rate)
        self.assertEqual(record.verdict, "overlap")

    def test_the_baseline_counts_as_a_classical_rival(self):
        data = fixed_cases(20, 20)
        record, _ = self.cycle(Fixed("base", {1}),
                               [Fixed("weak", set()), Fixed("sqa", {1, 2}, family="sqa")],
                               data, data)
        self.assertEqual(record.best_classical, "base")

    def test_rival_ties_go_to_the_earlier_entry(self):
        data = fixed_cases(20, 20)
        record, _ = self.cycle(
            Fixed("base", {1}),
            [Fixed("rep", {1}, family="replicas"),
             Fixed("sqa", {1, 2}, family="sqa")], data, data)
        self.assertEqual(record.best_classical, "base")

    def test_duplicates_and_the_baseline_are_scored_once(self):
        data = fixed_cases(2, 2)
        base, c = Fixed("base", set()), Fixed("c", {1})
        record, _ = self.cycle(base, [c, base, c], data, data)
        self.assertEqual(len(record.candidate_specs), 1)
        self.assertEqual(len(record.dev_table), 1)

    def test_no_change_never_opens_the_holdout(self):
        data = fixed_cases(20, 20)
        record, calls = self.cycle(Fixed("base", {1}), [Fixed("c", {1})], data, data)
        self.assertIs(record.decision, Decision.NO_CHANGE)
        self.assertEqual(calls, 0)
        record, calls = self.cycle(Fixed("base", {1}), [], data, data)
        self.assertIs(record.decision, Decision.NO_CHANGE)
        self.assertEqual(calls, 0)

    def test_unequal_budgets_are_refused(self):
        data = fixed_cases(2, 2)
        greedy = Fixed("greedy", {1, 2}, budget=SMALL.budget * 2)
        with self.assertRaisesRegex(ValueError, "unequal budgets"):
            self.cycle(Fixed("base", set()), [greedy], data, data)
        with self.assertRaisesRegex(ValueError, "baseline"):
            self.cycle(greedy, [], data, data)

    def test_default_grid_is_all_at_budget(self):
        for bench in (SMALL, Bench()):
            grid = default_candidates(bench)
            self.assertTrue(all(c.updates(bench.n) == bench.budget for c in grid))
            families = {c.family for c in grid}
            self.assertEqual(families, {"sa", "sqa", "replicas"})
            # Every SQA shape has its uncoupled classical control.
            shapes = {(c.slices, c.sweeps, c.beta) for c in grid if c.family == "sqa"}
            controls = {(c.slices, c.sweeps, c.beta) for c in grid
                        if c.family == "replicas"}
            self.assertEqual(shapes, controls)

    def test_specs_round_trip_and_unknown_refused(self):
        for c in default_candidates(SMALL):
            self.assertEqual(annealer_from_spec(c.spec).name, c.name)
        for bad in ({"family": "qpu"}, None, {"sweeps": 3}):
            with self.assertRaises(ValueError):
                annealer_from_spec(bad)

    def test_tally_bounds(self):
        lo, hi = Tally(0, 10).bounds
        self.assertEqual(lo, 0.0)
        self.assertGreater(hi, 0.27)

    def test_seeds_and_champion(self):
        self.assertEqual(len({seeds_for(n) for n in range(1, 30)}), 29)
        for bad in (0, True, 1.5):
            with self.assertRaises(ValueError):
                seeds_for(bad)
        self.assertEqual(champion([]), baseline_for(Bench()))
        self.assertEqual(champion([], SMALL)["sweeps"], 20)
        spec = {"family": "sqa", "slices": 4}
        self.assertEqual(champion([{"decision": "retain", "chosen_spec": spec},
                                   {"decision": "reject", "chosen_spec": {}}]),
                         spec)
        later = {"family": "sa", "sweeps": 7}
        self.assertEqual(champion([{"decision": "retain", "chosen_spec": spec},
                                   {"decision": "retain", "chosen_spec": later}]),
                         later)


class ImproveLedgerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dir = Path(cls.tmp.name)
        cls.ledger = cls.dir / "ledger.jsonl"
        cls.snapshots = []
        for day in ("2026-09-27", "2026-09-28"):
            advance(cls.ledger, cls.dir, day, SMALL)
            cls.snapshots.append(cls.ledger.read_text(encoding="utf-8"))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_append_only_and_one_per_date(self):
        self.assertTrue(self.snapshots[1].startswith(self.snapshots[0]))
        self.assertIsNone(advance(self.ledger, self.dir, "2026-09-28", SMALL))
        self.assertEqual(self.ledger.read_text(encoding="utf-8"), self.snapshots[1])
        with self.assertRaises(ValueError):
            advance(self.ledger, self.dir, "28 Sep", SMALL)

    def test_verify_replays(self):
        self.assertEqual(verify_ledger(self.ledger, SMALL), 2)

    def test_second_cycle_beats_the_champion_of_the_first(self):
        lines = [json.loads(x) for x in self.ledger.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(lines[1]["baseline_spec"], champion(lines[:1], SMALL))

    def tamper(self, index, edit):
        lines = self.ledger.read_text(encoding="utf-8").splitlines()
        record = json.loads(lines[index])
        edit(record)
        lines[index] = json.dumps(record, sort_keys=True)
        path = self.dir / "t.jsonl"
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return path

    def test_verify_catches_tampering(self):
        def relabel(r):
            r["decision"] = "retain" if r["decision"] != "retain" else "reject"

        def seeds(r):
            r["dev_seed"] += 1

        def bench(r):
            r["bench"]["sweeps_equivalent"] = 40

        def swap_baseline(r):
            r["baseline_spec"] = {"family": "sqa", "slices": 2, "sweeps": 10,
                                  "beta": 3.0, "gamma0": 3.0, "gamma1": 0.01}

        for edit, index, pattern in ((relabel, 0, "reproduce"), (seeds, 0, "seeds"),
                                     (bench, 1, "benchmark"),
                                     (swap_baseline, 0, "champion")):
            with self.assertRaisesRegex(ValueError, pattern):
                verify_ledger(self.tamper(index, edit), SMALL)

    def test_verify_catches_a_dropped_entry(self):
        lines = self.ledger.read_text(encoding="utf-8").splitlines()
        path = self.dir / "dropped.jsonl"
        path.write_text(lines[1] + "\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "ledger entry 1 is QANNEAL-0002"):
            verify_ledger(path, SMALL)

    def test_reports_written(self):
        self.assertTrue((self.dir / "QANNEAL-0001.md").exists())
        self.assertIn("QANNEAL-0002", (self.dir / "STATUS.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
