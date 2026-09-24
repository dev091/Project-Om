---
name: fidelity-calibration
description: Use before quoting any accuracy, pass rate, false-approve rate or error rate for an agent, reviewer, model or check; when "it worked on all the cases we tried" is offered as evidence; when a redundancy or budget plan needs a per-unit number it does not have; or when the only ground truth available came from the unit being measured.
---

# Fidelity Calibration

## Overview

**Quantum hardware never quotes a fidelity from the computation it is running.**

It runs randomized benchmarking: a separate protocol on sequences whose correct
answer is *constructed* — random Clifford gates composed to the identity, so
the right output is known before the machine is switched on. The fidelity
everything downstream depends on is measured apart from the thing it is used
to judge.

`below-threshold-scaling` says never add redundancy before measuring the single
unit. `error-budget-composition` says an unmeasured link makes the whole budget
unmeasured. Both are unusable without a number. **This skill is how the number
is obtained, and why most numbers that exist are not one.**

## When to Use

- About to write any accuracy, error rate or pass rate into a plan or report
- "It worked on everything we tried" / "we haven't seen it fail"
- A voting, quorum, veto or budget design needs a per-unit p
- Ground truth for the evaluation came from the same model being evaluated
- An aggregate number is about to stand in for a set of different units

## The Iron Rule

```
Zero observed failures is not a zero failure rate.
A rate measured on the cases the unit is judging is not a measurement.
```

Two independent ways to get a number that is not a number. Both are common.
Both produce confident prose.

## Zero failures licenses very little

95% upper bound on the true rate after a clean run of n:

| clean cases | true rate could still be as high as |
|---|---|
| 10 | **27.75%** |
| 30 | **11.35%** |
| 100 | 3.70% |
| 300 | 1.26% |

Carry the **rule of three** in your head: after n clean runs the 95% upper
bound is about `3/n`. Ten clean runs is compatible with failing three times in
ten. "We ran it ten times and it was fine" is not evidence of reliability; it
is the absence of evidence, stated confidently.

To *claim* a rate below 5% on an unblemished run you need **73** consecutive
clean cases. To pin a rate near 5% to ±2pp you need **457** labelled cases.

Use a Wilson interval, never the normal approximation: at zero failures the
normal approximation reports a width of zero, which is the exact place the
answer matters and the exact place it is most wrong.

## Circularity is the other failure, and it is worse

A number from a bad protocol is worse than no number, because no number
triggers this skill and a bad number ends it.

| Not a calibration | Why |
|---|---|
| Scoring the unit on the cases it is deployed on | No independent ground truth — you are scoring it against itself |
| Using the unit's own output as the answer key | Measures self-consistency, which is near 1 for anything |
| A second model grading the first | Correlated errors; measures agreement, not accuracy |
| Cases chosen after seeing the answers | Selection sets the result before the run |
| Sizing the set after seeing the result | Stopping at the favourable n is a choice, not a measurement |

**A valid calibration set**: answers established independently of the unit,
held out, and **sized before the run**. Decide n first, run all n, report what
happens. The protocol is fixed in advance for the same reason a Clifford
sequence is: so the answer cannot be negotiated afterwards.

## Per unit, never aggregate

Thirteen units averaging 0.72 can contain one at 0.40 — below threshold, where
adding it to a vote makes the vote worse. The average hides exactly the unit
that inverts the sign of the whole redundancy plan.

Measure each unit separately, or you have measured nothing you can act on.

## Run the numbers

```bash
python3 skills/fidelity-calibration/calibrate.py --observed 0/30                 # what a clean run allows
python3 skills/fidelity-calibration/calibrate.py --observed 7/120 --ceiling 0.05 # is the claim supported?
python3 skills/fidelity-calibration/calibrate.py --ceiling 0.05                  # clean cases needed
python3 skills/fidelity-calibration/calibrate.py --p 0.05 --halfwidth 0.02       # labelled cases needed
```

**Two forms work; the bare filename is not one of them.** The path above is
relative to the repository root, which is where a session runs. From anywhere
else, use the absolute path the harness prints when this skill loads
("Base directory for this skill: ..."):

    python3 <base directory>/calibrate.py ...

`python3 calibrate.py` is what the skill directory looks like from inside it, and
nothing runs from there.


Exit code is non-zero when a claim is not supported. See `skills/fidelity-calibration/calibrate.py`.

## Common Mistakes

| Mistake | Reality |
|---|---|
| "No failures, so the rate is 0%" | After 10 clean runs it may be 27.75%. Report the interval. |
| Reporting a point estimate alone | A rate without an interval is a guess wearing a decimal point. |
| Normal approximation at k=0 | Width zero, confidence total, answer wrong. Use Wilson. |
| Grading with the same model family | Correlated errors measure agreement, not accuracy. |
| One aggregate number for many units | Hides the sub-threshold unit that inverts the plan. |
| Sizing the set after the result | Then n was chosen by the answer. Size first. |
| Skipping calibration because it is expensive | 457 cases is the price of the claim. Not paying it means not making it. |

## Real-World Impact

Randomized benchmarking exists because the obvious method — check whether the
computer got the right answer — is unavailable when you do not know the right
answer, and circular when you infer it from the computer. The field built a
protocol with a constructed ground truth instead, and every fidelity figure
quoted by every one of the leading architectures descends from it.

In this project the same gap is open and named: **per-reviewer fidelity has
never been measured.** Until it is, no ensemble, quorum or veto design here
has a known sign.

*Evidence: randomized benchmarking is Engineering-feasible (published, not
reproduced here). Every interval and sample size above is Demonstrated —
computed by `calibrate.py` and pinned by `tests/test_quantum_skill_tools.py`,
with the 1/20 case checked against the standard Wilson reference value
[0.89%, 23.61%].*
