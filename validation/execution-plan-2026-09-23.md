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

## 4. PR #254 — merge `[!]`

Re-review returned **FIXES_VERIFIED** on `67dd1e53`: the 3072-input sweep
went from 384 crashes to 0, ten fresh mutants against the new guards all
died, CI run 192 is green, and `git merge-tree` against `117a6f73` is clean
with 162 tests passing on the merged tree.

**Blocked, deliberately.** That verdict is from a subagent of this session,
not an independent gate. Calling it independent consensus would break a
constraint this project has stated repeatedly. The merge is the user's call.

## 5. PR #255 (R2) — independent review `[ ]`

Still needs Safety and Metrology review. Same caveat as #4 applies to
whatever verdict comes back.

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

## 7. Phase 1 exit gates `[ ]`

`validation/phase1-status.md` has two gates open. Neither closes by passing
CI. Phase 1 stays IN PROGRESS until every gate has evidence against it.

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
