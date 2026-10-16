# QANNEAL-0020

**Decision: REJECT**

Date: 2026-10-16
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.5077 does not clear the baseline's upper bound 0.5760

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `sqa(P=4,sweeps=25,beta=3,G=6->0.01)` · 61 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: replicas(P=4,sweeps=25,beta=3), sqa(P=4,sweeps=25,beta=3,G=6->0.01), sa(sweeps=100,b=0.3->2)

| | ground state found |
|---|---|
| baseline, dev | 85/160 = 53.12% [45.41%, 60.69%] |
| chosen, dev | 99/160 = 61.88% [54.15%, 69.04%] |
| baseline, **holdout** | 167/320 = 52.19% [46.72%, 57.60%] |
| chosen, **holdout** | 180/320 = 56.25% [50.77%, 61.58%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=3,G=6->0.01)`, **holdout** | 180/320 = 56.25% [50.77%, 61.58%] |
| best classical on dev `replicas(P=4,sweeps=25,beta=2.25)`, **holdout** | 178/320 = 55.62% [50.15%, 60.97%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
