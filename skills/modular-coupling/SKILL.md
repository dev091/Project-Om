---
name: modular-coupling
description: Use when a prompt, module, context or config keeps growing and someone argues against splitting it, when "one thing that knows everything beats several that each know a slice" is proposed, when scaling means making an existing unit bigger, or when handoff or routing bugs are cited as the reason not to decompose.
---

# Modular Coupling

## Overview

**Scale by connecting bounded units, not by growing one.**

IBM did not answer 1,121 qubits by building a larger chip. Heron is 156 qubits, and the scaling plan is chip-to-chip couplers: three 1,386-qubit Kookaburra processors linked into one >4,000-qubit system. The module stayed small and the *connections* carry the scale, because yield, calibration and crosstalk all degrade faster than linearly in a monolith.

The transferable rule: when a unit is growing to absorb more responsibility, the coupling is the thing to design, not the unit.

## When to Use

- A prompt, file, config or service is growing and a split is being resisted
- "Splitting creates handoff bugs, so keep it together"
- Adding scope to an existing unit is the default plan
- Routing or dispatch between units is being designed

## The Asymmetry That Decides It

| | Monolith | Modules |
|---|---|---|
| Failure mode | Silent conflict between distant rules | Misroute |
| Detectable? | **No** — nothing can test rule 3,200 against rule 400 | **Yes** — count it |
| Fix | Unknown; no test can be written | Fix the router |

**Handoff bugs are loud and measurable. Monolith degradation is silent.** That asymmetry, not a preference for small files, is the argument.

A monolith is an artifact you cannot write a test for. A module's interface is a thing you can.

## Before Splitting: Evacuate

The first question is not "one unit or several". It is **how much of this should be code rather than prose.**

Anything deterministic — units and dimensional consistency, recomputing a number, checking a citation resolves, verifying a required field is present — is not a judgement. Move it into a validator. A deterministic check does not have an accuracy of 55%; it has 100%.

Most of the order-of-magnitude comes from evacuating rules into code, not from how the remainder is divided.

## Then Couple

1. **Small shared core** — the invariants every unit needs, kept deliberately short.
2. **Per-domain slices** loaded on demand, so a unit carries only what it uses.
3. **A typed, deterministic router.** No domain matched must **hard-fail**, never silently default: a silent default is the monolith's failure mode reintroduced at the seam.
4. **Measure the misroute rate.** It is the one number that decides whether the split was right, and unlike monolith degradation it is countable.

## Quick Reference

```
✅  small core  +  loaded-on-demand slices  +  typed router that hard-fails
❌  one unit that grows to cover every case
❌  a router that picks a default when nothing matches
```

## Whether to split comes before how many

Two forces, and the answer is where they cross.

**Dilution** — a unit holding `s` responsibilities errs more *per
responsibility* than one holding few: `e(s) = e0 * s**gamma`.
**Handoffs** — each of the `k-1` boundaries succeeds with rate `h`.

```
P_ok(k) = (1 - e0*(n/k)**gamma)**n  *  h**(k-1)
```

`gamma` decides everything, and the result is not the usual advice:

| gamma | best k | verdict |
|---|---|---|
| **0** (no dilution) | **1** | **DO NOT SPLIT.** Every boundary is pure cost, at any `h`. |
| 0.5, n=60, h=0.995 | 13 | Split. Error 37.28% → 17.24%. |
| 0.5, n=60, **h=1.0** | 60 | Free handoffs, split all the way. |

So the first question is never "how many modules". It is **whether `gamma` is
greater than zero at all** — and that is measurable from two observed unit
sizes, not arguable:

```
gamma = ln(e_a/e_b) / ln(s_a/s_b)
```

**Two forms work; the bare filename is not one of them.** The path above is
relative to the repository root, which is where a session runs. From anywhere
else, use the absolute path the harness prints when this skill loads
("Base directory for this skill: ..."):

    python3 <base directory>/coupling.py ...

`python3 coupling.py` is what the skill directory looks like from inside it, and
nothing runs from there.


```bash
python3 skills/modular-coupling/coupling.py --measure 40 0.0063 5 0.0022   # gamma = 0.506
python3 skills/modular-coupling/coupling.py --n 60 --e0 0.001 --gamma 0.5  # split into 13
python3 skills/modular-coupling/coupling.py --n 60 --e0 0.001 --gamma 0    # DO NOT SPLIT
```

Exit code is non-zero when the answer is "leave it whole". This is
`error-budget-composition` applied to a design decision: the module chain is
the chain, and every handoff is a stage in it.

## Common Mistakes

| Mistake | Reality |
|---|---|
| "One that knows everything is better" | Nothing can test it. Conflicts between distant rules are invisible. |
| "Splitting causes handoff bugs" | True, and they are countable. Silent degradation is not. |
| Splitting before evacuating | Divides prose that should have been code. |
| Router defaults silently | Reintroduces the exact failure you split to escape. |
| Never measuring misroute rate | The split's only falsifier goes unmeasured. |
| Splitting because decomposition is good practice | At gamma=0 it strictly loses. Measure gamma first. |
| Picking k by taste | There is an interior optimum and it is computable. |

## Real-World Impact

IBM Quantum System Two: Heron at 156 qubits, and >4,000 qubits reached by coupling three Kookaburra modules rather than fabricating one chip that size.

*Evidence: IBM's modular coupling figures are **Engineering-feasible** —
published, not reproduced here. Every optimum, error and measured exponent
above is **Demonstrated**: computed by `coupling.py` and pinned by
`tests/test_quantum_skill_tools.py`. The dilution form `e(s) = e0*s**gamma`
is a **model** and is marked as one: what is demonstrated is that it has no
interior optimum at gamma=0 and does have one above it, not that any
particular unit obeys it. Measure gamma before trusting a k.*
