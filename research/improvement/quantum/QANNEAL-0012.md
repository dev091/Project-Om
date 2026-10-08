# QANNEAL-0012

**Decision: REJECT**

Date: 2026-10-08
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.4579 does not clear the baseline's upper bound 0.6127

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `sqa(P=4,sweeps=25,beta=3,G=6->0.01)` · 57 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: sqa(P=4,sweeps=25,beta=3,G=6->0.01), sqa(P=4,sweeps=25,beta=3,G=3->0.01), replicas(P=4,sweeps=25,beta=3)

| | ground state found |
|---|---|
| baseline, dev | 76/160 = 47.50% [39.91%, 55.21%] |
| chosen, dev | 89/160 = 55.62% [47.88%, 63.10%] |
| baseline, **holdout** | 179/320 = 55.94% [50.46%, 61.27%] |
| chosen, **holdout** | 164/320 = 51.25% [45.79%, 56.68%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=3,G=6->0.01)`, **holdout** | 164/320 = 51.25% [45.79%, 56.68%] |
| best classical on dev `replicas(P=4,sweeps=25,beta=3)`, **holdout** | 174/320 = 54.37% [48.90%, 59.75%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
