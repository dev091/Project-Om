# Cycle 151 — PR #78 recorded-evidence consistency audit

- **Cycle ID:** `20260916T195917Z`
- **Scope:** bounded lead-assistant audit of immutable evidence already published in draft PR #78
- **Repository:** `dev091/Project-Om`
- **PR:** [#78](https://github.com/dev091/Project-Om/pull/78)
- **Exact frozen head:** `130ab6043774af2dc78c7a7412e5d7c363a358ee`
- **Source execution commit/tree named by the record:** `5767e237c27b89cd61ff548fd4479c1c897b015c` / `bc3709f7752a01559dad86a084c1fffa54580ce2`
- **Operations parent inspected:** `e61ff814ff1a080ee3113cbfe9dc75b7c93fd9f3`
- **Specialist execution:** none; independent specialist capacity remained unavailable. No queued review was marked started or completed.
- **Classification:** `RECORDED_EVIDENCE_INTERNALLY_CONSISTENT_WITH_PROVENANCE_LIMITATIONS`
- **Not claimed:** fresh execution, exact-head Safety PASS, exact-head Metrology PASS, authority, promotion, merge, scientific capability, or institutional capability.

## Preflight and ownership

Current main plan/status/council/protocol and operations state were read. The actual feature/integration heads remained:

- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`
- PR #78: `130ab6043774af2dc78c7a7412e5d7c363a358ee`

All remained open, draft, and unmerged. Operations state had **0 running** tasks; no concurrent owner held PR #78. PR #78 had no review result.

## Exact evidence reconciliation

The audit read immutable Git blobs at the exact PR #78 head and compared the body-level results with `test-summary.json`, `replay-summary.json`, `commands.log`, and `authentication.json`.

### Unit/integration suites

All eight stored unittest logs parse cleanly and exactly match the declared summary:

| Suite | Run A | Run B | Declared |
|---|---:|---:|---:|
| focused | 43/43, OK | 43/43, OK | 43/43 ×2 |
| affected | 100/100, OK | 100/100, OK | 100/100 ×2 |
| startup | 3/3, OK | 3/3, OK | 3/3 ×2 |
| full | 284/284, OK | 284/284, OK | 284/284 ×2 |

Total stored unittest executions reconciled: **860/860**. Summary/log mismatches: **0**.

### Adversarial and retained replays

- Cycle148 pre-fix fresh20: twice **20 cases**, **13 unsafe accepts**, **7 premature callbacks**, **0 untyped errors**, **0 false rejects**.
- Contract-v16 post-fix fresh20: twice **20 cases**, all error counters **0**.
- Fresh115: twice **115 cases**, all error counters **0**.
- Historical replay: twice **54/54 invalid rejected** and **6/6 controls accepted**.
- Implementation matrix: twice **15/15 invalid rejected**, **6/6 controls accepted**, exit status `0`.
- Independent matrix: twice **52/52 invalid rejected**, **5/5 controls accepted**, exit status `0`.
- Each paired structured result was byte-identical within its pair.

### Safe-water and compile checks

- Safe-water outputs use the same Git blob in both runs: **7,424 bytes**, SHA-256 previously repository-readback verified as `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.
- Both safe-water stderr bodies are empty.
- Both compileall `-q` log bodies are empty, which is consistent with quiet success.
- The command ledger declares compileall exit `0` twice.

## Preserved provenance limitations

1. **Retained-matrix target identity:** all four implementation/independent matrix result bodies identify historical target PR #22, revision `7ed090e40f0c3afd0246f72adfc92556e2c6ba39`, tree `17705a04a057e6551ab8f560589b62e6320a89a6`—not PR #78. These records support retained regression-matrix outcomes only; they do not authenticate an independent exact-head PR #78 review.
2. **Exit-status granularity:** matrix runs have explicit `0` exit-status files. Compileall and safe-water runs do not have separate per-run exit-status artifacts; their success status is asserted by the command ledger and corroborated by output shape, not independently encoded per run.
3. **Self-contained run provenance:** suite log bodies contain test names, counts, timings, and `OK`, but no embedded commit/tree/runtime/timestamp envelope. `authentication.json` separately names the source commit/tree, and the artifact manifest binds the log bytes, but the logs alone cannot prove exact-checkout execution origin.
4. **Independence:** every artifact audited here is implementer-published evidence. Internal consistency does not create reviewer independence.

These limitations do not relabel the candidate as failed code, but they prevent promotion of the stored evidence into an exact-head independent-review PASS.

## Gate and lifecycle status

Operations ledger remains unchanged: **319 completed, 105 failed, 15 queued, 0 running**. Phase 1 remains **IN_PROGRESS**; external bodies `0/4`; Vishnu `REJECTED`; Mahesh `DIGITAL_ONLY`; promotions `0`; no authority; no merge.

## Next ready work

Execute the existing queued reviewers against the unchanged PR #78 head when specialist capacity resumes:

- `phase1-brahma-contract-v16-safety-cycle149-1`
- `phase1-brahma-contract-v16-metrology-cycle149-1`

The reviewers must produce fresh exact-head outputs under distinct paths and explicitly distinguish retained historical matrices from tests whose target identity is PR #78. If either reviewer requires stronger run provenance, the next remediation should add per-command commit/tree/runtime/timestamp and explicit exit-status records before a separately versioned candidate is considered.
