# QANNEAL-0029

**Decision: REJECT**

Date: 2026-11-03
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.4672 does not clear the baseline's upper bound 0.5637

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `replicas(P=4,sweeps=25,beta=3)` · 64 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: replicas(P=4,sweeps=25,beta=3), sqa(P=4,sweeps=25,beta=2.53125,G=192->0.01), sqa(P=4,sweeps=25,beta=2.53125,G=24->0.01)

| | ground state found |
|---|---|
| baseline, dev | 84/160 = 52.50% [44.79%, 60.09%] |
| chosen, dev | 94/160 = 58.75% [51.00%, 66.09%] |
| baseline, **holdout** | 163/320 = 50.94% [45.48%, 56.37%] |
| chosen, **holdout** | 167/320 = 52.19% [46.72%, 57.60%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=2.53125,G=12->0.01)`, **holdout** | 178/320 = 55.62% [50.15%, 60.97%] |
| best classical on dev `replicas(P=4,sweeps=25,beta=3)`, **holdout** | 167/320 = 52.19% [46.72%, 57.60%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
