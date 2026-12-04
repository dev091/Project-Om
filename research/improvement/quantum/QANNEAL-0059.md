# QANNEAL-0059

**Decision: REJECT**

Date: 2026-12-04
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.5140 does not clear the baseline's upper bound 0.6188

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `replicas(P=4,sweeps=25,beta=2.53125)` · 56 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: replicas(P=4,sweeps=25,beta=3), sa(sweeps=100,b=0.3->2), replicas(P=4,sweeps=25,beta=3.375)

| | ground state found |
|---|---|
| baseline, dev | 79/160 = 49.38% [41.73%, 57.05%] |
| chosen, dev | 100/160 = 62.50% [54.79%, 69.63%] |
| baseline, **holdout** | 181/320 = 56.56% [51.09%, 61.88%] |
| chosen, **holdout** | 182/320 = 56.88% [51.40%, 62.19%] |
| best quantum-inspired on dev `sqa(P=5,sweeps=20,beta=5,G=3->0.01)`, **holdout** | 149/320 = 46.56% [41.17%, 52.04%] |
| best classical on dev `replicas(P=4,sweeps=25,beta=2.53125)`, **holdout** | 182/320 = 56.88% [51.40%, 62.19%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
