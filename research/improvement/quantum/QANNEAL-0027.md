# QANNEAL-0027

**Decision: REJECT**

Date: 2026-11-01
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.5265 does not clear the baseline's upper bound 0.6249

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `sqa(P=4,sweeps=25,beta=2.53125,G=96->0.01)` · 62 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: sqa(P=4,sweeps=25,beta=3.375,G=192->0.01), sqa(P=4,sweeps=25,beta=3.375,G=384->0.01), sqa(P=4,sweeps=25,beta=3.375,G=48->0.01)

| | ground state found |
|---|---|
| baseline, dev | 73/160 = 45.62% [38.10%, 53.35%] |
| chosen, dev | 86/160 = 53.75% [46.03%, 61.30%] |
| baseline, **holdout** | 183/320 = 57.19% [51.71%, 62.49%] |
| chosen, **holdout** | 186/320 = 58.13% [52.65%, 63.40%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=2.53125,G=96->0.01)`, **holdout** | 186/320 = 58.13% [52.65%, 63.40%] |
| best classical on dev `replicas(P=4,sweeps=25,beta=3)`, **holdout** | 176/320 = 55.00% [49.52%, 60.36%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
