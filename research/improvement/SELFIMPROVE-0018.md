# SELFIMPROVE-0018

**Decision: REJECT**

Date: 2026-10-14
Kind: detection policy: Vishnu drift rule (software policy)
Reason: on the sealed holdout the chosen detector's false-alarm upper bound 0.0501 exceeds alpha 0.05

Baseline `slope_t(w=10,t>2.25)` · chosen `slope_t(w=10,t>2)` · 58 candidates on dev · dev margin 0.015388 · holdout passes: 1 · alpha 0.05

## Plan

- dev selection tightened to false-alarm upper bound <= 0.0346: the largest dev-to-holdout false-alarm optimism observed so far is 0.0154
- unlocked mann_kendall: 15 consecutive cycles without a RETAIN
- refining around last cycle's top dev entries within the new margin: slope_t(w=10,t>2.5), slope_t(w=10,t>2.75), mann_kendall(w=10,z>2)

| | detection (drift caught) | false alarm (noise flagged) |
|---|---|---|
| baseline, dev | 1693/2000 = 84.65% [83.00%, 86.16%] | 39/2000 = 1.95% [1.43%, 2.65%] |
| chosen, dev | 1753/2000 = 87.65% [86.14%, 89.02%] | 50/2000 = 2.50% [1.90%, 3.28%] |
| baseline, **holdout** | 1734/2000 = 86.70% [85.14%, 88.12%] | 55/2000 = 2.75% [2.12%, 3.56%] |
| chosen, **holdout** | 1777/2000 = 88.85% [87.40%, 90.16%] | 81/2000 = 4.05% [3.27%, 5.01%] |

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared synthetic benchmark only.

## Limitations

- Measured on a declared synthetic benchmark (independent Gaussian noise). Not validated on instrument data, which may be autocorrelated or heavy-tailed.
- A RETAIN is a proposal with evidence. It becomes the loop's champion -- the baseline the next cycle must beat -- but the production rule in src/vishnu/memory.py is unchanged until a reviewed commit adopts it.
- Candidates come from a rule-based proposer that reads the ledger. No model proposed anything.
- One agent designed the benchmark, the proposer and the rule. That is not independent corroboration.
- Seeds are derived publicly from the cycle number so every entry can be replayed. The holdout is sealed procedurally -- the proposer is never given it -- not cryptographically: anyone, the designer included, can compute a future holdout.
