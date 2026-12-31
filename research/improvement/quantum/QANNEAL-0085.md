# QANNEAL-0085

**Decision: REJECT**

Date: 2026-12-31
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.5140 does not clear the baseline's upper bound 0.6249

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `sqa(P=4,sweeps=25,beta=2.53125,G=12->0.01)` · 59 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: sqa(P=4,sweeps=25,beta=2.53125,G=12->0.01), sqa(P=4,sweeps=25,beta=2.53125,G=24->0.01), sqa(P=4,sweeps=25,beta=2.53125,G=48->0.01)

| | ground state found |
|---|---|
| baseline, dev | 94/160 = 58.75% [51.00%, 66.09%] |
| chosen, dev | 106/160 = 66.25% [58.62%, 73.12%] |
| baseline, **holdout** | 183/320 = 57.19% [51.71%, 62.49%] |
| chosen, **holdout** | 182/320 = 56.88% [51.40%, 62.19%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=2.53125,G=12->0.01)`, **holdout** | 182/320 = 56.88% [51.40%, 62.19%] |
| best classical on dev `replicas(P=4,sweeps=25,beta=3)`, **holdout** | 173/320 = 54.06% [48.59%, 59.44%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
