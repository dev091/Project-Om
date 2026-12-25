# QANNEAL-0079

**Decision: REJECT**

Date: 2026-12-25
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.4827 does not clear the baseline's upper bound 0.5852

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `sqa(P=4,sweeps=25,beta=2.53125,G=24->0.01)` · 63 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: replicas(P=4,sweeps=25,beta=3), sqa(P=4,sweeps=25,beta=2.53125,G=12->0.01), sqa(P=4,sweeps=25,beta=3,G=6->0.01)

| | ground state found |
|---|---|
| baseline, dev | 95/160 = 59.38% [51.63%, 66.68%] |
| chosen, dev | 99/160 = 61.88% [54.15%, 69.04%] |
| baseline, **holdout** | 170/320 = 53.12% [47.65%, 58.52%] |
| chosen, **holdout** | 172/320 = 53.75% [48.27%, 59.14%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=2.53125,G=24->0.01)`, **holdout** | 172/320 = 53.75% [48.27%, 59.14%] |
| best classical on dev `replicas(P=5,sweeps=20,beta=3)`, **holdout** | 170/320 = 53.12% [47.65%, 58.52%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
