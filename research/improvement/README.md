# Self-improvement ledger

A loop that improves one of the brain's own rules, runs itself once a day,
and cannot fool itself about whether it improved.

Code: `src/trimurti/selfimprove.py`. Tests: `tests/test_selfimprove_loop.py`.
Runs in `.github/workflows/om-daily-cycle.yml`, after the daily cycle.

A second track with the same discipline lives in `quantum/`: quantum-inspired
vs classical annealing at equal budget (`src/quantum/improve.py`,
`docs/quantum-on-cpu.md`).

## One cycle

    ledger (every past cycle)
      -> proposer plans: candidate specs + dev margin        (sees history only)
      -> baseline = champion (last RETAIN, else production)  (proposer can't choose it)
      -> every candidate scored on a fresh DEV set
      -> one chosen: highest detection with dev false-alarm upper bound <= alpha - margin
      -> baseline and chosen scored ONCE on a fresh SEALED holdout
      -> RETAIN / REJECT / NO_CHANGE, appended to ledger.jsonl

Retained only when the chosen detector's detection **lower** bound clears the
baseline's **upper** bound on the holdout, and its false-alarm **upper** bound
is at or below alpha = 0.05. Wilson 95% intervals throughout.

## What the loop learns, and from what

| Lesson | Evidence it learns from | Direction |
|---|---|---|
| Dev margin: how optimistic "best of many on one sample" was | past cycles' chosen dev vs holdout false-alarm bound | ratchets up only |
| Where to search next | last cycle's top dev entries that pass the new margin | refines neighbourhood |
| When to widen the search | two consecutive cycles without a RETAIN | unlocks the next detector family |
| What to beat | the last RETAIN | champion compounds |

Everything it learns from a holdout is from a **spent** one. Each cycle gets a
holdout no earlier cycle has used.

## What it may not do

- Change the evaluator, the acceptance rule, alpha, or the benchmark. `verify`
  replays every entry and refuses a changed alpha, a swapped baseline, seeds
  other than the cycle's own, a dropped entry or an edited score.
- Edit `src/vishnu/memory.py`. A champion is a proposal with evidence;
  adopting it in production is a reviewed commit.
- Choose its own exam. When three cycles in a row find nothing, `STATUS.md`
  says **Saturated** and names what would move it: a harder declared
  benchmark, which is an evaluator decision.

## Limits, stated

- Benchmark: independent Gaussian noise, constructed labels. A win here is
  **Demonstrated on this benchmark only**; instrument noise may be
  autocorrelated or heavy-tailed.
- Seeds are public and derived from the cycle number, so every entry can be
  replayed. The holdout is sealed procedurally (the proposer never receives
  it), not cryptographically.
- The proposer is rule-based. No model proposed anything. A local model can
  replace it through the same `plan(history, rule, bench)` shape without the
  evaluator changing.
- One agent designed benchmark, proposer and rule. Not independent
  corroboration.

## Commands

    python -m src.trimurti.selfimprove verify          # replay every entry
    python -m src.trimurti.selfimprove advance YYYY-MM-DD
    python -m src.trimurti.selfimprove status
