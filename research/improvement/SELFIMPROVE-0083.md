# SELFIMPROVE-0083

**Decision: NO_CHANGE**

Date: 2026-12-29
Kind: detection policy: Vishnu drift rule (software policy)
Reason: the baseline already meets the rule and no eligible candidate detects more on dev

Baseline `slope_t(w=10,t>2.25)` · chosen `slope_t(w=10,t>2.5)` · 58 candidates on dev · dev margin 0.01725 · holdout passes: 0 · alpha 0.05

## Plan

- dev selection tightened to false-alarm upper bound <= 0.0328: the largest dev-to-holdout false-alarm optimism observed so far is 0.0173
- unlocked mann_kendall: 80 consecutive cycles without a RETAIN
- refining around last cycle's top dev entries within the new margin: slope_t(w=10,t>2.5), slope_t(w=10,t>2.75), mann_kendall(w=10,z>2)

| | detection (drift caught) | false alarm (noise flagged) |
|---|---|---|
| baseline, dev | 1697/2000 = 84.85% [83.21%, 86.35%] | 69/2000 = 3.45% [2.74%, 4.34%] |
| chosen, dev | 1640/2000 = 82.00% [80.26%, 83.62%] | 47/2000 = 2.35% [1.77%, 3.11%] |
| baseline, **holdout** | — | — |
| chosen, **holdout** | — | — |

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared synthetic benchmark only.

## Limitations

- Measured on a declared synthetic benchmark (independent Gaussian noise). Not validated on instrument data, which may be autocorrelated or heavy-tailed.
- A RETAIN is a proposal with evidence. It becomes the loop's champion -- the baseline the next cycle must beat -- but the production rule in src/vishnu/memory.py is unchanged until a reviewed commit adopts it.
- Candidates come from a rule-based proposer that reads the ledger. No model proposed anything.
- One agent designed the benchmark, the proposer and the rule. That is not independent corroboration.
- Seeds are derived publicly from the cycle number so every entry can be replayed. The holdout is sealed procedurally -- the proposer is never given it -- not cryptographically: anyone, the designer included, can compute a future holdout.
