# QANNEAL-0053

**Decision: REJECT**

Date: 2026-11-27
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.4890 does not clear the baseline's upper bound 0.5760

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `replicas(P=4,sweeps=25,beta=3)` · 63 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: replicas(P=4,sweeps=25,beta=3), sa(sweeps=100,b=0.3->3), sqa(P=4,sweeps=25,beta=2.53125,G=12->0.01)

| | ground state found |
|---|---|
| baseline, dev | 80/160 = 50.00% [42.34%, 57.66%] |
| chosen, dev | 92/160 = 57.50% [49.75%, 64.90%] |
| baseline, **holdout** | 167/320 = 52.19% [46.72%, 57.60%] |
| chosen, **holdout** | 174/320 = 54.37% [48.90%, 59.75%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=3,G=3->0.01)`, **holdout** | 171/320 = 53.44% [47.96%, 58.83%] |
| best classical on dev `replicas(P=4,sweeps=25,beta=3)`, **holdout** | 174/320 = 54.37% [48.90%, 59.75%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
