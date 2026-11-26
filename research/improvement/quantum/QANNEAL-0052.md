# QANNEAL-0052

**Decision: REJECT**

Date: 2026-11-26
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.5171 does not clear the baseline's upper bound 0.5483

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `replicas(P=4,sweeps=25,beta=3)` · 59 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: sqa(P=4,sweeps=25,beta=2.53125,G=24->0.01), sqa(P=4,sweeps=25,beta=2.53125,G=48->0.01), sqa(P=4,sweeps=25,beta=2.53125,G=96->0.01)

| | ground state found |
|---|---|
| baseline, dev | 75/160 = 46.88% [39.31%, 54.59%] |
| chosen, dev | 85/160 = 53.12% [45.41%, 60.69%] |
| baseline, **holdout** | 158/320 = 49.38% [43.94%, 54.83%] |
| chosen, **holdout** | 183/320 = 57.19% [51.71%, 62.49%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=2.53125,G=12->0.01)`, **holdout** | 184/320 = 57.50% [52.03%, 62.80%] |
| best classical on dev `replicas(P=4,sweeps=25,beta=3)`, **holdout** | 183/320 = 57.19% [51.71%, 62.49%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
