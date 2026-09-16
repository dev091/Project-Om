# Cycle 153 — contract-v17 lead reference remediation proof

Cycle ID: `20260916T220452Z`

## Outcome

`LEAD_REFERENCE_FIX_PROOF_PASS` only. This cycle did not modify PR #78, publish a candidate, run an independent specialist, clear a gate, issue authority, promote evidence, or merge code.

Specialist capacity remained unavailable, so the lead assistant performed one bounded analytical task: apply a minimal reference patch to the exact PR #78 source transcription rejected by Cycle 152 and rerun the callback attacks plus valid canonicalization controls twice.

## Frozen source and preflight

- Repository: `dev091/Project-Om`
- Draft PR #78 head: `130ab6043774af2dc78c7a7412e5d7c363a358ee`
- Source path: `src/council/artifact_manifest.py`
- Git blob: `59b92cac0581b6f8dfbfba2bcb861881dd7077cd`
- Exact source transcription: 20,642 bytes; SHA-256 `137e7398703f4fb67b88a7970d31384b8521cb9963456fe4def4c23eb02aced9`
- Prior rejection retained: Cycle 152 showed `root_preimage()` and `root_sha256()` accepting caller-controlled Mapping/iterable inputs after executing callbacks.
- Current baseline heads were re-read: PR #1 `934fc0194b014b65588191f61ec698ffe1d864d0`, PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`, PR #3 `d2800e79b6cea92058e587e860553d44f3442fcf`; all remain draft/open and unmerged.
- Required plan, Phase 1 status, council contract, research-council skill, operations README/state, branch-specific `AGENTS.md`, workbench skill, integration plan, and current PR discussions were inspected on 2026-09-16.

## Reference change

Before any `dict()`, `set()`, schema inspection, or validation, `root_preimage()` now:

1. rejects an empty exact list;
2. iterates the exact built-in list and requires `type(entry) is dict` for every entry;
3. determines the content schema only from the already type-checked first dict;
4. passes the original exact-list/exact-dict structure to `validate_entries()`.

Reference patch: 1,039 bytes; SHA-256 `b6ecf0ed5793475ad4adcb67a438f609fcad6cb9fb59440e29d5840101fff008`. Patched source: 20,959 bytes; SHA-256 `6c24b5763011b3caa993cce939c0d3e3c49c05237f17b9163bfc8db75ae745db`.

## Actual execution evidence

Runtime: lead-assistant local commands, CPython 3.12.14, Linux 6.18.44 x86_64. Probe SHA-256: `bb7c23318c80f406b6b684ba3e7438077234755f360adefd02331099576d4127`.

- `py_compile`: exit `0` twice.
- Reference probe: 11/11 PASS twice; byte-identical structured results, no drift.
- Per run, custom Mapping and iterable-of-pairs attacks against both root helpers, their `validate_entries()` controls, nested dict subclass, outer list subclass, and empty-list case all rejected with the expected typed error.
- Premature callbacks: `0`; unexpected accepts: `0`; untyped errors: `0`.
- Valid payload canonicalization: PASS; root `9c20a78f72edae9e23e198300500bc2534599525059a8b6be9ccc6d7c4cb1e1e`, 376 bytes.
- Valid changed-path canonicalization: PASS; root `22ac0ebb6dd54ebc08a78dbd483d273f11ca8f80008cd0fb7e731e1d726a5d46`, 102 bytes.

## Evidence grade, assumptions, uncertainty, falsification

- Evidence type: measured local model execution over an exact Git source transcription plus a reference patch; not repository CI and not external scientific measurement.
- Grade: narrow implementation evidence only.
- Assumption: exact built-in list iteration and exact built-in dict key inspection do not dispatch caller-defined container methods. The probe directly checks subclasses and custom Mapping/iterable cases but is not an exhaustive Python object-model proof.
- Contradiction retained: PR #78's implementer tests were green, while Cycle 152 independently found a callback/acceptance defect. This reference proof does not reverse that rejection.
- Falsified if the patch fails to apply to the exact contract-v17 base, any prior callback attack executes caller code, any valid manifest root changes unexpectedly, or an exact-checkout affected/full gate or independent reviewer finds a regression/bypass.

## Gates and next ready task

Operations ledger remains `319 completed / 105 failed / 15 queued / 0 running`. Phase 1 remains `IN_PROGRESS`; external source bodies `0/4`; Vishnu `REJECTED`; Mahesh `DIGITAL_ONLY`; authority/promotions `0`; no merge.

Next: `scientific_computing::computational_scientist` should publish a separately versioned contract-v17 feature branch/draft PR using this prevalidation pattern, execute affected and full repository gates twice on an exact checkout with self-contained provenance, and freeze the head. Only then may fresh `safety_ethics_governance::skeptic_red_team` and `metrology_verification::reproducibility_reviewer` runs begin on that exact head.

## Sources

- PR #78 exact source (accessed 2026-09-16): https://github.com/dev091/Project-Om/blob/130ab6043774af2dc78c7a7412e5d7c363a358ee/src/council/artifact_manifest.py
- Cycle 152 rejection (accessed 2026-09-16): https://github.com/dev091/Project-Om/blob/fb662efc4e43843a0836fbbc5a5686a1053db069/research/operations/cycles/20260916T210445Z-cycle152-pr78-root-helper-lead-probe-failure.md
- Draft PR #78: https://github.com/dev091/Project-Om/pull/78
