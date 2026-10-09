# QANNEAL-0009

**Decision: REJECT**

Date: 2026-10-05
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.4890 does not clear the baseline's upper bound 0.6036

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `replicas(P=4,sweeps=25,beta=3)` · 63 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: replicas(P=4,sweeps=25,beta=2.53125), sa(sweeps=100,b=0.3->2), sqa(P=4,sweeps=25,beta=3,G=12->0.01)

| | ground state found |
|---|---|
| baseline, dev | 101/160 = 63.12% [55.42%, 70.21%] |
| chosen, dev | 105/160 = 65.62% [57.98%, 72.54%] |
| baseline, **holdout** | 176/320 = 55.00% [49.52%, 60.36%] |
| chosen, **holdout** | 174/320 = 54.37% [48.90%, 59.75%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=2.25,G=6->0.01)`, **holdout** | 167/320 = 52.19% [46.72%, 57.60%] |
| best classical on dev `replicas(P=4,sweeps=25,beta=3)`, **holdout** | 174/320 = 54.37% [48.90%, 59.75%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
