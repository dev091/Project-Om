# QANNEAL-0007

**Decision: REJECT**

Date: 2026-10-03
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.3569 does not clear the baseline's upper bound 0.4954

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `replicas(P=4,sweeps=25,beta=3.375)` · 58 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: replicas(P=5,sweeps=20,beta=3.75), replicas(P=4,sweeps=25,beta=2.25), sqa(P=4,sweeps=25,beta=3,G=3->0.01)

| | ground state found |
|---|---|
| baseline, dev | 89/160 = 55.62% [47.88%, 63.10%] |
| chosen, dev | 96/160 = 60.00% [52.26%, 67.27%] |
| baseline, **holdout** | 141/320 = 44.06% [38.73%, 49.54%] |
| chosen, **holdout** | 131/320 = 40.94% [35.69%, 46.40%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=3,G=6->0.01)`, **holdout** | 149/320 = 46.56% [41.17%, 52.04%] |
| best classical on dev `replicas(P=4,sweeps=25,beta=3.375)`, **holdout** | 131/320 = 40.94% [35.69%, 46.40%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
