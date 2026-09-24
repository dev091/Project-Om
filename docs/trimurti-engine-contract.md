# The Trimurti as an engine contract

The three engines are named after the Hindu Trimurti, and until now that was
decoration: `MaheshEngine.evaluate(plan)` never read `plan` and always returned
`ALLOW_SIMULATION`; `VishnuEngine.verify(spec, observed)` read neither argument
and always returned `passed=False`. Fifty-one lines of constants between them,
against 2153 for Brahma.

This document takes the three functions from the texts and states what each one
obliges the corresponding engine to do. The point is not analogy. Each mapping
below produces a rule that is testable, and several of them are rules a
conventional design would have got wrong.

Sources are named per claim. Where a claim rests on a widely-retold Puranic
narrative rather than a single located verse, it says so.

---

## The three functions

The triad personifies three cosmic processes — **sṛṣṭi** (creation),
**sthiti** (preservation) and **saṃhāra** (dissolution) — assigned to Brahma,
Vishnu and Shiva. The Vishnu Purana names the three together in one verse; the
triad as a formal grouping develops in the Puranas and the Mahabharata.

Śaiva Āgama gives Shiva five actions (*pañcakṛtya*) rather than one: creation,
preservation, dissolution, **tirodhāna** (concealment) and **anugraha**
(grace). That fivefold model matters here, because a gate that can only reject
is weaker than one that can also withhold and release.

---

## Brahma — sṛṣṭi, and the creator who over-claimed

**Function.** Brings forth existence from the primordial state.

**Two properties the texts insist on, which a generator would otherwise miss:**

1. **Creation is cyclical and bounded, not open-ended.** Brahma's day (a
   *kalpa*) ends in dissolution, and the cycle repeats. Creation runs for a
   declared span and then stops.

   → **Engine rule:** `enumerate_candidate_pathways` must declare its bound
   before it generates. An unbounded generator is not Brahma; it is the thing
   Mahesh exists to stop.

2. **A creator who overstates what he made loses standing.** In the widely
   retold Puranic account of the contest with Vishnu over the infinite
   *jyotirliṅga*, Brahma claims to have reached its top and produces a false
   witness. Shiva curses him to be barely worshipped. The creator is not
   punished for failing to reach the top — Vishnu also failed and admitted it —
   but for claiming he had.

   → **Engine rule:** a generated pathway may not assert an evidence grade it
   cannot link to a source. This is already enforced in
   `CandidatePathway.__post_init__`, and it turns out to be the oldest rule in
   the system rather than a modern software convention. Failing to reach
   `DEMONSTRATED` is fine. Claiming it is not.

---

## Vishnu — sthiti, measured and conditional

**Function.** Upholds order within the manifested world.

**The trigger is conditional and recurring, not continuous.** Bhagavad Gītā
4.7–8: *yadā yadā hi dharmasya glānir bhavati bhārata / abhyutthānam
adharmasya tadātmānaṁ sṛjāmy aham* — whenever there is a decline of dharma and
a rise of adharma, he manifests; *dharma-saṁsthāpanārthāya sambhavāmi yuge
yuge* — to re-establish dharma, age after age. Intervention happens **when a
measured decline crosses a threshold**, and it happens repeatedly.

**Preservation requires measurement first.** As Vāmana/Trivikrama, Vishnu
measures the worlds in three strides before anything is settled. The measure
precedes the claim.

→ **Engine rules:**
- `VishnuEngine.verify` must take a declared tolerance and compare observation
  against it. A verdict with no measurement behind it is not preservation.
  Returning a constant `False` is not conservative — it is refusing to look.
- Intervention is triggered by drift crossing a stated threshold, and the
  threshold is part of the specification, not a hidden constant.
- Re-verification is expected, not exceptional. A pathway verified once is not
  verified forever.

---

## Mahesh — saṃhāra, and the discipline of containment

**Function.** Dissolves forms, enabling renewal. Dissolution returns the system
to a known state; it does not return it to nothing.

**The central engineering lesson is Nīlakaṇṭha.** In the Samudra Manthana, the
*hālāhala* poison rises and its fumes begin to scorch the worlds. Shiva takes
it — and **neither swallows it nor spits it out.** He holds it in his throat,
which turns blue. In the common telling, Parvati holds his throat so the poison
cannot descend into his body.

Read as a specification, that is precise and it contradicts the obvious design:

| The obvious design | What the text does |
|---|---|
| Delete the hazard | Hold it |
| Let it through | Refuse to let it descend |
| One barrier | Two: the throat, and Parvati's hold |

→ **Engine rules:**
- **Contain, do not delete.** A hazardous plan is quarantined with its evidence
  intact, not discarded. Discarding destroys the record of why it was
  dangerous, and the record is the only thing that lets the next cycle
  recognise it.
- **Do not propagate.** A contained hazard must not reach downstream stages.
  Containment that leaks is not containment.
- **Two independent boundaries.** The gate's own refusal, and a separate
  assertion that nothing downstream consumed the contained item. One barrier
  that fails silently is how hazards escape.

**Uncontrolled growth is the named hazard.** The project's stated purpose for
this engine is to detect growth without bound — of an organism, a tissue, or
any process — and stop it. `saṃhāra` is exactly the limit on unbounded
expansion: without dissolution, what is created never stops growing.

→ **Engine rule:** a plan that cannot demonstrate a bound is refused. Absence
of a declared bound is not evidence of boundedness. This is the same
"unknown is not zero" rule the resource ledger enforces, applied to growth.

**The gate has five responses, not two.** From *pañcakṛtya*: Shiva conceals
(*tirodhāna*) and grants (*anugraha*) as well as dissolves. A gate that can
only ALLOW or REJECT cannot express "withhold this until a condition is met"
or "release what was previously withheld" — and both are needed for a system
whose safety authority is `DIGITAL_ONLY` and may later be widened.

---

## What this does not license

Naming an engine after a deity does not give it capability. None of the rules
above make a physical claim, and none of them authorise physical execution.
Mahesh remains `DIGITAL_ONLY` and Vishnu remains `NOT_GRANTED`; those are
authority decisions held outside this repository, and no amount of scriptural
grounding substitutes for them.

The value of the mapping is narrower and real: three of the rules above —
bounded creation, containment over deletion, and two independent boundaries —
are ones a straightforward implementation gets wrong, and the texts get right.

## Sources

- [Trimurti](https://en.wikipedia.org/wiki/Trimurti) — the triad, sṛṣṭi/sthiti/saṃhāra, the Vishnu Purana verse, and the Śaiva Āgama fivefold action.
- [Samudra Manthana](https://en.wikipedia.org/wiki/Samudra_Manthana) — the hālāhala and Shiva holding it in his throat.
- Bhagavad Gītā 4.7–8 — the conditional, recurring trigger for intervention.
- The jyotirliṅga contest is a widely retold Puranic narrative (Śiva Purāṇa,
  Vidyeśvara Saṃhitā); it is cited here as narrative, not as a located verse.
