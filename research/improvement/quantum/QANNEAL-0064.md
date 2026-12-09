# QANNEAL-0064

**Decision: REJECT**

Date: 2026-12-09
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.4921 does not clear the baseline's upper bound 0.5852

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `replicas(P=4,sweeps=25,beta=2.25)` · 58 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: sa(sweeps=100,b=0.3->0.84375), replicas(P=4,sweeps=25,beta=3), sa(sweeps=100,b=0.6->0.632812)

| | ground state found |
|---|---|
| baseline, dev | 81/160 = 50.62% [42.95%, 58.27%] |
| chosen, dev | 100/160 = 62.50% [54.79%, 69.63%] |
| baseline, **holdout** | 170/320 = 53.12% [47.65%, 58.52%] |
| chosen, **holdout** | 175/320 = 54.69% [49.21%, 60.05%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=3,G=3->0.01)`, **holdout** | 161/320 = 50.31% [44.86%, 55.75%] |
| best classical on dev `replicas(P=4,sweeps=25,beta=2.25)`, **holdout** | 175/320 = 54.69% [49.21%, 60.05%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
