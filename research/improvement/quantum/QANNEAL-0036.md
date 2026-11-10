# QANNEAL-0036

**Decision: REJECT**

Date: 2026-11-10
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.4086 does not clear the baseline's upper bound 0.5791

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `sqa(P=5,sweeps=20,beta=3,G=3->0.01)` · 65 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: sqa(P=4,sweeps=25,beta=2.53125,G=12->0.01), sqa(P=4,sweeps=25,beta=2.53125,G=192->0.01), sqa(P=4,sweeps=25,beta=2.53125,G=384->0.01)

| | ground state found |
|---|---|
| baseline, dev | 71/160 = 44.38% [36.90%, 52.12%] |
| chosen, dev | 81/160 = 50.62% [42.95%, 58.27%] |
| baseline, **holdout** | 168/320 = 52.50% [47.03%, 57.91%] |
| chosen, **holdout** | 148/320 = 46.25% [40.86%, 51.73%] |
| best quantum-inspired on dev `sqa(P=5,sweeps=20,beta=3,G=3->0.01)`, **holdout** | 148/320 = 46.25% [40.86%, 51.73%] |
| best classical on dev `replicas(P=4,sweeps=25,beta=3)`, **holdout** | 180/320 = 56.25% [50.77%, 61.58%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
