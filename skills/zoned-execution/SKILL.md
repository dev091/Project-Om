---
name: zoned-execution
description: Use when the same agent or call both produces work and judges it, when a reviewer is about to run in the context that generated the candidate, when "it already has the context loaded, so reviewing there is more efficient" is proposed, or when designing where a generate/check/measure boundary should fall.
---

# Zoned Execution

## Overview

**Move the work between zones. Do not do every operation where the work happens to sit.**

This is Quantinuum's QCCD architecture. Ions are physically shuttled between separated zones — storage, gate, readout — by varying electrode voltages. Operating everywhere would be simpler and is not what they do, because a measurement beam that reaches a stored qubit destroys it. Trapped-ion systems hold the highest gate fidelities of any modality, and the zoning is why.

The transferable rule: **a context that produced a candidate cannot measure it.** It is conditioned on its own output — same trajectory, same assumptions, same blind spots. It will not verify; it will rationalise, and the error survives with a "REVIEWED" stamp on it.

## When to Use

- A call is proposed that generates *and* reviews
- "It already has the context, so checking there is free"
- A verifier is about to see the generator's reasoning, not just its output
- Deciding where to cut a pipeline into stages

**Do not use** to forbid self-critique entirely — see the narrow form below.

## The Three Zones

| Zone | Does | Must not |
|---|---|---|
| **Storage** | Hold candidates, evidence, state | Judge anything |
| **Gate** | Admit or refuse, with a reason | Produce the thing it gates |
| **Readout** | Measure against a declared tolerance | See how the candidate was made |

**Order matters: gate before readout.** Measuring a hazardous candidate is itself an operation on it, and a verifier reporting "within tolerance" on something the gate refused produces exactly the sentence that gets quoted out of context.

## The Efficiency Argument Is Backwards

"Same call is cheaper" trades the entire value of the check for one round-trip. With prompt caching, the input the argument wants to save is already near-free; the output tokens are generated either way. What is actually saved is the independence.

Before: one check at whatever fidelity it has.
After: ~0 bits of signal that *looks* like a check — and the measurement cannot detect the loss, because generator and reviewer are now the same artifact.

## The One Narrow Form That Is Allowed

Self-critique may **only reject, never approve**.

"Check your own work for obvious defects" is a valid cheap pre-screen. "Check your own work and publish it" is not. The gate stays a separate call, separate context, separate reviewer.

## Quick Reference

```
generate ──▶ [storage] ──▶ [gate: admit / refuse+hold] ──▶ [readout: measure]
                               │
                               └─ refused work never reaches readout
```

- Refused candidates are **held with their reason**, not deleted — the record of why is what lets the next cycle recognise it.
- A second, independent boundary should be able to detect a leak after the fact. One barrier that fails silently is how hazards escape.

## Correlation sets a floor, and that is the whole argument

Sharing a zone does not merely weaken review. It imposes a limit that more
reviewers cannot cross. With common-cause correlation `rho` between checkers
at false-approve rate `q`:

```
escape(k) = rho*q + (1-rho) * q**k        floor = rho*q
```

As `k` grows `q**k` vanishes and `rho*q` does not.

| 4 vetoers, q=0.45 | escape | floor |
|---|---|---|
| separate zones, rho=0.05 | 6.15% | 2.25% |
| **same zone, rho=0.5** | **24.55%** | **22.50%** |

Four checkers inside the generating context are **6.0x worse** than four
outside it — and a 5% target is not merely hard there, it is **below the
floor**. No panel size reaches it. The only move left is separation.

Correlation also makes the useful panel finite: at `q=0.45, rho=0.5` the 6th
checker is the last one that moves the escape rate by half a point. Past that
you are paying latency for nothing.

```bash
python3 skills/zoned-execution/zones.py --q 0.45 --rho 0.5  --k 4 --target 0.05   # below the floor
python3 skills/zoned-execution/zones.py --q 0.45 --rho 0.05 --k 4 --target 0.05   # reachable at k=5
python3 skills/zoned-execution/zones.py --q 0.45 --k 4 --target 0.10              # rho you would need
```

**Two forms work; the bare filename is not one of them.** The path above is
relative to the repository root, which is where a session runs. From anywhere
else, use the absolute path the harness prints when this skill loads
("Base directory for this skill: ..."):

    python3 <base directory>/zones.py ...

`python3 zones.py` is what the skill directory looks like from inside it, and
nothing runs from there.


`rho` is **measured, not assumed** — `fidelity-calibration` says how. The tool
refuses to supply it, because a flattering `rho` here is the same mistake as a
flattering `q` one level up.

## Common Mistakes

| Mistake | Reality |
|---|---|
| Generate and review in one call | The reviewer is conditioned on the output it is reviewing. |
| Reviewer reads the generator's reasoning | It inherits the blind spot instead of catching it. |
| Measure first, gate afterwards | Measuring a refused candidate produces a quotable verdict on it. |
| Deleting refused work | Destroys the evidence of why it was refused. |
| One boundary | A silent failure at the only barrier is undetectable. |
| Adding a checker to a correlated panel | Below the floor it buys nothing. Separate one instead. |
| Assuming rho because it 'feels independent' | Different temperature is not different evidence. Measure it. |

## Real-World Impact

Quantinuum QCCD separates storage, gate and readout zones on a surface-electrode trap and shuttles ions between them. It is more mechanism than operating in place, and it holds the highest gate fidelities of any qubit modality.

*Evidence: QCCD zone separation and its gate fidelities are
**Engineering-feasible** — published, not reproduced here. Every escape
rate, floor and panel size above is **Demonstrated**: computed by `zones.py`
and pinned by `tests/test_quantum_skill_tools.py`. The common-cause model
itself is a **model**, not a law: it is the standard two-component form, and
`rho` is an input to be measured, never a constant to be assumed.*
