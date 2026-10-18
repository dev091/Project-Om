# QANNEAL-0022

**Decision: REJECT**

Date: 2026-10-18
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.4672 does not clear the baseline's upper bound 0.5514

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `replicas(P=4,sweeps=25,beta=3)` · 62 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: replicas(P=4,sweeps=25,beta=3), sqa(P=4,sweeps=25,beta=3,G=12->0.01), sqa(P=4,sweeps=25,beta=2.25,G=24->0.01)

| | ground state found |
|---|---|
| baseline, dev | 90/160 = 56.25% [48.51%, 63.70%] |
| chosen, dev | 94/160 = 58.75% [51.00%, 66.09%] |
| baseline, **holdout** | 159/320 = 49.69% [44.25%, 55.14%] |
| chosen, **holdout** | 167/320 = 52.19% [46.72%, 57.60%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=3,G=24->0.01)`, **holdout** | 166/320 = 51.88% [46.41%, 57.29%] |
| best classical on dev `replicas(P=4,sweeps=25,beta=3)`, **holdout** | 167/320 = 52.19% [46.72%, 57.60%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
