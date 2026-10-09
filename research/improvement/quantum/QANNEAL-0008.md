# QANNEAL-0008

**Decision: REJECT**

Date: 2026-10-04
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.4641 does not clear the baseline's upper bound 0.6219

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `sa(sweeps=100,b=0.3->2)` · 58 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: replicas(P=4,sweeps=25,beta=3.375), replicas(P=5,sweeps=20,beta=3.75), sqa(P=4,sweeps=25,beta=3,G=6->0.01)

| | ground state found |
|---|---|
| baseline, dev | 71/160 = 44.38% [36.90%, 52.12%] |
| chosen, dev | 86/160 = 53.75% [46.03%, 61.30%] |
| baseline, **holdout** | 182/320 = 56.88% [51.40%, 62.19%] |
| chosen, **holdout** | 166/320 = 51.88% [46.41%, 57.29%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=3,G=12->0.01)`, **holdout** | 201/320 = 62.81% [57.39%, 67.93%] |
| best classical on dev `sa(sweeps=100,b=0.3->2)`, **holdout** | 166/320 = 51.88% [46.41%, 57.29%] |

Quantum-inspired vs classical on the holdout: **quantum-inspired ahead (intervals separate)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
