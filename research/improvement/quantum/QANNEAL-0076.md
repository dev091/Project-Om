# QANNEAL-0076

**Decision: REJECT**

Date: 2026-12-22
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.5109 does not clear the baseline's upper bound 0.6249

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `replicas(P=4,sweeps=25,beta=3)` · 64 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: sqa(P=4,sweeps=25,beta=3,G=3->0.01), sqa(P=4,sweeps=25,beta=3.375,G=3->0.01), sqa(P=4,sweeps=25,beta=3.375,G=6->0.01)

| | ground state found |
|---|---|
| baseline, dev | 97/160 = 60.62% [52.89%, 67.86%] |
| chosen, dev | 101/160 = 63.12% [55.42%, 70.21%] |
| baseline, **holdout** | 183/320 = 57.19% [51.71%, 62.49%] |
| chosen, **holdout** | 181/320 = 56.56% [51.09%, 61.88%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=2.53125,G=12->0.01)`, **holdout** | 184/320 = 57.50% [52.03%, 62.80%] |
| best classical on dev `replicas(P=4,sweeps=25,beta=3)`, **holdout** | 181/320 = 56.56% [51.09%, 61.88%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
