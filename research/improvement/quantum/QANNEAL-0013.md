# QANNEAL-0013

**Decision: REJECT**

Date: 2026-10-09
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.5644 does not clear the baseline's upper bound 0.6219

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `replicas(P=4,sweeps=25,beta=3)` · 57 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: sqa(P=4,sweeps=25,beta=3,G=6->0.01), sqa(P=4,sweeps=25,beta=3,G=12->0.01), replicas(P=4,sweeps=25,beta=3)

| | ground state found |
|---|---|
| baseline, dev | 80/160 = 50.00% [42.34%, 57.66%] |
| chosen, dev | 86/160 = 53.75% [46.03%, 61.30%] |
| baseline, **holdout** | 182/320 = 56.88% [51.40%, 62.19%] |
| chosen, **holdout** | 198/320 = 61.88% [56.44%, 67.03%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=3,G=24->0.01)`, **holdout** | 194/320 = 60.62% [55.18%, 65.82%] |
| best classical on dev `replicas(P=4,sweeps=25,beta=3)`, **holdout** | 198/320 = 61.88% [56.44%, 67.03%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
