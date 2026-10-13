# QANNEAL-0017

**Decision: NO_CHANGE**

Date: 2026-10-13
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: no candidate found the ground state more often than the baseline on dev

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `sqa(P=5,sweeps=20,beta=5,G=3->0.01)` · 59 candidates · budget 6400 spin updates per run · holdout passes: 0

## Plan

- refining around last cycle's top dev entries: sqa(P=4,sweeps=25,beta=2.25,G=96->0.01), sqa(P=4,sweeps=25,beta=2.25,G=48->0.01), sqa(P=4,sweeps=25,beta=2.25,G=24->0.01)

| | ground state found |
|---|---|
| baseline, dev | 98/160 = 61.25% [53.52%, 68.45%] |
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
