# QANNEAL-0062

**Decision: REJECT**

Date: 2026-12-07
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.5265 does not clear the baseline's upper bound 0.6401

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `replicas(P=4,sweeps=25,beta=2.53125)` · 59 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: replicas(P=4,sweeps=25,beta=2.53125), replicas(P=4,sweeps=25,beta=2.25), sa(sweeps=100,b=0.3->1.125)

| | ground state found |
|---|---|
| baseline, dev | 88/160 = 55.00% [47.26%, 62.50%] |
| chosen, dev | 108/160 = 67.50% [59.91%, 74.27%] |
| baseline, **holdout** | 188/320 = 58.75% [53.28%, 64.01%] |
| chosen, **holdout** | 186/320 = 58.13% [52.65%, 63.40%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=3,G=3->0.01)`, **holdout** | 166/320 = 51.88% [46.41%, 57.29%] |
| best classical on dev `replicas(P=4,sweeps=25,beta=2.53125)`, **holdout** | 186/320 = 58.13% [52.65%, 63.40%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
