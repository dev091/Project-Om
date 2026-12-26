# QANNEAL-0080

**Decision: REJECT**

Date: 2026-12-26
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.5581 does not clear the baseline's upper bound 0.6582

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `sqa(P=4,sweeps=25,beta=2.53125,G=12->0.01)` · 64 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: sqa(P=4,sweeps=25,beta=2.53125,G=24->0.01), sqa(P=4,sweeps=25,beta=3,G=6->0.01), sqa(P=4,sweeps=25,beta=2.53125,G=12->0.01)

| | ground state found |
|---|---|
| baseline, dev | 91/160 = 56.88% [49.13%, 64.30%] |
| chosen, dev | 109/160 = 68.12% [60.55%, 74.85%] |
| baseline, **holdout** | 194/320 = 60.62% [55.18%, 65.82%] |
| chosen, **holdout** | 196/320 = 61.25% [55.81%, 66.42%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=2.53125,G=12->0.01)`, **holdout** | 196/320 = 61.25% [55.81%, 66.42%] |
| best classical on dev `replicas(P=4,sweeps=25,beta=3)`, **holdout** | 197/320 = 61.56% [56.13%, 66.73%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
