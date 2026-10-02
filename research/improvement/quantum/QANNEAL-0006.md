# QANNEAL-0006

**Decision: REJECT**

Date: 2026-10-02
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.4610 does not clear the baseline's upper bound 0.5729

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `replicas(P=5,sweeps=20,beta=3.75)` · 57 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: sqa(P=4,sweeps=25,beta=3,G=3->0.01), replicas(P=4,sweeps=25,beta=3), replicas(P=5,sweeps=20,beta=3.75)

| | ground state found |
|---|---|
| baseline, dev | 84/160 = 52.50% [44.79%, 60.09%] |
| chosen, dev | 90/160 = 56.25% [48.51%, 63.70%] |
| baseline, **holdout** | 166/320 = 51.88% [46.41%, 57.29%] |
| chosen, **holdout** | 165/320 = 51.56% [46.10%, 56.99%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=3,G=3->0.01)`, **holdout** | 158/320 = 49.38% [43.94%, 54.83%] |
| best classical on dev `replicas(P=5,sweeps=20,beta=3.75)`, **holdout** | 165/320 = 51.56% [46.10%, 56.99%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
