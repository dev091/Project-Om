---
name: error-budget-composition
description: Use when several stages, agents, prompts, gates or checks run in sequence and someone quotes one stage's accuracy as the system's accuracy, when "each step is 99% so we're fine" is proposed, when deciding which stage to improve first, or when any link in a chain has no measured number at all.
---

# Error Budget Composition

## Overview

**Per-stage numbers do not compose into a system number by optimism. They multiply.**

Every quantum architecture publishes a per-layer figure and none publishes the
product. Willow reports logical error per cycle. QCCD reports two-qubit gate
fidelity. Modular coupling reports coupler fidelity. All three are true and
none of them is the answer to "will my circuit work" — a 99.9% gate is not a
99.9% hundred-gate circuit, it is a **90.5%** one.

A pipeline of prompts, a chain of agents and a multi-stage review obey the
identical arithmetic. This skill is what the three architecture skills need in
order to be combined at all.

## When to Use

- A chain, pipeline or multi-stage flow has a per-stage accuracy quoted
- "Each step is 99%" / "every stage passes its own test"
- Deciding which stage to spend effort improving
- **Any stage in the chain has no measured number** — this is the common case
- A target end-to-end rate has to be met and someone is optimising a stage

**Do not use** for parallel attempts at the same judgement — that is
`below-threshold-scaling`. Series and parallel have opposite arithmetic.

## The Iron Rule

```
A chain is never better than its worst link.
One unmeasured link makes the whole budget unmeasured — not optimistic.
```

An absent number is not 1.0, for the same reason an absent estimate is not
zero. A budget with a gap in it yields a *lower bound on the error* and no
upper bound at all.

## Quick Reference

Chain of n stages, each at 99.9%:

| n | end-to-end error |
|---|---|
| 10 | 0.996% |
| 100 | **9.52%** |
| 1000 | **63.23%** |

Depth is a multiplier on error. Shortening the chain is an error-correction
technique, and usually the cheapest one available.

**Dominance decides where to spend.** Chain `parse:0.999 route:0.999 review:0.95`:

| perfect this stage | error removed |
|---|---|
| review | **4.99pp** |
| parse | 0.095pp |
| route | 0.095pp |

The weak link is worth **52.6×** the next. Improving a non-dominant stage is
near-zero value however cheap it looks — this is Amdahl's law wearing a
different hat.

**The floor is a veto.** That chain's floor while `review` stands at 0.95 is
5.00% error. A 2% target is not "hard", it is **unreachable**: perfecting
every other stage in the system cannot reach it. Find that out before the
work, not after.

## Run the numbers

```bash
python3 skills/error-budget-composition/budget.py parse:0.999 route:0.999 review:0.95 --target 0.02
python3 skills/error-budget-composition/budget.py generate:0.98 review:? merge:0.999     # ? = never measured
```

**Two forms work; the bare filename is not one of them.** The path above is
relative to the repository root, which is where a session runs. From anywhere
else, use the absolute path the harness prints when this skill loads
("Base directory for this skill: ..."):

    python3 <base directory>/budget.py ...

`python3 budget.py` is what the skill directory looks like from inside it, and
nothing runs from there.


Exit code is non-zero when the target is missed or unreachable, so it drops
straight into a gate. See `skills/error-budget-composition/budget.py`.

## What to do with an unmeasured link

Not: assume it. Not: drop it from the chain. Not: quote the product of the
stages you happen to have.

Measure it — `fidelity-calibration` says how, and why measuring it on the
cases it is already judging proves nothing. Until then the honest report is
"at least X%, no upper bound", and that sentence is allowed to block a
release.

## Common Mistakes

| Mistake | Reality |
|---|---|
| "Every stage passes, so the system passes" | Stage-local green says nothing end-to-end. Multiply. |
| Omitting the unmeasured stage from the product | That silently sets it to 1.0 — the strongest possible claim about the thing you know least. |
| Optimising the cheapest stage to improve | Value is set by dominance, not by cost. Check headroom first. |
| Treating an unreachable target as ambitious | If the floor exceeds the target, no effort elsewhere helps. Say unreachable. |
| Quoting per-gate fidelity as circuit fidelity | 99.9% per gate × 100 gates = 90.5%. |
| Adding a stage "for safety" | Every added stage multiplies the budget down. A check that is 0.99 costs 1%. |

## Real-World Impact

Quantinuum quotes two-qubit gate fidelity above 99.9% and Willow reports
logical error halving per code distance. Both are real, both are per-layer,
and neither is an end-to-end guarantee for a program. The gap between
published per-layer numbers and delivered system behaviour is the whole of
quantum error budgeting — and it is exactly the gap between "every agent in
the pipeline was reviewed" and "the pipeline is correct".

*Evidence: gate and logical-error figures are Engineering-feasible (published,
not reproduced here). The composition arithmetic is Demonstrated — `budget.py`
computes it exactly and is pinned by `tests/test_quantum_skill_tools.py`.*
