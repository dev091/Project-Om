# QANNEAL-0063

**Decision: REJECT**

Date: 2026-12-08
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.5203 does not clear the baseline's upper bound 0.6127

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `sa(sweeps=100,b=0.3->0.84375)` · 59 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: replicas(P=4,sweeps=25,beta=2.53125), sa(sweeps=100,b=0.3->0.84375), replicas(P=4,sweeps=25,beta=2.25)

| | ground state found |
|---|---|
| baseline, dev | 84/160 = 52.50% [44.79%, 60.09%] |
| chosen, dev | 99/160 = 61.88% [54.15%, 69.04%] |
| baseline, **holdout** | 179/320 = 55.94% [50.46%, 61.27%] |
| chosen, **holdout** | 184/320 = 57.50% [52.03%, 62.80%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=3,G=3->0.01)`, **holdout** | 187/320 = 58.44% [52.97%, 63.71%] |
| best classical on dev `sa(sweeps=100,b=0.3->0.84375)`, **holdout** | 184/320 = 57.50% [52.03%, 62.80%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
