# QANNEAL-0065

**Decision: REJECT**

Date: 2026-12-10
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.4517 does not clear the baseline's upper bound 0.5545

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `sa(sweeps=100,b=0.3->0.949218)` · 53 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: replicas(P=4,sweeps=25,beta=2.25), replicas(P=4,sweeps=25,beta=3), sa(sweeps=100,b=0.6->0.632812)

| | ground state found |
|---|---|
| baseline, dev | 78/160 = 48.75% [41.13%, 56.43%] |
| chosen, dev | 93/160 = 58.13% [50.38%, 65.49%] |
| baseline, **holdout** | 160/320 = 50.00% [44.55%, 55.45%] |
| chosen, **holdout** | 162/320 = 50.62% [45.17%, 56.06%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=3,G=3->0.01)`, **holdout** | 163/320 = 50.94% [45.48%, 56.37%] |
| best classical on dev `sa(sweeps=100,b=0.3->0.949218)`, **holdout** | 162/320 = 50.62% [45.17%, 56.06%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
