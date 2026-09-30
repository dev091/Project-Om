# QANNEAL-0004

**Decision: REJECT**

Date: 2026-09-30
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.5140 does not clear the baseline's upper bound 0.6127

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `replicas(P=5,sweeps=20,beta=3.75)` · 51 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: replicas(P=4,sweeps=25,beta=3), replicas(P=4,sweeps=25,beta=3.375), replicas(P=5,sweeps=20,beta=5)

| | ground state found |
|---|---|
| baseline, dev | 86/160 = 53.75% [46.03%, 61.30%] |
| chosen, dev | 88/160 = 55.00% [47.26%, 62.50%] |
| baseline, **holdout** | 179/320 = 55.94% [50.46%, 61.27%] |
| chosen, **holdout** | 182/320 = 56.88% [51.40%, 62.19%] |
| best quantum-inspired on dev `sqa(P=5,sweeps=20,beta=5,G=3->0.01)`, **holdout** | 163/320 = 50.94% [45.48%, 56.37%] |
| best classical on dev `replicas(P=5,sweeps=20,beta=3.75)`, **holdout** | 182/320 = 56.88% [51.40%, 62.19%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
