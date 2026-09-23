# Execution plan — 2026-09-23

Written before the work, not after it. Each item states what is being done,
what proves it, and who has to decide. Items are ordered so that nothing
waits on something later in the list.

Status key: `[ ]` not started · `[~]` in progress · `[x]` done ·
`[!]` blocked on a decision that is not mine

---

## 1. Routing contract — close the three surviving mutants `[x]`

`src/council/routing_contract.py` + `tests/test_routing_contract.py` exist in
a worktree: 28 tests green, 20 mutations applied, **17 killed, 3 survived**.
Three survivors meant three rules the tests did not actually pin:

| Mutant | What survives | Fix |
|---|---|---|
| M06 | a reason of `"   "` passes as a stated reason | assert whitespace-only is refused |
| M12 | duplicate entries in `inputs` are accepted | assert duplicates are refused |
| M19 | a blank string passes `_text()` | assert blank is refused at the primitive |

**Done:** 30 tests green, **20/20 mutants killed**, landed in `ca7a1c7e`.
Each survivor got a test rather than an excuse.

**Was done when:** 20/20 killed and the suite is green. A surviving mutant is an
unpinned rule, not a cosmetic gap — the contract's whole claim is that states
are not substitutable, and an unpinned rule is a state that can be faked.

**Decision needed:** none.

## 2. Land the routing contract `[x]`

Landed in `ca7a1c7e` on `claude/dekho-project-overview-7ozf0g` (full suite
143 tests OK). It encodes the measured gap: `systems_control_engineering` executed under runtime
`/root/c51_brahma_readiness` while absent from both `agents/council.yaml`
**and** the manifest's own 13-team roster.

The contract records that gap in `UNDECLARED_OBSERVED_TEAMS` rather than
declaring a fourteenth team, for two stated reasons: the domain is already
declared (`fabrication_robotics_control` owns `control_systems` and
`instrumentation`), and no evidence establishes which declared team the id
was meant to be. Inventing that mapping would replace a known gap with an
unverified claim.

**Decision needed:** whether to declare the team or retire the id. That is a
Council decision and is deliberately left open.

## 3. The operational record is on a separate branch `[x]`

Corrected after checking. The first reading of this was wrong, and the
correction changes what there is to decide.

`research/operations/state.json` and `research/operations/MANIFEST-OF-RECORD.md`
are both on the long-lived `om-research-operations` branch. `main` carries
code and neither file. That is not a file that went missing -- it reads as a
deliberate split, and a sensible one: a 46 MB operational record does not
belong in a code branch, and the repository carries 328 remote branches.

The actual gap was that **nothing said so**. `scripts/om_state.py` was
committed to `main`, where the manifest it queries does not exist, and its
failure message said only "not found".

Closed by stating the split in the script's docstring and making its failure
name the branch and the command that reaches it:

    git worktree add ../om-ops origin/om-research-operations

**No decision needed after all.** Nothing needs moving.

## 4. PR #254 — merge `[x]`

Re-review returned **FIXES_VERIFIED** on `67dd1e53`: the 3072-input sweep
went from 384 crashes to 0, ten fresh mutants against the new guards all
died, CI run 192 is green, and `git merge-tree` against `117a6f73` is clean
with 162 tests passing on the merged tree.

Merged as `bc99caed` on the user's decision. The verdict was recorded as
coming from a review agent of this session, not an outside gate.

## 5. PR #255 (R2) — review and merge `[x]`

Reviewed against current main: APPROVE_WITH_FINDINGS, no blocking defect,
384-cell entitlement sweep clean, merge clean, merged tree 238 tests. Merged
as `a5af336a`. Four non-blocking findings are recorded in the merge commit
rather than dropped; one of them (`state_overreach` skipping a non-enum
evidence_state) is separately closed by the lookalike guard in `schemas.py`.

Same caveat as #4: the reviewer was an agent of this session.

## 6. Known follow-ups, carried forward `[ ]`

Recorded so they are not silently dropped:

- R3 `EvidenceLedger("", ())` is silently empty (F4); five R3 mutants survive.
- R5 F4: `feasibility.py` accepts `estimated_energy_j=-5.0` as CONSTRAINED
  while `resources.py` refuses negatives as a class invariant. The two halves
  disagree.
- R5 F5–F7: thirteen unpinned rules, untested `resource_ledger` fallback, no
  committed mutation table.
- `tests/test_resource_accounting.py` defines a test class *after* its
  `__main__` block: `unittest discover` collects 67, running the file
  directly collects 62 and silently omits the regression tests.

## 7. Phase 1 exit gates `[x]`

All seven pass on re-run evidence. Phase 1 is **still not complete**: the
gates are necessary, not sufficient. Decomposition nodes are not
evidence-backed (0/8), the v0.1 contract freeze has not happened, and Vishnu
is `NOT_GRANTED` with Mahesh `DIGITAL_ONLY`.

## 8. Trimurti built and wired `[x]`

Mahesh and Vishnu were constants that ignored their arguments; Brahma
generated nothing and did not say why. All three now work, learn under a
ratchet that lets them tighten and never loosen, and run as one cycle where a
refused pathway cannot reach the verifier.

`src/council/seeds.py` connects the thirteen domain teams: a team charters
the claims it owns, the router picks who is asked, and seeds derive from
claims with substantive support. Ownership is declared, never inferred from
claim text.

## 9. The cycle runs without being asked `[x]`

`src/trimurti/autonomy.py` plus `.github/workflows/om-daily-cycle.yml`: a
daily run with no model, no network and no operator in the path, verified
deterministic by regenerating the report and diffing it against itself.

A model's only job is adding evidence to the index, under review. That
boundary is stated in every report the runner writes.

## 10. Still open

- **Decomposition nodes are not evidence-backed** — 0/8.
- ~~Vishnu has no memory across cycles.~~ **Done.** `src/vishnu/memory.py`:
  a measurement walking toward its limit across cycles is now caught while
  every single report still reads "within tolerance", correctly. Direction,
  not a threshold — a slope or a control chart would need a distribution this
  project has not established for any quantity it measures.
- ~~`om_dsl` has one module.~~ **Two.** `substrate.py` states the Pañca
  Mahābhūta bound to measurable quantities; `biosynthesis.py` grades the
  DNA → cell → tissue → organ ladder and records that every solved rung was
  an information problem and every unsolved one is a transport problem.
  Nothing yet *writes pathways* in either, which is the remaining gap.
- **The daily workflow only runs once merged to `main`.**

---

## Not in scope, and why

- **No hardware, biological experiment, synthesis, or physical operation.**
- **No paid services, credentials, or billing changes.**
- **Publishing the dispatcher-authority record** — it would self-authorize a
  change made in this session, and cycle 308 explicitly instructs that the
  missing authority ref must not be locally minted.
- **Granting Vishnu** (`NOT_GRANTED`) or **setting Mahesh scope**
  (`DIGITAL_ONLY`). These are why `safety` is permanently UNKNOWN and
  `is_feasible` is unreachable at v0. Both are authority decisions.
