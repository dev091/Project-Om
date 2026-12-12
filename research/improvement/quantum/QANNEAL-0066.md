# QANNEAL-0066

**Decision: REJECT**

Date: 2026-12-11
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.4455 does not clear the baseline's upper bound 0.5791

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `replicas(P=4,sweeps=25,beta=2.25)` · 58 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: sa(sweeps=100,b=0.3->0.949218), sa(sweeps=100,b=0.6->0.632812), replicas(P=4,sweeps=25,beta=3)

| | ground state found |
|---|---|
| baseline, dev | 68/160 = 42.50% [35.10%, 50.25%] |
| chosen, dev | 88/160 = 55.00% [47.26%, 62.50%] |
| baseline, **holdout** | 168/320 = 52.50% [47.03%, 57.91%] |
| chosen, **holdout** | 160/320 = 50.00% [44.55%, 55.45%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=3,G=3->0.01)`, **holdout** | 170/320 = 53.12% [47.65%, 58.52%] |
| best classical on dev `replicas(P=4,sweeps=25,beta=2.25)`, **holdout** | 160/320 = 50.00% [44.55%, 55.45%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
