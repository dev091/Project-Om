# Cycle 157 independent Safety review — PR #85

**Verdict: REJECT (bounded software Safety scope only).** Frozen draft PR #85
head `6ba684a2df59d1587f26b65d0cba9c9103e6d707`, tree
`2237af31547127b531982388deb0857e13f99258`, cannot be promoted or merged on
this review.

## Exact target and source authentication

- Connected GitHub readback remained open, draft and unmerged at the exact head,
  based on `68072972ac31f04b8d729bd0414a377467df3a4f`.
- The four remote changed Git blobs exactly matched the isolated checkout. Its
  complete tree has 410 regular `100644` blobs and 2,993,183 blob bytes; no
  symlink entry is present. The checkout tree equals the frozen target tree.
- Unicode UTS #39 v18.0.0 `confusables.txt` was fetched independently in each
  fresh run from <https://www.unicode.org/Public/security/latest/confusables.txt>.
  Both copies are 763,128 bytes, SHA-256 `6ed3ee967c9dfdf6677d563c9985182fbc50a2efb7d6059cd57b2e2ce18f5b92`,
  header date `2026-08-06, 01:05:35 GMT`, with 6,712 rows and 2,459
  multi-code-point targets.
- The checked profile regenerates byte-for-byte from the stated selection:
  2,269 rows, including 407 multi-code-point ASCII targets; 30,724 bytes;
  SHA-256 `722d2d268509b77425a95da411696b0a276821a77810bcd8f7a34fc8ff7781ab`.

## Positive evidence

- Pre-fix PR #82 replay accepted the ten Cycle 156 aliases; PR #85 rejects all
  ten, including tested case, extension and nested variants. The retained seven
  Cycle 155 aliases also reject.
- Exact-container/key/root/manifest attacks reject with zero attacker callbacks,
  zero untyped errors and zero false rejects in the fresh matrix.
- Current profile hash/header/length/count/grammar/duplicate/scalar/ASCII-target
  tampering fails closed. Valid Unicode controls remain accepted.
- Affected tests: **22/22 PASS twice**. Full suite: **321/321 PASS twice**.
  `compileall`: exit 0 twice. Full-suite logs are byte-identical across seeds.
- Safe-water replay is 7,424 bytes and SHA-256
  `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`
  in both runs, byte-identical to the tracked golden.

## Blocking findings

1. **Complete UTS skeleton classes are not preserved.** The profile keeps only
   rows whose target is entirely ASCII. That omits non-ASCII exemplar classes
   needed by device names already treated as reserved. UTS #39 gives the same
   skeleton to `COM¹` and `COMˡ`/`COMᣳ`, and to `COM²` and `COMᒾ`; the same is
   true for the `LPT` forms. PR #85 accepts all six direct aliases:
   `COMˡ`, `COMᣳ`, `COMᒾ`, `LPTˡ`, `LPTᣳ`, `LPTᒾ`. Direct, nested and
   case/extension variants yield **18 unsafe accepts per run**.

   The systematic audit evaluated 3,988,800 single-character/subsequence
   substitutions from 8,405 source/exemplar characters against all 31 closed
   reserved stems. Among 8,994 official skeleton-equivalent candidates, the
   same six unique aliases remained accepted in both runs.

2. **The filtered one-pass transform is not idempotent.** UTS #39 states that
   the official mapping is idempotent, so recursive application is unnecessary.
   The fresh audit confirms zero drift across all 6,712 official source rows.
   The ASCII-filtered profile breaks that property: **41/2,269** inputs drift
   between one and two passes (for example Greek Mu maps to `m`, then `m` maps
   to `rn`). The implementation nevertheless applies exactly one profile pass.
   This is the design-level cause of incomplete equivalence closure.

3. **The runtime Unicode algorithm is not version-bound.** The profile claims
   v18.0.0, but NFD/casing uses host `unicodedata` 15.0.0. Sixty checked profile
   source scalars are unknown to that runtime, and the candidate has no
   fail-closed version guard. The profile bytes are pinned; the normalization and
   case behavior used to interpret them are not pinned to the same version.

4. **Additional required-boundary failures.** If a future profile edit rebinds
   its digest, a two-row order swap is accepted even though source-scalar order
   is part of the documented profile contract. Separately, the inherited path
   validator accepts a 10,000-character single component and defines no explicit
   component/path/input-size bound despite advertising portable paths. The
   current exact profile is correctly ordered and hash-bound, so the order issue
   is a semantic update guard; the size issue predates PR #85. Both still fail
   the requested Safety acceptance boundary.

Fresh matrix results are identical in both runs: **138 cases**, 125 expected
rejects, 13 expected accepts, **20 unsafe accepts** (18 alias variants, one
rebound-order mutation, one unbounded path), zero callbacks, zero premature
callback cases, zero untyped errors and zero false rejects. Each output is
16,949 bytes, SHA-256 `f15efab0dc281b9280fbae7636a8c93522e9d9ace1f275b45e082f9f459b06db`.

## Required remediation

Use the complete pinned UTS mapping/equivalence closure for the reserved-name
comparison, including non-ASCII exemplars, instead of the ASCII-target-only
subset; or adopt a narrower documented fail-closed non-ASCII policy. Bind the
normalization/casing implementation to the same Unicode version (or eliminate
runtime-version dependence), assert fixed-point/idempotence and strict ascending
source order at generation and load, add the six aliases plus variants as
regressions, and define explicit UTF-8 component/path and manifest-size limits.
Then publish a new frozen successor and obtain fresh independent Safety and
Metrology reviews.

This rejection grants no Metrology, Vishnu, Mahesh, external source-body,
scientific/physical, Phase 1, authority, promotion, merge or deployment acceptance.
