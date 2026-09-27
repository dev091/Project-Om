"""Self-improvement track: does quantum-inspired annealing beat classical, here?

The same discipline as `src/trimurti/selfimprove.py`, applied to the
optimiser the brain would use for combinatorial search:

    ledger -> plan (proposer sees history only)
      -> every candidate scored on fresh DEV instances at the SAME budget
      -> the best is chosen on dev
      -> baseline and chosen scored ONCE on fresh SEALED holdout instances
      -> RETAIN only if the chosen's success lower bound clears the
         baseline's upper bound (Wilson 95%); else REJECT or NO_CHANGE

The question it answers is empirical and local: on planted frustrated-loop
instances of this size, at this budget of spin updates, does SQA find the
ground state more often than SA? "Quantum-inspired is better" is never
assumed; it is either retained on a holdout or it is not.

Every run seed is shared across candidates (common random numbers), so a
difference between two candidates is a difference in the algorithm, not in
the luck of the draw.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Callable, Iterable, Sequence

from src.council.panel import wilson_bounds
from src.quantum.anneal import SA, SQA, Ising, Replicas, planted_instance
from src.trimurti.selfimprove import Decision

__all__ = [
    "BENCH",
    "baseline_for",
    "QuantumProposer",
    "advance",
    "annealer_from_spec",
    "champion",
    "default_candidates",
    "next_cycle",
    "run_cycle",
    "seeds_for",
    "verify_ledger",
]


@dataclass(frozen=True)
class Bench:
    """Declared before any cycle ran. The loop cannot change it."""

    side: int = 8
    loops: int = 48
    sweeps_equivalent: int = 100  # budget = sweeps_equivalent * side**2 updates
    dev_instances: int = 40
    holdout_instances: int = 80
    restarts: int = 4

    @property
    def n(self) -> int:
        return self.side * self.side

    @property
    def budget(self) -> int:
        return self.sweeps_equivalent * self.n

    def cases(self, seed: int, count: int) -> list[tuple[Ising, list[int]]]:
        rng = random.Random(seed)
        out = []
        for _ in range(count):
            inst_seed = int(rng.random() * 2 ** 53)
            runs = [int(rng.random() * 2 ** 53) for _ in range(self.restarts)]
            out.append((planted_instance(self.side, self.loops, inst_seed), runs))
        return out


BENCH = Bench()

def seeds_for(n: int) -> tuple[int, int]:
    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
        raise ValueError("cycle numbers start at 1")

    def derive(tag: str) -> int:
        digest = hashlib.sha256(f"OM-QANNEAL|{tag}|{n}".encode()).digest()
        return int.from_bytes(digest[:8], "big")

    return derive("dev"), derive("holdout")


_FAMILIES = {"sa": SA, "sqa": SQA, "replicas": Replicas}
QUANTUM_INSPIRED = frozenset({"sqa"})


def annealer_from_spec(spec: dict):
    if not isinstance(spec, dict) or spec.get("family") not in _FAMILIES:
        raise ValueError(f"unknown annealer spec: {spec!r}")
    params = {k: v for k, v in spec.items() if k != "family"}
    return _FAMILIES[spec["family"]](**params)


def _at_budget(alg, bench: Bench) -> bool:
    return alg.updates(bench.n) == bench.budget


def default_candidates(bench: Bench = BENCH) -> tuple:
    out: list = []
    for b0 in (0.05, 0.1, 0.3):
        for b1 in (2.0, 3.0, 5.0):
            out.append(SA(bench.sweeps_equivalent, b0, b1))
    for p in (2, 4, 5, 10):
        if bench.sweeps_equivalent % p:
            continue
        for beta in (2.0, 3.0, 5.0):
            for g0 in (1.0, 3.0):
                out.append(SQA(p, bench.sweeps_equivalent // p, beta, g0, 0.01))
            # The classical control for every SQA shape: same replicas,
            # same budget, no coupling.
            out.append(Replicas(p, bench.sweeps_equivalent // p, beta))
    return tuple(out)


@dataclass(frozen=True)
class Tally:
    successes: int
    runs: int

    @property
    def rate(self) -> float:
        return self.successes / self.runs

    @property
    def bounds(self) -> tuple[float, float]:
        return wilson_bounds(self.successes, self.runs)


def score(alg, cases: Sequence[tuple[Ising, list[int]]]) -> Tally:
    hits = runs = 0
    for instance, seeds in cases:
        for s in seeds:
            runs += 1
            hits += alg.run(instance, s) == instance.ground_energy
    return Tally(hits, runs)


@dataclass(frozen=True)
class QRecord:
    cycle_id: str
    date: str
    decision: Decision
    reason: str
    baseline: str
    baseline_spec: dict
    chosen: str | None
    chosen_spec: dict | None
    candidate_specs: tuple[dict, ...]
    plan_rationale: tuple[str, ...]
    holdout_passes: int
    dev_seed: int
    holdout_seed: int
    bench: dict
    baseline_dev: Tally
    chosen_dev: Tally | None
    baseline_holdout: Tally | None
    chosen_holdout: Tally | None
    dev_table: tuple[tuple[str, int, int], ...]
    # The best quantum-inspired and the best classical candidate on dev,
    # both scored on the same holdout whichever of them was chosen. Beating
    # a default SA is not beating classical annealing; this answers the
    # question the track exists for.
    best_quantum: str | None = None
    best_quantum_holdout: Tally | None = None
    best_classical: str | None = None
    best_classical_holdout: Tally | None = None
    verdict: str = "not_tested"
    limitations: tuple[str, ...] = field(default_factory=tuple)

    def to_json(self) -> str:
        data = asdict(self)
        data["decision"] = self.decision.value
        return json.dumps(data, sort_keys=True)


LIMITATIONS = (
    "Planted frustrated-loop instances on one grid size at one budget. A "
    "result here says nothing about other instance classes, sizes or budgets.",
    "SQA here is a classical Monte Carlo algorithm. A win for it is a win for "
    "a quantum-inspired classical method on a CPU, not evidence about "
    "quantum hardware.",
    "Candidates come from a rule-based proposer. No model proposed anything.",
    "One agent designed the benchmark, the grid and the rule; not independent "
    "corroboration. Seeds are public so every entry replays.",
)


def run_cycle(baseline, candidates: Iterable, dev_cases, holdout: Callable,
              *, cycle_id: str, date: str, dev_seed: int, holdout_seed: int,
              bench: Bench, plan_rationale: Sequence[str] = ()) -> QRecord:
    if not _at_budget(baseline, bench):
        raise ValueError(f"baseline {baseline.name} is not at the declared budget")
    pool, seen = [], {baseline.name}
    for c in candidates:
        if not _at_budget(c, bench):
            raise ValueError(
                f"{c.name} spends {c.updates(bench.n)} updates, not the "
                f"declared {bench.budget}; unequal budgets are not a comparison")
        if c.name not in seen:
            seen.add(c.name)
            pool.append(c)
    base_dev = score(baseline, dev_cases)
    scored = [(c, score(c, dev_cases)) for c in pool]
    common = dict(
        cycle_id=cycle_id, date=date, baseline=baseline.name,
        baseline_spec=baseline.spec, candidate_specs=tuple(c.spec for c in pool),
        plan_rationale=tuple(plan_rationale), dev_seed=dev_seed,
        holdout_seed=holdout_seed, bench=asdict(bench), baseline_dev=base_dev,
        dev_table=tuple((c.name, t.successes, t.runs) for c, t in scored),
        limitations=LIMITATIONS,
    )
    if not scored:
        return QRecord(decision=Decision.NO_CHANGE, reason="no candidates",
                       chosen=None, chosen_spec=None, holdout_passes=0,
                       chosen_dev=None, baseline_holdout=None,
                       chosen_holdout=None, **common)
    best, best_dev = scored[0]
    for c, t in scored[1:]:
        if t.successes > best_dev.successes:
            best, best_dev = c, t
    if best_dev.successes <= base_dev.successes:
        return QRecord(decision=Decision.NO_CHANGE, chosen=best.name,
                       chosen_spec=best.spec, holdout_passes=0,
                       chosen_dev=best_dev, baseline_holdout=None,
                       chosen_holdout=None,
                       reason="no candidate found the ground state more often "
                              "than the baseline on dev", **common)
    held = holdout()
    base_hold, best_hold = score(baseline, held), score(best, held)
    # Both champions of the comparison were fixed on dev, before the
    # holdout opened, exactly like `best`. Ties go to the earlier entry.
    entrants = [(baseline, base_dev)] + scored
    cache = {baseline.name: base_hold, best.name: best_hold}

    def top(quantum: bool):
        pick = None
        for c, t in entrants:
            if (c.family in QUANTUM_INSPIRED) == quantum and \
                    (pick is None or t.successes > pick[1].successes):
                pick = (c, t)
        if pick is None:
            return None, None
        if pick[0].name not in cache:
            cache[pick[0].name] = score(pick[0], held)
        return pick[0].name, cache[pick[0].name]

    q_name, q_hold = top(True)
    c_name, c_hold = top(False)
    verdict = "not_tested"
    if q_hold is not None and c_hold is not None:
        if q_hold.bounds[0] > c_hold.bounds[1]:
            verdict = "quantum_inspired_ahead"
        elif c_hold.bounds[0] > q_hold.bounds[1]:
            verdict = "classical_ahead"
        else:
            verdict = "overlap"
    common.update(best_quantum=q_name, best_quantum_holdout=q_hold,
                  best_classical=c_name, best_classical_holdout=c_hold,
                  verdict=verdict)
    if best_hold.bounds[0] > base_hold.bounds[1]:
        decision = Decision.RETAIN
        reason = (f"on the sealed holdout, success lower bound "
                  f"{best_hold.bounds[0]:.4f} clears the baseline's upper bound "
                  f"{base_hold.bounds[1]:.4f}")
    else:
        decision = Decision.REJECT
        reason = (f"on the sealed holdout, success lower bound "
                  f"{best_hold.bounds[0]:.4f} does not clear the baseline's "
                  f"upper bound {base_hold.bounds[1]:.4f}")
    return QRecord(decision=decision, chosen=best.name, chosen_spec=best.spec,
                   holdout_passes=1, chosen_dev=best_dev,
                   baseline_holdout=base_hold, chosen_holdout=best_hold,
                   reason=reason, **common)


def baseline_for(bench: Bench) -> dict:
    """The classical default at the bench's budget: the first thing to beat."""
    return {"family": "sa", "sweeps": bench.sweeps_equivalent,
            "beta0": 0.1, "beta1": 3.0}


def champion(history: Sequence[dict], bench: Bench = BENCH) -> dict:
    for record in reversed(history):
        if record["decision"] == Decision.RETAIN.value:
            return record["chosen_spec"]
    return baseline_for(bench)


def _neighbours(spec: dict, bench: Bench) -> list:
    out: list = []
    if spec["family"] == "replicas":
        for fb in (0.75, 1.0, 1.5):
            out.append(Replicas(spec["slices"], spec["sweeps"],
                                round(spec["beta"] * fb, 6)))
        return out
    if spec["family"] == "sa":
        for f0 in (0.5, 1.0, 2.0):
            for f1 in (0.75, 1.0, 1.5):
                b0, b1 = round(spec["beta0"] * f0, 6), round(spec["beta1"] * f1, 6)
                if 0 < b0 <= b1:
                    out.append(SA(spec["sweeps"], b0, b1))
        return out
    for fb in (0.75, 1.0, 1.5):
        for fg in (0.5, 1.0, 2.0):
            out.append(SQA(spec["slices"], spec["sweeps"],
                           round(spec["beta"] * fb, 6),
                           max(round(spec["gamma0"] * fg, 6), spec["gamma1"]),
                           spec["gamma1"]))
    return out


class QuantumProposer:
    """Default grid plus the neighbourhood of last cycle's top three."""

    name = "quantum-proposer-v1"

    def plan(self, history: Sequence[dict], bench: Bench) -> tuple[tuple, tuple[str, ...]]:
        out = list(default_candidates(bench))
        notes: list[str] = []
        if history:
            last = history[-1]
            ranked = sorted(zip(last["dev_table"], last["candidate_specs"]),
                            key=lambda item: (-item[0][1], item[0][0]))[:3]
            for _, spec in ranked:
                out += _neighbours(spec, bench)
            if ranked:
                notes.append("refining around last cycle's top dev entries: "
                             + ", ".join(row[0] for row, _ in ranked))
        else:
            notes.append("first cycle: the declared default grid")
        return tuple(out), tuple(notes)


def next_cycle(history: Sequence[dict], date: str, bench: Bench = BENCH) -> QRecord:
    n = len(history) + 1
    candidates, notes = QuantumProposer().plan(history, bench)
    dev_seed, holdout_seed = seeds_for(n)
    return run_cycle(
        annealer_from_spec(champion(history, bench)), candidates,
        bench.cases(dev_seed, bench.dev_instances),
        lambda: bench.cases(holdout_seed, bench.holdout_instances),
        cycle_id=f"QANNEAL-{n:04d}", date=date, dev_seed=dev_seed,
        holdout_seed=holdout_seed, bench=bench, plan_rationale=notes)


def replay(record: dict, history: Sequence[dict], bench: Bench = BENCH) -> QRecord:
    n = len(history) + 1
    if record["cycle_id"] != f"QANNEAL-{n:04d}":
        raise ValueError(f"ledger entry {n} is {record['cycle_id']}")
    if (record["dev_seed"], record["holdout_seed"]) != seeds_for(n):
        raise ValueError(f"{record['cycle_id']} does not use its own seeds")
    if record["baseline_spec"] != champion(history, bench):
        raise ValueError(f"{record['cycle_id']} was not scored against the "
                         f"ledger's champion")
    if record["bench"] != asdict(bench):
        raise ValueError(f"{record['cycle_id']} used a different benchmark")
    return run_cycle(
        annealer_from_spec(record["baseline_spec"]),
        [annealer_from_spec(s) for s in record["candidate_specs"]],
        bench.cases(record["dev_seed"], bench.dev_instances),
        lambda: bench.cases(record["holdout_seed"], bench.holdout_instances),
        cycle_id=record["cycle_id"], date=record["date"],
        dev_seed=record["dev_seed"], holdout_seed=record["holdout_seed"],
        bench=bench, plan_rationale=record["plan_rationale"])


def _lines(path: Path) -> list[str]:
    if not path.exists():
        return []
    return [line for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()]


def verify_ledger(path: Path, bench: Bench = BENCH) -> int:
    history: list[dict] = []
    for line in _lines(path):
        record = json.loads(line)
        if replay(record, history, bench).to_json() != line:
            raise ValueError(
                f"{record['cycle_id']} does not reproduce from its own record")
        history.append(record)
    return len(history)


DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")


def advance(ledger: Path, out_dir: Path, date: str,
            bench: Bench = BENCH) -> QRecord | None:
    if not DATE_RE.fullmatch(date):
        raise ValueError(f"date must be YYYY-MM-DD, got {date!r}")
    history = [json.loads(line) for line in _lines(ledger)]
    if any(r["date"] == date for r in history):
        return None
    record = next_cycle(history, date, bench)
    ledger.parent.mkdir(parents=True, exist_ok=True)
    with ledger.open("a", encoding="utf-8") as handle:
        handle.write(record.to_json() + "\n")
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{record.cycle_id}.md").write_text(render(record), encoding="utf-8")
    history.append(json.loads(record.to_json()))
    (out_dir / "STATUS.md").write_text(render_status(history), encoding="utf-8")
    return record


def _fmt(t) -> str:
    if t is None:
        return "—"
    if isinstance(t, dict):
        t = Tally(**t)
    lo, hi = t.bounds
    return f"{t.successes}/{t.runs} = {t.rate:.2%} [{lo:.2%}, {hi:.2%}]"


VERDICTS = {
    "quantum_inspired_ahead": "quantum-inspired ahead (intervals separate)",
    "classical_ahead": "classical ahead (intervals separate)",
    "overlap": "no separable difference (intervals overlap)",
    "not_tested": "not tested (no holdout this cycle)",
}


def render(r: QRecord) -> str:
    lines = [
        f"# {r.cycle_id}", "", f"**Decision: {r.decision.value.upper()}**", "",
        f"Date: {r.date}",
        "Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, "
        "uncoupled replicas) annealing at equal budget",
        f"Reason: {r.reason}", "",
        f"Baseline `{r.baseline}` · chosen `{r.chosen}` · "
        f"{len(r.candidate_specs)} candidates · budget "
        f"{r.bench['sweeps_equivalent'] * r.bench['side'] ** 2} spin updates "
        f"per run · holdout passes: {r.holdout_passes}", "",
        "## Plan", "",
    ]
    lines += [f"- {x}" for x in r.plan_rationale]
    lines += [
        "", "| | ground state found |", "|---|---|",
        f"| baseline, dev | {_fmt(r.baseline_dev)} |",
        f"| chosen, dev | {_fmt(r.chosen_dev)} |",
        f"| baseline, **holdout** | {_fmt(r.baseline_holdout)} |",
        f"| chosen, **holdout** | {_fmt(r.chosen_holdout)} |",
        f"| best quantum-inspired on dev `{r.best_quantum}`, **holdout** | "
        f"{_fmt(r.best_quantum_holdout)} |",
        f"| best classical on dev `{r.best_classical}`, **holdout** | "
        f"{_fmt(r.best_classical_holdout)} |", "",
        f"Quantum-inspired vs classical on the holdout: **{VERDICTS[r.verdict]}**",
        "",
        "Intervals are Wilson, 95%. Evidence grade: Demonstrated on the "
        "declared planted benchmark only.", "", "## Limitations", "",
    ]
    lines += [f"- {x}" for x in r.limitations]
    return "\n".join(lines) + "\n"


def render_status(history: Sequence[dict]) -> str:
    champ = annealer_from_spec(champion(history))
    lines = [
        "# Quantum-inspired annealing ledger status", "",
        "Generated by `python -m src.quantum.improve`. `verify` replays every entry.",
        "", f"Champion: `{champ.name}` ({'quantum-inspired' if champ.family in QUANTUM_INSPIRED else 'classical'})",
        "", "| cycle | date | decision | dev pick | dev pick holdout "
        "| best quantum-inspired holdout | best classical holdout "
        "| quantum-inspired vs classical |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in history:
        lines.append(f"| {r['cycle_id']} | {r['date']} | {r['decision'].upper()} "
                     f"| `{r['chosen']}` | {_fmt(r.get('chosen_holdout'))} | "
                     f"{_fmt(r.get('best_quantum_holdout'))} | "
                     f"{_fmt(r.get('best_classical_holdout'))} | "
                     f"{VERDICTS[r['verdict']]} |")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m src.quantum.improve")
    parser.add_argument("--ledger", type=Path,
                        default=Path("research/improvement/quantum/ledger.jsonl"))
    parser.add_argument("--out", type=Path,
                        default=Path("research/improvement/quantum"))
    sub = parser.add_subparsers(dest="command", required=True)
    step = sub.add_parser("advance")
    step.add_argument("date")
    sub.add_parser("verify")
    args = parser.parse_args(argv)
    if args.command == "verify":
        print(f"{verify_ledger(args.ledger)} ledger entries reproduce from "
              "their own records")
        return 0
    record = advance(args.ledger, args.out, args.date)
    if record is None:
        print(f"a cycle for {args.date} is already in the ledger; append-only")
        return 0
    print(render(record), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
