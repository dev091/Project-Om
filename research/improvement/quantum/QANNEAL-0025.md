# QANNEAL-0025

**Decision: REJECT**

Date: 2026-10-21
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.5265 does not clear the baseline's upper bound 0.6492

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `sqa(P=4,sweeps=25,beta=2.25,G=48->0.01)` · 69 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: sqa(P=4,sweeps=25,beta=3,G=3->0.01), sqa(P=4,sweeps=25,beta=3,G=96->0.01), sqa(P=4,sweeps=25,beta=2.25,G=12->0.01)

| | ground state found |
|---|---|
| baseline, dev | 82/160 = 51.25% [43.57%, 58.87%] |
| chosen, dev | 93/160 = 58.13% [50.38%, 65.49%] |
| baseline, **holdout** | 191/320 = 59.69% [54.23%, 64.92%] |
| chosen, **holdout** | 186/320 = 58.13% [52.65%, 63.40%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=2.25,G=48->0.01)`, **holdout** | 186/320 = 58.13% [52.65%, 63.40%] |
| best classical on dev `replicas(P=4,sweeps=25,beta=3)`, **holdout** | 197/320 = 61.56% [56.13%, 66.73%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
