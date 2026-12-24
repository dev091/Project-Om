# QANNEAL-0078

**Decision: NO_CHANGE**

Date: 2026-12-24
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: no candidate found the ground state more often than the baseline on dev

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `replicas(P=4,sweeps=25,beta=3)` · 63 candidates · budget 6400 spin updates per run · holdout passes: 0

## Plan

- refining around last cycle's top dev entries: replicas(P=4,sweeps=25,beta=3), sqa(P=4,sweeps=25,beta=2.53125,G=12->0.01), sqa(P=4,sweeps=25,beta=3,G=3->0.01)

| | ground state found |
|---|---|
| baseline, dev | 97/160 = 60.62% [52.89%, 67.86%] |
| chosen, dev | 91/160 = 56.88% [49.13%, 64.30%] |
| baseline, **holdout** | — |
| chosen, **holdout** | — |
| best quantum-inspired on dev `None`, **holdout** | — |
| best classical on dev `None`, **holdout** | — |

Quantum-inspired vs classical on the holdout: **not tested (no holdout this cycle)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
