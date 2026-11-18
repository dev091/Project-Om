# QANNEAL-0044

**Decision: REJECT**

Date: 2026-11-18
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.5803 does not clear the baseline's upper bound 0.6431

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `sqa(P=4,sweeps=25,beta=2.53125,G=24->0.01)` · 57 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: replicas(P=4,sweeps=25,beta=3), replicas(P=5,sweeps=20,beta=5), sqa(P=4,sweeps=25,beta=2.53125,G=12->0.01)

| | ground state found |
|---|---|
| baseline, dev | 81/160 = 50.62% [42.95%, 58.27%] |
| chosen, dev | 106/160 = 66.25% [58.62%, 73.12%] |
| baseline, **holdout** | 189/320 = 59.06% [53.60%, 64.31%] |
| chosen, **holdout** | 203/320 = 63.44% [58.03%, 68.53%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=2.53125,G=24->0.01)`, **holdout** | 203/320 = 63.44% [58.03%, 68.53%] |
| best classical on dev `replicas(P=5,sweeps=20,beta=3.75)`, **holdout** | 178/320 = 55.62% [50.15%, 60.97%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
