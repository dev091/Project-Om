# QANNEAL-0067

**Decision: REJECT**

Date: 2026-12-12
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.4455 does not clear the baseline's upper bound 0.6066

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `sqa(P=4,sweeps=25,beta=3,G=3->0.01)` · 56 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: replicas(P=4,sweeps=25,beta=2.25), replicas(P=4,sweeps=25,beta=2), sa(sweeps=100,b=0.3->0.711913)

| | ground state found |
|---|---|
| baseline, dev | 88/160 = 55.00% [47.26%, 62.50%] |
| chosen, dev | 97/160 = 60.62% [52.89%, 67.86%] |
| baseline, **holdout** | 177/320 = 55.31% [49.83%, 60.66%] |
| chosen, **holdout** | 160/320 = 50.00% [44.55%, 55.45%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=3,G=3->0.01)`, **holdout** | 160/320 = 50.00% [44.55%, 55.45%] |
| best classical on dev `replicas(P=4,sweeps=25,beta=3)`, **holdout** | 181/320 = 56.56% [51.09%, 61.88%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
