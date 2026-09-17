# Cycle 172 — PR #105 launcher receipt recovery rejected

- Cycle ID: `20260917T153617Z-cycle172`
- Window: `2026-09-17T15:04Z–15:36Z`
- Repository: `dev091/Project-Om`
- Operations parent at write start: `b7bf1a81cc74ee2d9e899422ade102dbde62f5cd`
- Phase 1 status: `IN_PROGRESS`
- Overall verdict: **REJECT**
- Main branch: untouched

## Immutable candidate provenance

- Corrected draft PR: [#105](https://github.com/dev091/Project-Om/pull/105)
- Head: `80a97fc9df54c73e1ddf837803049f6d9bcaab04`
- Tree: `e1a3a0a3a3548cc24d9edaab43eaf2203887e0e1`
- Sole parent: rejected PR #103 head `eb2bf7aeddc7abdf88dfce2ab74b07f833a099ee`
- State at final inspection: open, draft, unmerged
- Diff: four files, `+486/-71`
- Changed blobs:
  - `src/brahma/phase1_benchmark.py`: `eded6b07c02cece82e7a0db61a3931e543560288`
  - `tests/test_phase1_benchmark_route.py`: `d5ab5e70bfcae4e0ed501394661f6d13e34610d1`
  - `tools/run_phase1_benchmark.py`: `fd8bdde977ae32148b03442a20559d5c15c53b06`
  - `tools/verify_phase1_integration.py`: `8db84e4ff1c78e5920015b7136eba832a195a602`

The first Cycle 172 candidate, [PR #104](https://github.com/dev091/Project-Om/pull/104) at `2f8626ab3cb1b416880dee3c7c4a17a40d2f58e3`, is retained closed/draft/unmerged as negative evidence. Both workflow jobs stopped at the integration verifier, downstream tests were skipped, and no pass is claimed.

## Actual specialist execution

1. `scientific_computing::computational_scientist`
   - Runtime: `/root/cycle172_pr103_launcher_receipt_recovery`
   - Approximate window: `2026-09-17T15:04Z–15:27Z`
   - Ownership: implementation and tests only
   - Output: PR #105 exact head/tree above
   - Implemented inherited-FD handoff, parent-created fresh external cache, deterministic launch receipt, explicit non-authoritative direct-library mode, trusted Git resolution, environment sanitation, and regressions.
2. `safety_ethics_governance::skeptic_red_team`
   - Runtime: `/root/cycle172_pr105_safety_review`
   - Window: `2026-09-17T15:29:51Z–15:34:38Z`
   - Read-only, independent; Metrology output not consulted
   - Verdict: **REJECT**
3. `metrology_verification::reproducibility_reviewer`
   - Runtime: `/root/cycle172_pr105_metrology_review`
   - Window: `2026-09-17T15:30:13Z–15:35:11Z`
   - Read-only, independent; Safety output not consulted
   - Verdict: **REJECT**
4. Lead assistant
   - Re-read PR state, workflow conclusions, failed PR #104 state, and operations head; did not perform an independent specialist review.

## Exact-head CI and deterministic evidence

All three PR-triggered workflows for PR #105 completed successfully on the frozen head:

- Phase1 Bounded Benchmark Closure run `35239858477`: targeted `55/55 ×2`
- Phase1 Bounded Closure run `35239858430`: focused `142/142 ×2`; full `661/661 ×2`
- Unicode Device Profile Validation run `35239858461`: affected `27/27 ×2`; full `661/661 ×2`
- Authoritative blueprint: `29,947` bytes, SHA-256 `90844c3f04e726721a3881750f6646bd00d8c70d1370f76ff4f6fc99ebda515d`
- Safe-water benchmark: `7,424` bytes, golden byte-identical, SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`
- Full log hashes: `1d91e16916c7515b1bf7152a1fe41104417481e2f6e42206d6be1d081832e01a`, `8e8bc1fe4357d4ffe5566ab5b82ebde9fe1a8a839bda6690d1ea1106aed406cd`
- Artifact ZIP hashes: benchmark `db3acf9a0a3d53171b351d1bba199bbcfd9e372755ac437c33289131c8bfd427`; closure `ac2039bba97c5a9a7b4d450ba3590ea4916077c0c7ee7b79fbb45cec6cf4ceb0`; Unicode `351734a9f833dc2aa56924c2ca1c67afb71cc225957b128b8fc2bdd0fbdcfa34`

The implementation specialist retained a local prepublication result of 635 passing tests plus three setup errors caused by a missing historical object `7ed090e…`. It was not relabelled a success. The exact full-history GitHub checkout passed `661/661 ×2`.

## Independent challenge result

Both reviewers independently reproduced the same consequential authority bypass:

1. A normal direct-library build initially carries `NON_AUTHORITATIVE_DIRECT_LIBRARY` and is rejected by authoritative receipt validation.
2. The module-global `_PROJECT_OM_LAUNCH_RECEIPT` is caller mutable.
3. The helper `_launch_receipt()` is deterministic and available in the same library.
4. A direct isolated-library caller can set that global to a receipt for `AUTHORITATIVE_LAUNCHER`, rebuild/reseal hashes, and pass both candidate-run validation and authoritative-launch-receipt validation.
5. Metrology obtained a forged direct-library output byte-for-byte identical to the real launcher output on the same reviewed tree.
6. Safety additionally invoked the FD-198 protocol with caller-created fresh cache and caller-selected challenge and received exit code 0 with an authoritative receipt.

Safety replay marker:

`DIRECT_RESEALED_ACCEPTED AUTHORITATIVE_LAUNCHER 0ba539183e735eedda6e426dbe7ca9ca2d8516949ac4051ab90a928cbef8d875`

Metrology exact-tree replay:

- Real launcher seeds 17 and 8675309: `8ddec16e…a5e`
- Direct forged isolated-library output: same `8ddec16e…a5e`

This does not contradict deterministic content checks; it shows they do not authenticate that the authoritative launcher path executed. Green CI is therefore necessary but insufficient.

Positive bounded findings retained:

- Route suite `26/26` passed in Safety replay.
- Trusted Git ignored caller `PATH`.
- Cycle 171 pre-populated-cache attack failed closed.
- Normal launcher output stayed deterministic across inherited-PATH variation.
- Exact PR/tree/blob and CI provenance matched.

## Scientific and operational boundaries

- External source bodies authenticated: `0/4`
- Research status: `NOT_ACCEPTED`
- Evidence/capability status: `SPECULATIVE`
- Energy accounting: unknown
- Execution: digital/analytical only
- Physical authorization/execution: false
- No deployment, permission, credential, billing, or main-branch changes occurred.

## Contradiction, uncertainty, and falsification

- Contradiction: exact-head CI and output determinism pass, while independent authority/authenticity review rejects.
- Resolution: the receipt proves reproducible content, not provenance of launcher execution.
- Uncertainty: Metrology used a local materialization with the exact frozen tree rather than the GitHub commit identity for the adversarial replay; the bypass is defined by reviewed blob behavior and is revision independent.
- Falsification condition: a successor must add the exact isolated global-injection/reseal regression and make direct import/library execution unable to produce an accepted authoritative envelope. A deterministic in-process receipt alone is insufficient; authority must be external to caller-mutable Python state, or the claim must be explicitly downgraded to non-authenticating workflow metadata. Fresh exact-head Safety and Metrology reviews are required.

## Dependency and next task

PR #105 remains rejected and must not be promoted or integrated. The next ready bounded task is a separately versioned successor that:

1. removes authoritative receipt minting/acceptance from caller-mutable in-process state;
2. binds an external trusted attestation/envelope to exact revision, tree, launcher bytes, benchmark bytes, and output hash, or weakens the claim so it cannot be mistaken for authentication;
3. adds both reviewers' exact bypass regressions;
4. reruns affected and full gates on the exact head;
5. obtains fresh independent Safety and Metrology verdicts.

Cycle 42 and all later rejected candidates remain historical negative evidence. Phase 1 remains `IN_PROGRESS`.
