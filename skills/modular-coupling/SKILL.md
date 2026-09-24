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

## Common Mistakes

| Mistake | Reality |
|---|---|
| "One that knows everything is better" | Nothing can test it. Conflicts between distant rules are invisible. |
| "Splitting causes handoff bugs" | True, and they are countable. Silent degradation is not. |
| Splitting before evacuating | Divides prose that should have been code. |
| Router defaults silently | Reintroduces the exact failure you split to escape. |
| Never measuring misroute rate | The split's only falsifier goes unmeasured. |

## Real-World Impact

IBM Quantum System Two: Heron at 156 qubits, and >4,000 qubits reached by coupling three Kookaburra modules rather than fabricating one chip that size.
