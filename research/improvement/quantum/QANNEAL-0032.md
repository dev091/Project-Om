# QANNEAL-0032

**Decision: REJECT**

Date: 2026-11-06
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.4703 does not clear the baseline's upper bound 0.5637

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `sqa(P=4,sweeps=25,beta=2.53125,G=24->0.01)` · 64 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: sqa(P=4,sweeps=25,beta=2.53125,G=48->0.01), sqa(P=4,sweeps=25,beta=3,G=6->0.01), sqa(P=4,sweeps=25,beta=2.53125,G=24->0.01)

| | ground state found |
|---|---|
| baseline, dev | 80/160 = 50.00% [42.34%, 57.66%] |
| chosen, dev | 88/160 = 55.00% [47.26%, 62.50%] |
| baseline, **holdout** | 163/320 = 50.94% [45.48%, 56.37%] |
| chosen, **holdout** | 168/320 = 52.50% [47.03%, 57.91%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=2.53125,G=24->0.01)`, **holdout** | 168/320 = 52.50% [47.03%, 57.91%] |
| best classical on dev `replicas(P=4,sweeps=25,beta=3)`, **holdout** | 169/320 = 52.81% [47.34%, 58.22%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
