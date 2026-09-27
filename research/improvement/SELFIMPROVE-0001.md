# SELFIMPROVE-0001

**Decision: REJECT**

Date: 2026-09-27
Kind: detection policy: Vishnu drift rule (software policy)
Reason: on the sealed holdout the chosen detector's false-alarm upper bound 0.0583 exceeds alpha 0.05

Baseline `monotonic(w=3)` · chosen `slope_t(w=10,t>2)` · 28 candidates on dev · dev margin 0 · holdout passes: 1 · alpha 0.05

## Plan

- first cycle: the declared default search space

| | detection (drift caught) | false alarm (noise flagged) |
|---|---|---|
| baseline, dev | 702/2000 = 35.10% [33.04%, 37.22%] | 335/2000 = 16.75% [15.18%, 18.45%] |
| chosen, dev | 1771/2000 = 88.55% [87.08%, 89.87%] | 68/2000 = 3.40% [2.69%, 4.29%] |
| baseline, **holdout** | 659/2000 = 32.95% [30.92%, 35.04%] | 346/2000 = 17.30% [15.71%, 19.02%] |
| chosen, **holdout** | 1772/2000 = 88.60% [87.13%, 89.92%] | 96/2000 = 4.80% [3.95%, 5.83%] |

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared synthetic benchmark only.

## Limitations

- Measured on a declared synthetic benchmark (independent Gaussian noise). Not validated on instrument data, which may be autocorrelated or heavy-tailed.
- A RETAIN is a proposal with evidence. It becomes the loop's champion -- the baseline the next cycle must beat -- but the production rule in src/vishnu/memory.py is unchanged until a reviewed commit adopts it.
- Candidates come from a rule-based proposer that reads the ledger. No model proposed anything.
- One agent designed the benchmark, the proposer and the rule. That is not independent corroboration.
- Seeds are derived publicly from the cycle number so every entry can be replayed. The holdout is sealed procedurally -- the proposer is never given it -- not cryptographically: anyone, the designer included, can compute a future holdout.
