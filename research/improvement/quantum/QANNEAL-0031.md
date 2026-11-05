# QANNEAL-0031

**Decision: REJECT**

Date: 2026-11-05
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.5391 does not clear the baseline's upper bound 0.6401

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `sqa(P=4,sweeps=25,beta=2.53125,G=48->0.01)` · 63 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: replicas(P=4,sweeps=25,beta=3), sqa(P=4,sweeps=25,beta=3,G=6->0.01), sqa(P=4,sweeps=25,beta=2.53125,G=24->0.01)

| | ground state found |
|---|---|
| baseline, dev | 92/160 = 57.50% [49.75%, 64.90%] |
| chosen, dev | 100/160 = 62.50% [54.79%, 69.63%] |
| baseline, **holdout** | 188/320 = 58.75% [53.28%, 64.01%] |
| chosen, **holdout** | 190/320 = 59.38% [53.91%, 64.61%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=2.53125,G=48->0.01)`, **holdout** | 190/320 = 59.38% [53.91%, 64.61%] |
| best classical on dev `sa(sweeps=100,b=0.3->2)`, **holdout** | 156/320 = 48.75% [43.32%, 54.21%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
