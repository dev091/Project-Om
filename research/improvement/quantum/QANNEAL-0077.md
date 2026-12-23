# QANNEAL-0077

**Decision: REJECT**

Date: 2026-12-23
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.5140 does not clear the baseline's upper bound 0.6005

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `replicas(P=4,sweeps=25,beta=3)` · 64 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: replicas(P=4,sweeps=25,beta=3), sqa(P=4,sweeps=25,beta=2.53125,G=12->0.01), sqa(P=4,sweeps=25,beta=2.25,G=6->0.01)

| | ground state found |
|---|---|
| baseline, dev | 85/160 = 53.12% [45.41%, 60.69%] |
| chosen, dev | 103/160 = 64.38% [56.70%, 71.38%] |
| baseline, **holdout** | 175/320 = 54.69% [49.21%, 60.05%] |
| chosen, **holdout** | 182/320 = 56.88% [51.40%, 62.19%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=3,G=3->0.01)`, **holdout** | 169/320 = 52.81% [47.34%, 58.22%] |
| best classical on dev `replicas(P=4,sweeps=25,beta=3)`, **holdout** | 182/320 = 56.88% [51.40%, 62.19%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
