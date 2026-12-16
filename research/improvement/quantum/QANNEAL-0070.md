# QANNEAL-0070

**Decision: REJECT**

Date: 2026-12-16
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.3297 does not clear the baseline's upper bound 0.5791

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `sqa(P=5,sweeps=20,beta=5,G=1->0.01)` · 57 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: replicas(P=4,sweeps=25,beta=2.53125), replicas(P=4,sweeps=25,beta=3), sqa(P=4,sweeps=25,beta=3,G=3->0.01)

| | ground state found |
|---|---|
| baseline, dev | 85/160 = 53.12% [45.41%, 60.69%] |
| chosen, dev | 94/160 = 58.75% [51.00%, 66.09%] |
| baseline, **holdout** | 168/320 = 52.50% [47.03%, 57.91%] |
| chosen, **holdout** | 122/320 = 38.12% [32.97%, 43.56%] |
| best quantum-inspired on dev `sqa(P=5,sweeps=20,beta=5,G=1->0.01)`, **holdout** | 122/320 = 38.12% [32.97%, 43.56%] |
| best classical on dev `replicas(P=4,sweeps=25,beta=3)`, **holdout** | 172/320 = 53.75% [48.27%, 59.14%] |

Quantum-inspired vs classical on the holdout: **classical ahead (intervals separate)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
