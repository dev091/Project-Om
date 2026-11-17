# QANNEAL-0043

**Decision: REJECT**

Date: 2026-11-17
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.4983 does not clear the baseline's upper bound 0.6188

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `replicas(P=4,sweeps=25,beta=3)` · 59 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: sqa(P=4,sweeps=25,beta=2.53125,G=48->0.01), sqa(P=4,sweeps=25,beta=2.53125,G=96->0.01), sqa(P=4,sweeps=25,beta=2.53125,G=24->0.01)

| | ground state found |
|---|---|
| baseline, dev | 68/160 = 42.50% [35.10%, 50.25%] |
| chosen, dev | 77/160 = 48.12% [40.52%, 55.82%] |
| baseline, **holdout** | 181/320 = 56.56% [51.09%, 61.88%] |
| chosen, **holdout** | 177/320 = 55.31% [49.83%, 60.66%] |
| best quantum-inspired on dev `sqa(P=5,sweeps=20,beta=5,G=3->0.01)`, **holdout** | 161/320 = 50.31% [44.86%, 55.75%] |
| best classical on dev `replicas(P=4,sweeps=25,beta=3)`, **holdout** | 177/320 = 55.31% [49.83%, 60.66%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
