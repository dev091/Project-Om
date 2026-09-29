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
thing, then create it.

**"Physics, not manufacturing" is not a real distinction** and was written
here once in error. Fabrication, chemistry and biological development are all
within physics. The question that actually separates this project from a
recipe is: does OM run an inherited procedure, or does it choose, model,
control and verify a process *from a specification*?

Everything today is digital. That is the current stage, not the destination.

## The reference target: an orange

**The target is a real, specified orange.** Not an image of one, not a mesh,
not a plastic model, not a coloured sphere, not a flavour mixture, not a
recipe. Intermediate outputs are useful; calling one of them "the orange" is
changing the goal, not reaching it.

Three things must stay separate:

> **target-equivalent orange  ≠  exact biological clone  ≠  a perfect copy of
> every atom's unknown quantum state**

Atom-level understanding exists to expose mechanisms and constraints. It is
not a requirement of perfect quantum-state duplication. The no-cloning
theorem limits copying *arbitrary unknown* quantum states; it is not a
prohibition on building specified objects.

The specification must state variety and ripeness assumptions, mass, shape,
peel/pith/segment/juice-sac structure, composition, texture, mechanical
behaviour, stability and how each is verified. Seeds and reproductive
viability are target-specific decisions, not automatic requirements.
Edibility is never certified from appearance or calculation.

The orange is a serious reference target, not the limit of the ambition: the
point is intelligence and process that transfer to other safe materials and
objects.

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

**Tolerance belongs to the specification; uncertainty belongs to the
measurement**, and Vishnu keeps them apart. With a declared expanded
uncertainty U the verdict is guard-banded: within only if d + U ≤ L,
exceeded only if d − U > L, otherwise **inconclusive** — neither a pass nor a
failure. An honest increase in U is always accepted; a decrease claims a
better measurement and needs authority. Without a declared U the deviation is
judged as if U were zero — and the result and the daily report say so.

A crash is not a verdict either. An engine call that raises is recorded as a
fail-closed **ERROR**: nothing that errored at the gate is admitted or
refused, and nothing that errored at the verifier counts as measured.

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

Neither Mahesh nor Brahma can forget, on its own authority, what it learned.
A gate that widens its own permissions is not a gate, and a verifier that
widens its tolerance until the observations fit has stopped verifying.

The ratchet has exactly one door, because a hazard or suppression learned in
error would otherwise stay forever and enough of them make the programme
inert: an `IndependentReview` — a named reviewer who is not the engine, a
finding, and what was examined — can withdraw a *learned* hazard or
suppression, recorded as a LOOSEN on the reviewer's authority. It is not
re-learned from the evidence the review examined, only from what is recorded
after it. Declared hazards change only in code. A tolerance widens only by a
declared `SpecificationRevision` naming who approved it.

### The measured loop that runs itself

`src/trimurti/selfimprove.py` improves one of the brain's own rules —
Vishnu's drift detector first — once a day, inside
`.github/workflows/om-daily-cycle.yml`, with nobody asking. The **evaluator
is stronger than the generator**: a proposer plans candidates from the
ledger of past cycles, they are scored on a fresh dev set, one is chosen, and
it meets a fresh sealed holdout exactly once. RETAIN, REJECT and NO_CHANGE
are all correct outcomes. What the loop learns (a dev margin from observed
optimism, where to search, when to widen) only ever makes it stricter, and it
cannot change its own rule, alpha, benchmark or baseline — `verify` replays
every ledger entry and refuses any of those. A RETAIN becomes the loop's
champion; production changes only by reviewed commit. When it saturates it
says so and names the harder benchmark it needs, because choosing the exam
is the evaluator's call. Ledger and status: `research/improvement/`.

A second track, `src/quantum/improve.py`, asks whether quantum-inspired
annealing beats classical on a CPU at an equal budget, against an
uncoupled-replica control, under the same discipline. So far: no separable
difference. See `docs/quantum-on-cpu.md` for what the CPU quantum toolkit
(`src/quantum/`: exact state-vector, MPS, annealing) can and cannot do.

Cycle 1 was a **REJECT**: the chosen detector caught 88.6% of drift against
the production rule's 33.0% on the holdout, but its false-alarm upper bound
was 5.83% against a declared 5%. It stays a REJECT.

## Why the strictness serves the ambition

This project refuses a lot: unmeasured rates, unsourced claims, unbounded
plans, absent estimates read as zero. That can look like caution. It is not.

Compatibility with conservation laws is **necessary and not sufficient.** An
earlier version of this document said the only impossibility is what a
conservation law forbids, and that everything else is engineering. That was
too broad. Energy accounting does not establish a mechanism, controllability,
or constructability, and quantum theory carries limits — no-cloning among
them — that no energy check will catch.

So carry a ladder of statuses, and never let the first stand in for the last:

> **no known prohibition → mechanism proposed → model-supported →
> experimentally demonstrated → reproduced in OM**

When a mechanism is unknown, that is a **research question**, not merely an
expensive engineering problem.

The useful question is still not *"is this possible"*. It is **"which route,
by what mechanism, at what cost, and who measured that number"**. The energy accounting in
`src/brahma/resources.py` — exact Decimal arithmetic with an `Inexact` trap —
is not a brake on the ambition. **It is the ambition's scoreboard.** It is
how a route that works gets told apart from one that only sounds good.

Worked figures, computed in this repository, **with what they are not**:

| Quantity, one mole of water (18.0153 g) | Value |
|---|---|
| Rest-energy equivalent, `mc²` | `1.619 × 10¹⁵ J` |
| Standard formation enthalpy, `Δ_f H°` | `−285.830 ± 0.040 kJ/mol` *(NIST)* |
| Ratio | `5.66 × 10⁹` — 9.75 orders of magnitude |

**This is not a comparison of two ready manufacturing routes**, and reading
it as one is the mistake this table now exists to prevent. The first is a
rest-energy equivalent. The second is an enthalpy change between reactants
that already exist. Neither is a machine-design estimate.

A real route estimate must draw its own boundary and state feedstock,
upstream processing, losses, unwanted products, heat rejection, control and
measurement. **Unknown is not zero.**

### Three matter tracks, kept apart

| Track | The real question | What is **not** success |
|---|---|---|
| **Transforming existing matter** | How are available atoms, molecules and feedstock organised into the desired structure and function? | Calling a composition match a completed object. |
| **Changing nuclear identity** | What mechanisms, yields and constraints govern changing a nucleus? | Treating a few nuclei forming as usable product manufacturing. |
| **Particle production from energy/fields** | Which particles form under which conditions, and what further mechanisms reach the desired matter? | Treating particle pairs as evidence of making arbitrary atoms, water, or an orange. |

Concretely: STAR's 2021 result is experimental evidence of **electron–positron
pairs** from photon interactions. It does not demonstrate synthesis of a
requested hydrogen and oxygen inventory, still less a stable finished object.
ALICE's lead-to-gold work is real nuclear transmutation and produced
**fleeting gold nuclei**, not a process for making a gold object.

Fundamental matter-generation research stays in the mission. Practical
object-creation work must not be made to wait on it.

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
  unsolved rung as graded: a cell from non-living parts.
  *An earlier note here claimed every solved rung was an information problem
  and every unsolved one a transport problem. That is an unsupported
  generalisation — minimal-cell work shows genetic and physiological
  complexity that neither label covers. Treat it as a discarded hypothesis.*
  **Building a de novo living cell is not an automatic prerequisite for
  orange work**, unless a selected pathway actually shows it is needed.
- **Per-reviewer fidelity has never been measured**, so no ensemble design
  here has a known sign yet.
- **Vishnu is `NOT_GRANTED`, Mahesh is `DIGITAL_ONLY`.** Authority decisions.
  They are why `is_feasible` is unreachable at v0 by construction.

None of these is a reason to stop. Each is a named next step.
