# QANNEAL-0001

**Decision: RETAIN**

Date: 2026-09-27
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.4859 clears the baseline's upper bound 0.4324

Baseline `sa(sweeps=100,b=0.1->3)` · chosen `replicas(P=5,sweeps=20,beta=3)` · 44 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- first cycle: the declared default grid

| | ground state found |
|---|---|
| baseline, dev | 71/160 = 44.38% [36.90%, 52.12%] |
| chosen, dev | 97/160 = 60.62% [52.89%, 67.86%] |
| baseline, **holdout** | 121/320 = 37.81% [32.67%, 43.24%] |
| chosen, **holdout** | 173/320 = 54.06% [48.59%, 59.44%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=3,G=3->0.01)`, **holdout** | 189/320 = 59.06% [53.60%, 64.31%] |
| best classical on dev `replicas(P=5,sweeps=20,beta=3)`, **holdout** | 173/320 = 54.06% [48.59%, 59.44%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
