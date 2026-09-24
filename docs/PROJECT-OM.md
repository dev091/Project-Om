# Project Om — what this is, and how its brain works

> Read this first. It is the orientation document. Everything else in the
> repository assumes it.

## The purpose

**Project Om turns human intent into physical reality by scientific method.**

It joins quantum physics, AI, materials science and biology to work out **how
a thing can be assembled at the atom level**.

This is not a metaphor and not a coding exercise. It is serious research with
a physical objective. The six-month aim is to take what is researched and
simulated here and **bring it into the physical world** — simulate a real
thing, then create it. Not fabrication in the manufacturing sense: creation
by physics.

Everything today is digital. That is the current stage, not the destination.

## The brain

Trimurti is not three modules with mythological names. It is **the brain of
the project**, and its three parts are the three things a mind must do to
create anything real.

| | Sanskrit | What it does | Code |
|---|---|---|---|
| **Brahma** | sṛṣṭi | **Plans.** Generates pathways from evidence, bounded by a declared cycle. | `src/brahma/` |
| **Vishnu** | sthiti | **Verifies.** Measures against declared tolerance, remembers across cycles, preserves what is true. | `src/vishnu/` |
| **Mahesh** | saṃhāra | **Protects.** Detects uncontrolled or harmful growth and contains it. | `src/mahesh/` |

Mahesh is the one most easily misread. His function is **safety**, not
destruction. Eliminating harmful growth — in an organism, a tissue, a
process, a plan — *is* the protective act. A system that can create anything
and cannot stop anything is not powerful, it is dangerous.

The Council (13 teams × 8 roles), `om_dsl`, and the evidence layer are the
body and the senses. Trimurti is the brain.

## What the three engines actually do

Every row below was produced by running the engine, not from memory.

### Mahesh — protection

```
empty plan {}          -> REJECT                  contained
growth="unbounded"     -> REJECT                  contained
no bound declared      -> REJECT                  contained
max_iterations=10**100 -> HUMAN_REVIEW_REQUIRED
growth=linear, n=1000  -> ALLOW_SIMULATION
```

Three rules, each taken from a source and each load-bearing:

**Contain, do not delete.** In the Samudra Manthana Shiva neither swallows
the hālāhala nor spits it out — he holds it, with Parvati's hand as a second
boundary. So a `REJECT` cannot be constructed without a `Quarantine` holding
the refused plan *and* the reason. Destroying a hazard destroys the record of
why it was one, and the next cycle then has to learn it again the hard way.

**Absence of a bound is not a bound.** A plan that declares no limit on its
own growth is refused. This is the same rule the resource ledger states as
*unknown is not zero*.

**Five decisions, not two.** From the Śaiva Āgama *pañcakṛtya*.
`max_iterations = 10**100` is finite and is not a bound in any useful sense —
but refusing it assumes the plan is wrong when the *ceiling* may be wrong.
That is `HUMAN_REVIEW_REQUIRED`: **tirodhāna**, concealment pending judgement,
not **saṃhāra**.

### Vishnu — verification

```
exact match        -> passed=True
within tolerance   -> passed=True
exceeded           -> passed=False
undeclared key     -> passed=False, unmeasured=['energy_j']
```

That last row is the whole engine. **An unmeasured quantity is not a pass and
not a failure — it is unmeasured**, and it is reported as such. A verifier
that treats "I did not check" as "fine" is worse than no verifier, because it
manufactures confidence.

Vishnu also remembers. A measurement walking steadily toward its limit across
cycles — 18.1, 18.4, 18.7 against a limit of 19 — reads as "within tolerance"
on every single report. `src/vishnu/memory.py` catches the *direction*. That
is Gītā 4.8's *yuge yuge*: the recurrence a single-cycle verifier has no
memory to see.

### Brahma — planning

Generates only from supplied seeds, within a declared `Kalpa` (cycle bound),
and **says why** when it generates nothing. An unsourced seed yields no
pathway rather than a plausible-looking placeholder.

That rule is the oldest in the system. In the jyotirliṅga contest Brahma is
cursed **not for failing to reach the top** — Vishnu also failed, and said so
— **but for claiming he had.** Failing to reach a grade is fine. Claiming it
is not. That is the evidence-linkage guard in `CandidatePathway`.

## Self-improvement, with a ratchet

All three engines learn. The direction is constrained:

> An engine may **tighten** itself on recorded evidence.
> **Loosening requires an authority it cannot grant itself.**

Mahesh's hazard set has no `forget`. Brahma's suppression set has no
`unsuppress`. A gate that widens its own permissions is not a gate, and a
verifier that widens its tolerance until the observations fit has stopped
verifying.

## Why the strictness serves the ambition

This project refuses a lot: unmeasured rates, unsourced claims, unbounded
plans, absent estimates read as zero. That can look like caution. It is not.

**The only thing that is truly impossible is what a conservation law
forbids.** Everything else is an engineering problem with a price tag.
Five years ago autonomous driving and today's AI were not physics-forbidden —
they were hard. They arrived.

So the question is never *"is this possible"*. It is **"which route, at what
energy cost, and who measured that number"**. The energy accounting in
`src/brahma/resources.py` — exact Decimal arithmetic with an `Inexact` trap —
is not a brake on the ambition. **It is the ambition's scoreboard.** It is
how a route that works gets told apart from one that only sounds good.

Worked example, computed in this repository:

| Route to one mole of water | Energy |
|---|---|
| From pure energy, E = mc² | `1.62 × 10¹⁵ J` |
| By rearranging atoms that already exist | `2.86 × 10⁵ J`, **released** |

Nine orders of magnitude apart. Both are real physics. Creating matter from
energy is **demonstrated**, not speculative — pair production has been
routine since the 1930s, and the Breit-Wheeler process (light into matter)
was observed at RHIC in 2021. The frontier is **scale and control**, not
possibility.

Finding the cheapest viable route to a given target *is the research
programme*.

## How to grade a claim

Every quantitative claim carries one grade. An ungraded one is a defect.

| Grade | Meaning |
|---|---|
| **Demonstrated** | Reproduced in this repository |
| **Engineering-feasible** | Published, not reproduced here |
| **Frontier** | Contested or unresolved in the literature |
| **Speculative** | Nobody has shown it |

**`Speculative` does not mean impossible.** It means no one has demonstrated
it yet. Whenever something is graded Frontier or Speculative, name **what
would move it** — the experiment, the measurement, the missing number.

## What is not built yet

Stated plainly, because a reader should not have to discover it:

- **No hardware.** Quantum simulation, circuit simulation, tissue creation —
  all planned, none present. Researching what each needs is open work.
- **The daily cycle learns nothing.** It runs unattended and deterministically
  and proves the mechanism works. Same files in, same bytes out. New evidence
  enters only through a model, and none is provisioned.
- **104 Council roles are declared, not running.** `routing_contract.py` types
  the difference: `DECLARED → ROUTABLE → EXECUTABLE → EXECUTED → VALIDATED`.
- **`om_dsl` grades the biology ladder; it writes no pathways.** First
  unsolved rung: a cell from non-living parts. Every solved rung was an
  *information* problem. Every unsolved one is a *transport* problem.
- **Per-reviewer fidelity has never been measured**, so no ensemble design
  here has a known sign yet.
- **Vishnu is `NOT_GRANTED`, Mahesh is `DIGITAL_ONLY`.** Authority decisions.
  They are why `is_feasible` is unreachable at v0 by construction.

None of these is a reason to stop. Each is a named next step.
