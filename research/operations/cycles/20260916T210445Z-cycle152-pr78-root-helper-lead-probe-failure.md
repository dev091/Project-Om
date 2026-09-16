# Cycle 152 — PR #78 root-helper lead probe failure

- **Cycle ID:** `20260916T210445Z`
- **Repository:** `dev091/Project-Om`
- **Frozen candidate:** draft PR [#78](https://github.com/dev091/Project-Om/pull/78), head `130ab6043774af2dc78c7a7412e5d7c363a358ee`
- **Source blob:** `src/council/artifact_manifest.py` at Git blob `59b92cac0581b6f8dfbfba2bcb861881dd7077cd`
- **Operations parent inspected:** `d3b0d50bb87bdcd955857bbb9cee985c6aeca6a3`
- **Actual specialist runs:** none; independent specialist capacity remained unavailable.
- **Actual lead execution:** one bounded probe compiled and executed twice against an exact fetched transcription of the PR #78 source blob.
- **Decision:** `LEAD_PROBE_FAIL` — acceptance blocker, not an independent Safety or Metrology review.

## Finding

Contract-v16 validates an outer `root_preimage(entries)` argument as an exact built-in list, but then executes:

```python
material = [dict(entry) for entry in entries]
```

before `validate_entries()` verifies that every nested entry is an exact built-in dictionary. A custom Mapping or iterable-of-pairs entry therefore executes caller callbacks and is converted into a valid dictionary before the type boundary can reject it.

This contradicts the contract-v16 documentation claim that no caller-supplied mapper or iterable participates in validation.

## Reproduction

Environment:

- Python `3.12.14`
- Linux `6.18.44 x86_64`
- fetched source SHA-256: `137e7398703f4fb67b88a7970d31384b8521cb9963456fe4def4c23eb02aced9`
- executed probe SHA-256: `a922f6ac575b1b4d361859e1dfb4809d7e00540edd3de5ef4a632334b281fa1a`
- compile exit: `0`
- probe exits: `0 ×2`
- run-to-run drift: `0`

Both runs produced the same outcomes:

| Case | Outcome | Callback delta |
|---|---|---:|
| `root_preimage([custom Mapping])` | accepted | 6 |
| `root_preimage([custom iterable-of-pairs])` | accepted | 1 |
| `root_sha256([custom Mapping])` | accepted | 6 |
| `root_sha256([custom iterable-of-pairs])` | accepted | 1 |
| `validate_entries([custom Mapping])` control | typed reject | 0 |
| `validate_entries([custom iterable-of-pairs])` control | typed reject | 0 |

The control proves that the existing exact-entry check works when reached first; the residual gap is the pre-validation copy inside the two root helpers.

Evidence:

- [repository-ready probe](./20260916T210445Z-cycle152-artifacts/pr78-root-helper-lead-probe/probe.py)
- [structured result](./20260916T210445Z-cycle152-artifacts/pr78-root-helper-lead-probe/result.json)

## Scope and limitations

- Demonstrated: direct `root_preimage` and `root_sha256` helper calls accept and execute non-dict nested entries.
- Not demonstrated: a bypass through `verify_manifest_contract`. That path calls `validate_entries` before the root helper and appears bounded by exact dict checks.
- This was executed by the lead assistant, not an independent Safety specialist. It is sufficient to keep the candidate blocked but does not manufacture an independent review result.
- The prior publication-integrity and recorded-log consistency findings remain valid; neither implied acceptance.

## Required remediation

A separately versioned candidate must:

1. validate every nested entry's exact built-in `dict` type before any `dict(entry)`, `set(entry)`, iteration, truth test, hashing, or serialization;
2. add callback-count regressions for custom Mapping and iterable-of-pairs entries to both root helpers;
3. preserve the valid ordinary-entry control and the existing top-level list/dict-subclass controls;
4. rerun affected/full gates twice and record self-contained commit/tree/runtime/timestamp plus explicit exit statuses;
5. freeze the corrected exact head before new independent Safety and Metrology reviews.

PR #78 must not be promoted or merged on the current head. The existing queued PR #78 reviews remain unexecuted and should not be treated as satisfied; a corrected head/candidate must precede consequential review acceptance.

## Gate and ledger

Operations ledger remains unchanged: **319 completed, 105 failed, 15 queued, 0 running**. Phase 1 remains **IN_PROGRESS**; external bodies `0/4`; Vishnu `REJECTED`; Mahesh `DIGITAL_ONLY`; promotions `0`; no authority; no merge.

## Next ready task

`scientific_computing::computational_scientist` should implement contract-v17 exact nested-entry prevalidation on a separate feature branch/draft PR, reproduce this failure as a regression, and publish bounded evidence. Only after that exact head is frozen should independent Safety and Metrology reviews run.
