# QANNEAL-0061

**Decision: REJECT**

Date: 2026-12-06
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.5109 does not clear the baseline's upper bound 0.5975

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `replicas(P=4,sweeps=25,beta=2.53125)` · 58 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: replicas(P=4,sweeps=25,beta=3), sa(sweeps=100,b=0.3->1.125), replicas(P=4,sweeps=25,beta=2.53125)

| | ground state found |
|---|---|
| baseline, dev | 90/160 = 56.25% [48.51%, 63.70%] |
| chosen, dev | 93/160 = 58.13% [50.38%, 65.49%] |
| baseline, **holdout** | 174/320 = 54.37% [48.90%, 59.75%] |
| chosen, **holdout** | 181/320 = 56.56% [51.09%, 61.88%] |
| best quantum-inspired on dev `sqa(P=5,sweeps=20,beta=3,G=3->0.01)`, **holdout** | 158/320 = 49.38% [43.94%, 54.83%] |
| best classical on dev `replicas(P=4,sweeps=25,beta=2.53125)`, **holdout** | 181/320 = 56.56% [51.09%, 61.88%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
