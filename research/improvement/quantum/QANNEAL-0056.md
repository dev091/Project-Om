# QANNEAL-0056

**Decision: REJECT**

Date: 2026-11-30
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.4859 does not clear the baseline's upper bound 0.5822

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `sqa(P=4,sweeps=25,beta=2.25,G=24->0.01)` · 57 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: replicas(P=4,sweeps=25,beta=3), sqa(P=4,sweeps=25,beta=3,G=12->0.01), replicas(P=4,sweeps=25,beta=2.25)

| | ground state found |
|---|---|
| baseline, dev | 93/160 = 58.13% [50.38%, 65.49%] |
| chosen, dev | 100/160 = 62.50% [54.79%, 69.63%] |
| baseline, **holdout** | 169/320 = 52.81% [47.34%, 58.22%] |
| chosen, **holdout** | 173/320 = 54.06% [48.59%, 59.44%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=2.25,G=24->0.01)`, **holdout** | 173/320 = 54.06% [48.59%, 59.44%] |
| best classical on dev `replicas(P=4,sweeps=25,beta=2.25)`, **holdout** | 171/320 = 53.44% [47.96%, 58.83%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
