# QANNEAL-0054

**Decision: REJECT**

Date: 2026-11-28
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.4610 does not clear the baseline's upper bound 0.5359

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `sqa(P=4,sweeps=25,beta=3,G=6->0.01)` · 56 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: replicas(P=4,sweeps=25,beta=3), replicas(P=4,sweeps=25,beta=2.25), sqa(P=4,sweeps=25,beta=3,G=3->0.01)

| | ground state found |
|---|---|
| baseline, dev | 77/160 = 48.12% [40.52%, 55.82%] |
| chosen, dev | 86/160 = 53.75% [46.03%, 61.30%] |
| baseline, **holdout** | 154/320 = 48.12% [42.71%, 53.59%] |
| chosen, **holdout** | 165/320 = 51.56% [46.10%, 56.99%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=3,G=6->0.01)`, **holdout** | 165/320 = 51.56% [46.10%, 56.99%] |
| best classical on dev `replicas(P=4,sweeps=25,beta=2.25)`, **holdout** | 170/320 = 53.12% [47.65%, 58.52%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
