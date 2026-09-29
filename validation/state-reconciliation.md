# State reconciliation and dependency map

Written to the brief's rule: **implemented, tested, reviewed, merged and
physically demonstrated are five different things** and must not be reported
as one. Every figure below names where it came from.

**Measured at:** branch `dd289767` on `claude/dekho-project-overview-7ozf0g`;
`origin/main` at `b6e30e23`. Local interpreter CPython **3.11.15**; CI pins
**3.12.14**.

---

## 1. Five columns, not one number

| | State | Evidence |
|---|---|---|
| **Implemented** | Trimurti engines, Council layer, `om_dsl`, evidence layer, proposer seam, 5 quantum skills, ORANGE-P01 | source on `dd289767` |
| **Tested** | **895 tests pass locally**, 1 skipped | `unittest discover tests` on 3.11.15 |
| **CI-verified** | **only up to `b6e30e23`** | see §1.2 |
| **Reviewed** | **nothing** | no independent review exists — §1.3 |
| **Merged to main** | up to `b6e30e23` | 3 commits are branch-only |
| **Physically demonstrated** | **nothing** | Vishnu `NOT_GRANTED`, Mahesh `DIGITAL_ONLY` |

### 1.1 What "895 tests pass" does and does not mean

- **Corpus:** 33 files under `tests/`, collected by
  `python3 -m unittest discover tests`.
- **Interpreter:** run on **3.11.15**. CI pins **3.12.14**.
- **The skip matters.** The one skipped test is
  `test_recorded_output_is_byte_identical_on_the_pinned_interpreter`,
  skipped because the environment lock pins 3.12.14 and this machine runs
  3.11.15. **The water benchmark's byte-identity check therefore does not
  run locally.** It runs in CI. A local green is weaker than a CI green by
  exactly that test.
- **What it measures:** that the software behaves as its own tests specify.
  It measures **no** scientific correctness and **no** physical capability.

### 1.2 CI coverage stops at the merge

`.github/workflows/research99-ci.yml` triggers on `push` to `main` and on
`pull_request` targeting `main`. PR #256 is merged, so there is no open PR,
and **pushes to this branch trigger nothing.**

The last CI-verified commit is **`b6e30e23`** (`core-tests`, run
`36019877071`, success, 2026-09-24T15:24:12Z). The three commits after it —
`5fe0fb8b`, `ac150ae1`, `dd289767` — are **locally verified only**, on an
interpreter where one test skips.

They change `CLAUDE.md`, `docs/PROJECT-OM.md`,
`research/orange/ORANGE-P01.md`, `research/orange/scale.py` and
`tests/test_orange_scale.py`. No `src/` file is touched. That lowers the risk;
it does not make them CI-verified.

### 1.3 Reviewed: zero

Everything in this repository from this session was **written and reviewed
inside one session**. PR #256 was merged on the owner's explicit
instruction, with that stated in the merge commit. No independent reviewer,
human or agent, has assessed any of it.

**One model's two calls are not independent corroboration.** Nothing here
should be reported as reviewed.

### 1.4 The survival metric, defined

Quoted as "25.51% → 0.34%". It is meaningless without this:

| | |
|---|---|
| **Corpus** | every `if` in `src/**/*.py` whose body contains a `raise` |
| **Excluded** | `if __name__ == "__main__"` (its body raises `SystemExit`), and `if <constant>` |
| **Denominator** | **294** guards, across 28 files, on `b6e30e23` and unchanged on `dd289767` |
| **Mutation operator** | **one only** — replace the condition with `False` |
| **Evaluator** | `python -m unittest discover tests`; exit 0 ⇒ the mutant **survived** |
| **Before** | 75 survived — 25.51% [20.86%, 30.78%] at 95% |
| **After** | 1 survives — 0.34% [0.06%, 1.90%] at 95% |
| **The survivor** | `water_reference.py:162`, kept and shown unreachable by algebra |

**What it is not.** Not research accuracy. Not physical capability. Not
correctness. It measures whether the test suite enforces the module's own
refusals **against one mutation operator**. Guard removal says nothing about
off-by-one boundaries, flipped comparisons or wrong constants.

**Corpus boundary, now closed.** The sweep covers `src/` only.
`research/orange/scale.py` sits outside it and carried 4 unswept guards;
swept on `dd289767`: **4/4 killed**, bound `0/4` → survival **≤ 48.99%** at
95%. That is a very weak bound, and deliberately reported rather than
rounded away: four mutants cannot earn a tight one, and a clean sweep over
four guards licenses almost nothing.

*(The first draft of this line wrote 55.0% from estimation instead of
running `calibrate.py`. Corrected. Estimating a bound in a document about
not estimating bounds is the failure this file exists to prevent.)*

### 1.5 Phase 1

**11 of 13 items pass, 1 partial, 1 open** — as recorded in
`validation/phase1-status.md`, asserted against the checkbox counts by
`tests/test_tree_integrity.py` so the summary cannot drift from its list.

This is a **count, not a weighted completion percentage.** The open item is
the v0.1 contract freeze, an authority decision. The partial is that nothing
yet derives a pathway from domain evidence.

---

## 2. Dependency map

Four kinds, deliberately not mixed.

### 2.1 Actual defects — mine to fix

| Defect | Why it is real | What unblocks it |
|---|---|---|
| **A false-positive hazard is permanent.** Mahesh's ratchet refuses every loosening and there is no typed review path, so a wrongly-learned hazard accumulates forever. | The brief's warning that permanent accumulation makes the programme inert. | Design a *reviewed revision* path: documented independent review that can revise a hazard classification without the engine widening its own authority. |
| **Brahma's no-result reasons are free text.** | They cannot be counted, routed or acted on. The brief asks for classification: missing evidence, incompatible target, absent adapter, budget exhaustion, model limitation, invalid premise. | A typed enum plus the tests that pin it. |
| **Vishnu conflates acceptance tolerance with measurement uncertainty.** | Tightening-only is right for *tolerance*. An honest **increase in uncertainty** on new evidence is a different thing and is currently refused along with it. | Separate the two on the type, and allow a reviewed tolerance change tied to a declared specification revision. |
| **No fail-closed ERROR state.** A crash or timeout has no defined verdict. | A crash must never read as successful verification. | An explicit ERROR outcome, distinct from both pass and refusal. |

**None of these is currently blocking anything.** The daily cycle has
produced **0 quarantines**, so no hazard has accumulated. They are queued, not
urgent — and that is why ORANGE-P01 was done first.

**Status, 2026-09-28 — all four closed in code, on branch
`claude/om-provider-model-check`: implemented and tested, not yet reviewed,
merged or CI-verified.** Each was written test-first and pinned with
hand-written semantic mutants:

| Defect | Closed by | Commit |
|---|---|---|
| False-positive hazard permanent | `IndependentReview`; `MaheshEngine.revise_growth_mode` and `PathwayGenerator.revise_suppression` withdraw a *learned* rule as a LOOSEN on the reviewer's authority; re-learning needs evidence recorded after the review | `276b2f54` |
| No-result reasons free text | `NoResultKind` (only the four kinds something produces: missing evidence, suppressed, budget exhausted, absent adapter) and `GenerationReport.reason_counts()`; unclassified reasons refused | `a72eef49` |
| Tolerance and uncertainty conflated | `MeasurementUncertainty`; guard-banded verdict with a new INCONCLUSIVE outcome; `revise_uncertainty` (increase = tighten, decrease needs authority); `revise_tolerance` only with a `SpecificationRevision` | `03c7bab3` |
| No fail-closed ERROR | `EngineError` in `TrimurtiCycle`: an error at the gate admits and quarantines nothing; an error at the verifier measures nothing; the daily report counts them | `9a976de7` |

Two more defects were found and closed on the same branch: a local model
provider reported AVAILABLE with the `ollama` binary present and **zero
models pulled** (`94e1743b`), and on Windows the suite reported 47 failures
that were path-separator and text-encoding artefacts, not code faults
(`c640e37a`).

What this does **not** mean. Verified on the owner's Windows machine,
CPython **3.14.3**: 1138 tests, OK, 1 skipped (the water byte-identity check,
which runs only on the pin). Not yet run on the CI pin **3.12.14**. Mutation:
**125** hand-written semantic mutants of the new rules, **123 killed**, 2
equivalent and named as such; 0 non-equivalent survivors bounds survival at
**≤ 3.03%** (95%). The repository's own guard-removal sweep
(`scripts/mutate_guards.py`, full suite per mutant, in a separate worktree,
baseline green under the tool's minimal environment first) was then run on
every module this branch touches: **111/111 guards killed** — providers 3,
improvement 17, brahma/core 3, cycle 13, autonomy 7, generation 21,
mahesh/core 15, vishnu/core 32 — survival **≤ 3.35%** (95%). That covers the
eight touched modules, not the whole of `src/`; the repository-wide table in
`validation/mutation-sweep-src.md` is not re-measured by this. Nothing here
was independently reviewed — one model's work.

One decision is the owner's, and was deliberately not taken: a key with **no
declared uncertainty** is still judged as if U were zero (flagged in every
result and report). Making it block a pass is standing constraint 7 applied
strictly, and it changes what "verified" means everywhere.

### 2.2 Missing science — research, not engineering

| Gap | What would move it |
|---|---|
| Cultivar undecided, so the orange spec is not testable | An owner decision |
| Required feature size (juice-sac wall) unsourced | ORANGE-P01 §4.1 |
| What regulates juice-sac initiation | Beyond Assili et al. 2026: replication at n>2, and a sweet-orange system |
| Mechanism for parallel self-assembly at 10²⁵ scale | No candidate yet. This is the question ORANGE-P01 §2 reframed |
| Per-reviewer fidelity never measured | 73 labelled cases with independently established ground truth, sized before the run |

### 2.3 Missing authority or resource — not mine

| Held | Consequence |
|---|---|
| **Vishnu `NOT_GRANTED`** | `safety` is permanently UNKNOWN, so `is_feasible` is unreachable at v0 by construction |
| **Mahesh `DIGITAL_ONLY`** | No physical actuation |
| **v0.1 contract freeze** | Phase 1's last open gate |
| **No provisioned model** | Hermes needs `ollama` (local, allowed) **and a named, pulled model** (`OM_HERMES_MODEL`). On the owner's machine ollama is installed with zero models; it has 15.7 GB RAM and an integrated GPU, so Hermes 4.3 36B (~21.8 GB at Q4_K_M) does not fit, while a 7–8B model at 4-bit would. Jev needs credentials and is paid (blocked by standing constraint). Nothing can add evidence autonomously |
| **No hardware** | Quantum simulation, circuit simulation, tissue creation all need it |

### 2.4 Future scope — named so it is not mistaken for a blocker

Time travel; arbitrary-matter creation; anything on the nuclear-identity or
particle-production tracks. **These are not Phase 1 blockers and must not be
allowed to become them.**

---

## 3. Dashboard, by category

Separate columns, because collapsing them is how a green build starts reading
as a scientific result.

| Category | State | Measured how |
|---|---|---|
| **Software health** | 895 tests green locally; 293/294 guards enforced | `unittest discover`; guard sweep |
| **Scientific correctness** | One arithmetic result (atom count) and one reproducible benchmark (water). **Nothing else.** | `research/orange/scale.py`; `tests/test_water_reference.py` |
| **Useful capability** | A deterministic cycle that adds no evidence; a proposer seam with no provisioned proposer | daily cycle output |
| **Autonomous operation** | Scheduler runs unattended and deterministically. **It learns nothing** — same files, same bytes | `src/trimurti/autonomy.py` |
| **Physical validation** | **None. Zero.** | — |

The last row is the honest headline. Everything else is preparation.
