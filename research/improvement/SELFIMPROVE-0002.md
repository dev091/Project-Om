# SELFIMPROVE-0002

**Decision: RETAIN**

Date: 2026-09-28
Kind: detection policy: Vishnu drift rule (software policy)
Reason: on the sealed holdout, detection lower bound 0.8306 clears the baseline's upper bound 0.3636, with false-alarm upper bound 0.0322 <= 0.05

Baseline `monotonic(w=3)` · chosen `slope_t(w=10,t>2.25)` · 41 candidates on dev · dev margin 0.015388 · holdout passes: 1 · alpha 0.05

## Plan

- dev selection tightened to false-alarm upper bound <= 0.0346: the largest dev-to-holdout false-alarm optimism observed so far is 0.0154
- refining around last cycle's top dev entries within the new margin: slope_t(w=10,t>2.5), slope_t(w=10,t>3), slope_t(w=10,t>3.5)

| | detection (drift caught) | false alarm (noise flagged) |
|---|---|---|
| baseline, dev | 679/2000 = 33.95% [31.91%, 36.05%] | 362/2000 = 18.10% [16.47%, 19.85%] |
| chosen, dev | 1687/2000 = 84.35% [82.69%, 85.88%] | 43/2000 = 2.15% [1.60%, 2.88%] |
| baseline, **holdout** | 685/2000 = 34.25% [32.20%, 36.36%] | 322/2000 = 16.10% [14.55%, 17.78%] |
| chosen, **holdout** | 1694/2000 = 84.70% [83.06%, 86.21%] | 49/2000 = 2.45% [1.86%, 3.22%] |

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared synthetic benchmark only.

## Limitations

- Measured on a declared synthetic benchmark (independent Gaussian noise). Not validated on instrument data, which may be autocorrelated or heavy-tailed.
- A RETAIN is a proposal with evidence. It becomes the loop's champion -- the baseline the next cycle must beat -- but the production rule in src/vishnu/memory.py is unchanged until a reviewed commit adopts it.
- Candidates come from a rule-based proposer that reads the ledger. No model proposed anything.
- One agent designed the benchmark, the proposer and the rule. That is not independent corroboration.
- Seeds are derived publicly from the cycle number so every entry can be replayed. The holdout is sealed procedurally -- the proposer is never given it -- not cryptographically: anyone, the designer included, can compute a future holdout.
