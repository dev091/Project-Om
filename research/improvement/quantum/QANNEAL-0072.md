# QANNEAL-0072

**Decision: REJECT**

Date: 2026-12-18
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.4425 does not clear the baseline's upper bound 0.5235

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `sqa(P=4,sweeps=25,beta=3,G=6->0.01)` · 62 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: sa(sweeps=100,b=0.3->2), sqa(P=4,sweeps=25,beta=3,G=12->0.01), replicas(P=4,sweeps=25,beta=3)

| | ground state found |
|---|---|
| baseline, dev | 96/160 = 60.00% [52.26%, 67.27%] |
| chosen, dev | 101/160 = 63.12% [55.42%, 70.21%] |
| baseline, **holdout** | 150/320 = 46.88% [41.48%, 52.35%] |
| chosen, **holdout** | 159/320 = 49.69% [44.25%, 55.14%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=3,G=6->0.01)`, **holdout** | 159/320 = 49.69% [44.25%, 55.14%] |
| best classical on dev `replicas(P=4,sweeps=25,beta=3)`, **holdout** | 161/320 = 50.31% [44.86%, 55.75%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
