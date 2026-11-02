# QANNEAL-0028

**Decision: REJECT**

Date: 2026-11-02
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.4859 does not clear the baseline's upper bound 0.5883

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `replicas(P=4,sweeps=25,beta=3)` · 62 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: sqa(P=4,sweeps=25,beta=2.53125,G=192->0.01), sqa(P=4,sweeps=25,beta=2.53125,G=384->0.01), sqa(P=4,sweeps=25,beta=2.53125,G=48->0.01)

| | ground state found |
|---|---|
| baseline, dev | 89/160 = 55.62% [47.88%, 63.10%] |
| chosen, dev | 91/160 = 56.88% [49.13%, 64.30%] |
| baseline, **holdout** | 171/320 = 53.44% [47.96%, 58.83%] |
| chosen, **holdout** | 173/320 = 54.06% [48.59%, 59.44%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=2.53125,G=96->0.01)`, **holdout** | 156/320 = 48.75% [43.32%, 54.21%] |
| best classical on dev `replicas(P=4,sweeps=25,beta=3)`, **holdout** | 173/320 = 54.06% [48.59%, 59.44%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
