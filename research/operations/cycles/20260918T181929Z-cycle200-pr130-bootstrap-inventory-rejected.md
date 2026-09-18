# Cycle 200 — PR #130 bootstrap alias inventory rejection

- Cycle ID: `20260918T181929Z-cycle200`
- Source main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Prior checkpoint: `e46a0fafd599ed25aa6edf65766c73b4d6957b73`
- Final candidate: Draft PR #130, `1c23088f5db47ff9cb3ff413d7134fd09dcbbdfb`
- Candidate tree: `2bc087fddd3d15cc04a9ec6e6563eeaac5436d3e`
- Candidate parent: exact main, one parent
- Overall verdict: `REJECT_BOUNDED_DETERMINISTIC_ALIAS_INVENTORY_CONTRACT`
- Authority: `NON_AUTHENTICATING`

## Ownership and lifecycle

Preflight re-read the current plan, phase status, council configuration, Research
Council skill, operations contract and Cycle 199 checkpoint. It revalidated PR
#1, PR #2 and PR #3 exact heads and zero submitted reviews. The operations
branch remained at the prior checkpoint and PR #128 was the newest candidate.

Actual task-scoped agents:

1. `scientific_computing::computational_scientist`, runtime
   `/root/cycle200_frozen_module_recovery_retry`, P1-I15. The first platform
   launch returned an initialization 500 before a worker existed; this was the
   single diagnosed launch retry.
2. `safety_ethics_governance::skeptic_red_team`, runtime
   `/root/cycle200_bootstrap_safety_review`, P1-I16, completed
   `2026-09-18T18:19:29Z`.
3. `metrology_verification::reproducibility_reviewer`, runtime
   `/root/cycle200_bootstrap_metrology_review`, P1-I17, completed
   `2026-09-18T18:19:09Z`.

The two reviews were read-only, independent and started only after the PR #130
head was immutable.

## Candidate and retained failure

The Computational Scientist created two fresh main-based heads. Neither was
rewritten.

- PR #129 head `d3c515447d7356525c0975bfca84a9c6a70cbbc7`.
  Dedicated run `35378325976`, job `105708253458`, produced 14/15 with one
  `RENAMED_FROZEN_CODE_GRAPH_MISMATCH` error because marshal reference sharing
  was build-sensitive. Artifact `10560791999` ZIP SHA-256 was
  `0397fcc8c3f1882f8f9426fc8c9459438e71d60cafd6bcf4edb7494edb47fb97`.
- PR #130 is the single diagnosed fresh code retry. It has 11 additive files
  (`+1643/-0`) and leaves every existing main blob unchanged.

PR #130's verifier blob is
`51d3b207a1afca715022f77f88640994ff632205` (41,400 bytes); tests are
`00cbe71e…` (11,951 bytes); workflow is `ddf59064…` (9,669 bytes); contract
is `3cfda6a1…` (10,526 bytes). It implements the exact archive-backed
`_collections_abc` renamed-frozen entry and retains forged-provenance,
repository-object, manifest, verifier/workflow and runtime-closure checks.

## Execution evidence

Core run `35378613593`, job `105709192286`, passed `56/56` in 0.407 s.

Dedicated run `35378613775`, job `105709194384`, checked out exact PR #130:

- focused regressions: `15/15 ×2` PASS, seeds `23` and `424242`;
- the exact `_collections_abc` positive and mutation cases passed;
- forged `GITHUB_*`, custom loader, missing owner and prior attacks remained
  fail-closed;
- first runtime seed `17` failed at `2026-09-18T18:10:39.056Z` with
  `REJECT:EXTRA_RENAMED_FROZEN_MODULE_ENTRY:_frozen_importlib`;
- runtime seed `8675309` did not execute;
- successful receipts: `0/2`; no receipt or exact-input archive exists.

Artifact `10560907152` is 20,825,561 bytes. Independent rehash matched ZIP
SHA-256
`4e7c16adc7c5d856ac97a00ebdcc8e489c1b39f6cf434a530ab0a2ab1f26e7d4`.
It contains only:

- CPython 3.12.14 archive, 20,820,300 bytes, SHA-256
  `5c8462af5790baf43a321a1559dbe0db06d1be4300fb85fb53c40060668e548a`;
- trusted bootstrap, 3,571 bytes, SHA-256 `a7a908fc…a5e7`;
- bootstrap checksum.

## Independent findings

Safety returned `REJECT_BOUNDED_BOOTSTRAP_ALIAS_INVENTORY_INCOMPLETE`.
Metrology returned `REJECT_BOUNDED_DETERMINISTIC_ALIAS_INVENTORY_CONTRACT`.
Both found the failure to be correct fail-closed behavior for a deterministic
schema-undercoverage defect, not evidence of an attack or nondeterminism.

Exact CPython 3.12.14 replays under seeds `17` and `8675309` produced the
same closed four-entry mismatch inventory before and after verifier loading:

1. `_collections_abc → collections.abc`: distinct canonical facade; source
   `Lib/_collections_abc.py`, SHA-256 `d4945c…2ffb`; owner source
   `Lib/collections/abc.py`, SHA-256 `9cb420…dd10`; frozen graph
   `33cace…7387`.
2. `_frozen_importlib → importlib._bootstrap`: same object; archive source
   SHA-256 `d112d5…03f7`; frozen graph `593610…2767`.
3. `_frozen_importlib_external → importlib._bootstrap_external`: same object;
   source SHA-256 `e6ad72…80c6`; runtime graph `45d1fb…09e4`.
4. `os.path → posixpath`: same object; source SHA-256 `038256…5cd9`;
   frozen graph `d67f38…2a30`.

The stable aggregate inventory SHA-256 was
`73b615a60ff1e5e0048da96e58e740cbe90ccf4b25ccb4a45236d459f5286f24`.

CPython's `Python/frozen.c` (8,283 bytes, SHA-256 `ff2d5e…f79f`) explicitly
declares the bootstrap mappings. The only observed frozen/source-compiled graph
difference is in `_frozen_importlib_external.source_from_cache`: runtime has
tuple `(2, 3)` where direct source compilation has `frozenset({2, 3})`.
`Tools/build/deepfreeze.py` (19,405 bytes, SHA-256 `a1b03b…b8d0`) explicitly
performs this sorted-tuple substitution. This exact build transformation must
be bound; it cannot become a generic exception.

## Decision, gates and next remediation

PR #130 remains rejected. Green focused/core tests do not replace the failed
runtime closure. No integration, merge, publisher, scientific or physical gate
is granted.

- Publisher-authenticated source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`
- `main`, PR #122, PR #128, PR #129 and PR #130 remain unmodified by review.

Next ready task: replace the singleton with a closed, sorted, typed four-entry
inventory. Bind per entry the registry key, object name, canonical owner key,
same-versus-distinct object relationship, spec/origin/loader, archive and
installed source identities, and exact recursive frozen-code graph. Bind exact
`frozen.c` and `deepfreeze.py`; permit only the documented
`_bootstrap_external` frozenset-to-sorted-tuple transformation. Reject missing,
extra, reordered, duplicate, unknown or field-mutated entries. A fresh
main-based candidate must pass both runtime seeds with byte-identical receipts,
produce the exact-input archive, support independent artifact rehash, and
receive fresh Safety and Metrology review.
