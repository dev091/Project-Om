# QANNEAL-0047

**Decision: REJECT**

Date: 2026-11-21
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.5518 does not clear the baseline's upper bound 0.6158

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `sqa(P=4,sweeps=25,beta=3,G=6->0.01)` · 63 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: sqa(P=4,sweeps=25,beta=3,G=3->0.01), replicas(P=5,sweeps=20,beta=5), sqa(P=4,sweeps=25,beta=2.53125,G=48->0.01)

| | ground state found |
|---|---|
| baseline, dev | 88/160 = 55.00% [47.26%, 62.50%] |
| chosen, dev | 97/160 = 60.62% [52.89%, 67.86%] |
| baseline, **holdout** | 180/320 = 56.25% [50.77%, 61.58%] |
| chosen, **holdout** | 194/320 = 60.62% [55.18%, 65.82%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=3,G=6->0.01)`, **holdout** | 194/320 = 60.62% [55.18%, 65.82%] |
| best classical on dev `replicas(P=5,sweeps=20,beta=3.75)`, **holdout** | 173/320 = 54.06% [48.59%, 59.44%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
