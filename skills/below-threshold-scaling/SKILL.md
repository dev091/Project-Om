---
name: below-threshold-scaling
description: Use when deciding whether to add more reviewers, retries, voters, samples or replicas to reduce an error rate, when someone proposes "run N instead of 1 and take the majority", or when a redundancy plan needs a required-N or sample-size number before it is committed to.
---

# Below-Threshold Scaling

## Overview

**Redundancy only helps above the threshold. Below it, redundancy makes things exponentially worse.**

This is the Google Willow result. Scaling the surface code from 3×3 to 5×5 to 7×7 halved the logical error rate *each time* — but only because the physical qubits were below the error threshold. Above threshold, the same scaling amplifies error instead. Adding hardware is not a direction; it is a multiplier whose sign depends on one measured number.

The same arithmetic governs agents, reviewers, retries and votes. Before adding any, measure the single unit.

## When to Use

- "Run 7 reviewers and take the majority" / "retry 5 times" / "sample it 10 times"
- An error rate has to reach a target and someone is proposing more of something
- A quorum, ensemble, or voting policy is being designed or changed
- Someone says "N is better than 1" without naming N or the unit's accuracy

**Do not use** for problems where the units are not independent attempts at the same judgement — a pipeline of different stages is not an ensemble.

## The Iron Rule

```
Never add redundancy before measuring the single unit's accuracy.
```

Without p, the plan has an unknown sign. A majority of units at p < 0.5 is worse than one unit, and gets worse with every unit added.

## Quick Reference

Majority-vote accuracy by single-unit accuracy p:

| p | n=1 | n=7 | n=101 |
|---|---|---|---|
| 0.45 | 45.0% | 39.2% | **15.6%** |
| 0.50 | 50.0% | 50.0% | 50.0% |
| 0.55 | 55.0% | 60.8% | 84.4% |
| 0.85 | 85.0% | 98.8% | ~100% |

At p=0.45 more voters is **catastrophically** worse. At p=0.55, reaching 95% needs 269 voters. At p=0.85, seven suffice.

**Majority vote is usually the wrong aggregator.** A single unit that caught the real defect is out-voted 6–1, and its dissent becomes noise. Prefer veto/AND: any substantiated reject blocks, so escape rate is qᵏ.

| k vetoers | q=0.45 | q=0.30 |
|---|---|---|
| 2 | 20.3% | 9.0% |
| 4 | **4.1%** | 0.8% |

**Four diverse vetoers beat seven clone voters by ~10×.**

## Run the numbers, do not estimate them

```bash
python3 skills/below-threshold-scaling/threshold.py --p 0.55 --target 0.05
python3 skills/below-threshold-scaling/threshold.py --p 0.55 --n 7 --rho 0.5      # correlated units
python3 skills/below-threshold-scaling/threshold.py --q 0.45 --veto 4             # veto/AND instead
python3 skills/below-threshold-scaling/threshold.py --sample-size --p 0.05 --halfwidth 0.02
```

**Two forms work; the bare filename is not one of them.** The path above is
relative to the repository root, which is where a session runs. From anywhere
else, use the absolute path the harness prints when this skill loads
("Base directory for this skill: ..."):

    python3 <base directory>/threshold.py ...

`python3 threshold.py` is what the skill directory looks like from inside it, and
nothing runs from there.


See `skills/below-threshold-scaling/threshold.py`.

## Two things this skill cannot do alone

**It cannot get you p.** The iron rule says measure the single unit and does
not say how, and almost every rate that exists in practice was obtained
circularly — by scoring a unit on the cases it is already judging, or against
its own output. `fidelity-calibration` is the protocol, and the arithmetic
showing that ten clean runs is compatible with a **27.75%** true failure rate.

**Its veto table assumes independence, which is usually false.** Four vetoers
escape 4.10% only when uncorrelated. Sharing the generating context takes that
to **24.55%**, and imposes a floor of 22.50% that *no* panel size crosses.
`zoned-execution` computes that floor and says when to separate a checker
instead of adding one.

Neither omission is cosmetic: without the first the plan has no number, and
without the second the number it does have is the flattering case.

## Independence is the hidden assumption

Identical model, identical prompt, identical context ⇒ correlated errors. With pairwise error correlation ρ:

```
n_eff = n / (1 + (n-1)·ρ)
```

At ρ=0.5, seven units are worth **1.75**. Diversity has to be structural — different role, different evidence source, different prompt — not a different temperature.

Seven samples of one model are not a consensus. Do not report them as one.

## Common Mistakes

| Mistake | Reality |
|---|---|
| "7 is better than 1" | Only if p > 0.5 and errors are independent. Measure both. |
| "Majority vote is the safe default" | It discards the one dissent that was right. Prefer veto/AND. |
| Using aggregate "accuracy" | The target is usually false-approve rate alone. Build the confusion matrix. |
| Reporting N model samples as consensus | One model sampled N times is one opinion. |
| Claiming a rate you cannot demonstrate | Showing 5% at ±2pp needs ~457 labelled cases. Compute it first. |

## Real-World Impact

Google Willow, 2024: 3×3 → 5×5 → 7×7 surface code, logical error halving at each step — the first below-threshold demonstration. Above threshold the identical scaling degrades. One measured number decides which regime you are in.

*Evidence: Willow's below-threshold surface-code result is
**Engineering-feasible** — published, not reproduced here. Every rate,
required-N and sample size above is **Demonstrated**: computed by
`threshold.py` and pinned by `tests/test_quantum_skill_tools.py`, with the
n=3 case cross-checked against a hand expansion rather than against the
tool.*
